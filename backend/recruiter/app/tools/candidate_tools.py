
from langchain_core.tools import tool
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload

from app.data.candidate_models import Candidate, CandidateProfile
from app.data.database import SessionLocal


@tool
def search_candidates(
    preferred_role: str = "",
    location: str = "",
    notice_period: str = "",
    limit: int = 10,
) -> dict:
    """Search candidate profiles using available database fields.

    Supported filters:
    - Preferred role
    - Location
    - Notice period

    Skills, experience and education are not available as structured
    searchable fields. Never infer these from preferred role.
    """

    safe_limit = max(1, min(int(limit), 25))

    stmt = select(Candidate).options(
        joinedload(Candidate.profile)
    )

    if preferred_role.strip():
        stmt = stmt.join(CandidateProfile).where(
            CandidateProfile.preferred_role.ilike(
                f"%{preferred_role.strip()}%"
            )
        )
    elif location.strip() or notice_period.strip():
        stmt = stmt.join(CandidateProfile)

    if location.strip():
        stmt = stmt.where(
            CandidateProfile.location.ilike(
                f"%{location.strip()}%"
            )
        )

    if notice_period.strip():
        stmt = stmt.where(
            CandidateProfile.notice_period.ilike(
                f"%{notice_period.strip()}%"
            )
        )

    stmt = (
        stmt.order_by(Candidate.created_at.desc())
        .limit(safe_limit)
    )

    try:
        with SessionLocal() as session:
            candidates = (
                session.execute(stmt)
                .unique()
                .scalars()
                .all()
            )

            results = []

            for candidate in candidates:
                profile = candidate.profile

                results.append({
                    "candidate_id": candidate.candidate_id,
                    "name": candidate.name,
                    "preferred_role": (
                        profile.preferred_role if profile else None
                    ),
                    "location": (
                        profile.location if profile else None
                    ),
                    "notice_period": (
                        profile.notice_period if profile else None
                    ),
                })

            return {
                "count": len(results),
                "filters": {
                    "preferred_role": preferred_role or None,
                    "location": location or None,
                    "notice_period": notice_period or None,
                },
                "candidates": results,
                "data_limitations": [
                    "Structured skills are unavailable.",
                    "Years of experience are unavailable.",
                    "Education details are unavailable.",
                    "Employment history is unavailable.",
                    "Document verification details are not exposed.",
                ],
            }

    except Exception:
        return {
            "error": "Candidate database search failed."
        }


@tool
def count_candidates() -> dict:
    """Return the exact total number of registered candidates.

    This counts database records directly and is not limited by
    the candidate search result limit.
    """

    try:
        with SessionLocal() as session:
            total = session.scalar(
                select(func.count()).select_from(Candidate)
            )

            return {
                "total_candidates": total or 0,
                "source": "PostgreSQL candidates table",
            }

    except Exception:
        return {
            "error": "Candidate count operation failed."
        }


RECRUITER_TOOLS = [
    search_candidates,
    count_candidates,
]
