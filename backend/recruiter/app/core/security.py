
import os
import hashlib
import secrets

from pathlib import Path
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pwdlib import PasswordHash

from app.data.database import SessionLocal
from app.data.recruiter_models import Recruiter

RECRUITER_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(RECRUITER_ROOT / ".env", override=False)

password_hash = PasswordHash.recommended()
bearer = HTTPBearer()

JWT_SECRET = os.getenv("RECRUITER_JWT_SECRET")
JWT_ALGORITHM = "HS256"

ACCESS_TOKEN_MINUTES = 15
REFRESH_TOKEN_DAYS = 7


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


def create_access_token(recruiter: Recruiter) -> str:
    if not JWT_SECRET or len(JWT_SECRET) < 32:
        raise RuntimeError("RECRUITER_JWT_SECRET is not configured")

    now = datetime.now(timezone.utc)

    payload = {
        "sub": recruiter.recruiter_id,
        "employer_id": recruiter.employer_id,
        "role": recruiter.role,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_MINUTES),
        "iss": "intelliglobe-recruiter",
        "aud": "intelliglobe-recruiters"
    }

    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def create_refresh_token() -> str:
    return secrets.token_urlsafe(64)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_current_recruiter(
    credentials: HTTPAuthorizationCredentials = Depends(bearer)
):
    if not JWT_SECRET or len(JWT_SECRET) < 32:
        raise HTTPException(500, "Authentication is not configured")

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            issuer="intelliglobe-recruiter",
            audience="intelliglobe-recruiters"
        )

        recruiter_id = payload.get("sub")
        token_employer_id = payload.get("employer_id")

        if not recruiter_id or not token_employer_id:
            raise ValueError("Missing token identity")

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(401, "Invalid or expired access token")

    with SessionLocal() as session:
        recruiter = session.get(Recruiter, recruiter_id)

        if not recruiter or recruiter.status != "active":
            raise HTTPException(401, "Recruiter account is inactive")

        if recruiter.employer_id != token_employer_id:
            raise HTTPException(401, "Invalid recruiter identity")

        return {
            "recruiter_id": recruiter.recruiter_id,
            "employer_id": recruiter.employer_id,
            "name": recruiter.name,
            "email": recruiter.email,
            "role": recruiter.role
        }


def require_admin(
    recruiter=Depends(get_current_recruiter)
):
    if recruiter["role"] != "admin":
        raise HTTPException(403, "Admin access required")

    return recruiter
