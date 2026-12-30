
import json

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.data.database import SessionLocal
from app.data.candidate_models import Candidate, CandidateProfile
from app.data.job_models import Job


def match_candidates(job_id: str, employer_id: str):

    with SessionLocal() as session:

        job = session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == employer_id,
                Job.status == "open"
            )
        )

        if not job:
            return None

        # Read complete job requirements.
        required_skills = getattr(job, "required_skills", None)

        if isinstance(required_skills, str):
            try:
                required_skills = json.loads(required_skills)
            except (json.JSONDecodeError, TypeError):
                required_skills = []

        if not isinstance(required_skills, list):
            required_skills = []

        job_details = {
            "job_id": job.job_id,
            "title": job.title,
            "location": getattr(job, "location", None),
            "experience_min_years": getattr(
                job, "experience_min_years", None
            ),
            "experience_max_years": getattr(
                job, "experience_max_years", None
            ),
            "required_skills": required_skills,
            "status": job.status
        }

        candidates = session.execute(
            select(Candidate)
            .options(joinedload(Candidate.profile))
            .order_by(Candidate.created_at.desc())
            .limit(500)
        ).unique().scalars().all()

        results = []

        for candidate in candidates:

            profile = candidate.profile

            preferred_role = (
                profile.preferred_role.strip()
                if profile and profile.preferred_role
                else None
            )

            candidate_location = (
                profile.location.strip()
                if profile and profile.location
                else None
            )

            # Role comparison
            role_evaluated = bool(preferred_role and job.title)

            role_match = (
                job.title.strip().lower()
                in preferred_role.lower()
                or preferred_role.lower()
                in job.title.strip().lower()
            ) if role_evaluated else None

            # Location comparison
            location_evaluated = bool(
                candidate_location and job_details["location"]
            )

            location_match = (
                candidate_location.lower()
                == job_details["location"].strip().lower()
            ) if location_evaluated else None

            # Score only genuinely comparable criteria.
            evaluated_criteria = []
            matched_criteria = []

            if role_evaluated:
                evaluated_criteria.append("preferred_role")
                if role_match:
                    matched_criteria.append("preferred_role")

            if location_evaluated:
                evaluated_criteria.append("location")
                if location_match:
                    matched_criteria.append("location")

            score = (
                round(
                    len(matched_criteria)
                    / len(evaluated_criteria) * 100
                )
                if evaluated_criteria else None
            )

            results.append({
                "candidate_id": candidate.candidate_id,
                "name": candidate.name,
                "preferred_role": preferred_role,
                "location": candidate_location,
                "notice_period": (
                    profile.notice_period if profile else None
                ),

                "match_score": score,
                "score_type": "role_and_location_only",

                "evaluated_criteria": evaluated_criteria,
                "matched_criteria": matched_criteria,

                "criteria_results": {
                    "preferred_role": (
                        "match" if role_match is True
                        else "no_match" if role_match is False
                        else "not_evaluated"
                    ),
                    "location": (
                        "match" if location_match is True
                        else "no_match" if location_match is False
                        else "not_evaluated"
                    ),
                    "skills": "not_evaluated",
                    "experience": "not_evaluated",
                    "education": "not_evaluated",
                    "employment_history": "not_evaluated"
                },

                "unavailable_candidate_data": [
                    "Technical skills",
                    "Years of experience",
                    "Education",
                    "Employment history"
                ]
            })

        results.sort(
            key=lambda x: (
                x["match_score"] is not None,
                x["match_score"] or 0
            ),
            reverse=True
        )

        return {
            "job": job_details,
            "total_candidates_evaluated": len(results),
            "candidates": results,
            "score_explanation": (
                "Match score is calculated only from comparable "
                "preferred-role and location fields. Job skills and "
                "experience requirements are provided for context, "
                "but cannot be evaluated without corresponding "
                "structured candidate data. This is not an overall "
                "candidate suitability score."
            )
        }
