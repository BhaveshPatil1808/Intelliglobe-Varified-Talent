
import uuid

from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update
from fastapi import HTTPException

from app.data.database import SessionLocal
from app.data.recruiter_models import (
    Employer,
    Recruiter,
    RecruiterRefreshSession
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
    REFRESH_TOKEN_DAYS
)


def _create_session(session, recruiter):
    now = datetime.now(timezone.utc)
    refresh_token = create_refresh_token()

    refresh_session = RecruiterRefreshSession(
        family_id=str(uuid.uuid4()),
        recruiter_id=recruiter.recruiter_id,
        token_hash=hash_refresh_token(refresh_token),
        expires_at=now + timedelta(days=REFRESH_TOKEN_DAYS)
    )

    session.add(refresh_session)
    session.flush()

    return {
        "access_token": create_access_token(recruiter),
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "recruiter_id": recruiter.recruiter_id,
        "employer_id": recruiter.employer_id
    }


def register_recruiter(data):
    with SessionLocal() as session:
        existing = session.scalar(
            select(Recruiter).where(
                Recruiter.email == data.email.lower()
            )
        )

        if existing:
            raise HTTPException(409, "Email already registered")

        employer = Employer(company_name=data.company_name)
        session.add(employer)
        session.flush()

        recruiter = Recruiter(
            employer_id=employer.employer_id,
            name=data.name,
            email=data.email.lower(),
            password_hash=hash_password(data.password),
            role="admin"
        )

        session.add(recruiter)
        session.flush()

        result = _create_session(session, recruiter)
        session.commit()

        return result


def login_recruiter(data):
    with SessionLocal() as session:
        recruiter = session.scalar(
            select(Recruiter).where(
                Recruiter.email == data.email.lower()
            )
        )

        if (
            not recruiter
            or not verify_password(
                data.password,
                recruiter.password_hash
            )
        ):
            raise HTTPException(401, "Invalid email or password")

        if recruiter.status != "active":
            raise HTTPException(403, "Account is inactive")

        result = _create_session(session, recruiter)
        session.commit()

        return result


def refresh_recruiter_session(refresh_token: str):
    if not refresh_token:
        raise HTTPException(401, "Refresh session is missing")

    token_hash = hash_refresh_token(refresh_token)
    now = datetime.now(timezone.utc)

    with SessionLocal() as session:
        stored = session.scalar(
            select(RecruiterRefreshSession)
            .where(RecruiterRefreshSession.token_hash == token_hash)
            .with_for_update()
        )

        if not stored:
            raise HTTPException(401, "Invalid refresh session")

        # Reuse of an old rotated token revokes the complete family.
        if stored.revoked_at is not None:
            session.execute(
                update(RecruiterRefreshSession)
                .where(
                    RecruiterRefreshSession.family_id == stored.family_id
                )
                .values(revoked_at=now)
            )
            session.commit()
            raise HTTPException(401, "Refresh session reuse detected")

        if stored.expires_at <= now:
            stored.revoked_at = now
            session.commit()
            raise HTTPException(401, "Refresh session expired")

        recruiter = session.get(Recruiter, stored.recruiter_id)

        if not recruiter or recruiter.status != "active":
            stored.revoked_at = now
            session.commit()
            raise HTTPException(401, "Recruiter account is inactive")

        stored.revoked_at = now

        new_refresh_token = create_refresh_token()

        new_session = RecruiterRefreshSession(
            family_id=stored.family_id,
            recruiter_id=recruiter.recruiter_id,
            token_hash=hash_refresh_token(new_refresh_token),
            expires_at=now + timedelta(days=REFRESH_TOKEN_DAYS)
        )

        session.add(new_session)

        result = {
            "access_token": create_access_token(recruiter),
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }

        session.commit()
        return result


def logout_recruiter(refresh_token: str | None):
    if not refresh_token:
        return

    token_hash = hash_refresh_token(refresh_token)
    now = datetime.now(timezone.utc)

    with SessionLocal() as session:
        stored = session.scalar(
            select(RecruiterRefreshSession)
            .where(RecruiterRefreshSession.token_hash == token_hash)
            .with_for_update()
        )

        if stored and stored.revoked_at is None:
            stored.revoked_at = now
            session.commit()
