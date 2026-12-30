
from langchain_core.tools import tool

from app.services.job_service import get_all_jobs

from app.services.matching_service import match_candidates

from app.services.recruitment_service import (
    get_shortlist,
    get_recruitment_pipeline,
    shortlist_candidate as save_shortlist,
    update_candidate_stage as change_candidate_stage
)


def build_recruiter_tools(recruiter):

    @tool
    def list_my_jobs() -> dict:
        """
        List all jobs belonging to the authenticated recruiter.

        Returns job IDs, titles, locations, employment types,
        experience requirements and current statuses.

        Use this tool before matching candidates or retrieving
        a shortlist or pipeline when the recruiter refers to
        their first, latest or available job.
        """

        try:
            jobs = get_all_jobs(recruiter)

            results = []

            for job in jobs:
                results.append({
                    "job_id": job.job_id,
                    "title": job.title,
                    "location": job.location,
                    "employment_type": job.employment_type,
                    "experience_min_years": job.experience_min_years,
                    "experience_max_years": job.experience_max_years,
                    "required_skills": job.required_skills or [],
                    "status": job.status,
                    "created_at": (
                        job.created_at.isoformat()
                        if job.created_at else None
                    )
                })

            open_jobs = [
                job for job in results
                if (job["status"] or "").lower() == "open"
            ]

            return {
                "total_jobs": len(results),
                "open_jobs_count": len(open_jobs),
                "closed_jobs_count": len(results) - len(open_jobs),
                "jobs": results,
                "open_jobs": open_jobs,
                "source": "Authenticated recruiter's job records"
            }

        except Exception:
            return {
                "error": "Unable to retrieve recruiter jobs."
            }

    @tool
    def find_candidates_for_job(job_id: str) -> dict:
        """Find and rank candidates for an employer-owned open job."""

        result = match_candidates(job_id, recruiter["employer_id"])

        if result is None:
            return {"error": "Job not found or not open"}

        return result

    @tool
    def view_job_shortlist(job_id: str) -> dict:
        """
        Retrieve shortlisted candidates for an employer-owned job.

        Returns shortlist records and total candidate count.
        """

        try:
            shortlist = get_shortlist(job_id, recruiter)

            if not shortlist:
                return {
                    "success": True,
                    "job_id": job_id,
                    "total_shortlisted_candidates": 0,
                    "shortlist": [],
                    "message": "No candidates have been shortlisted for this job yet."
                }

            return {
                "success": True,
                "job_id": job_id,
                "total_shortlisted_candidates": len(shortlist),
                "shortlist": shortlist,
                "message": "Shortlist retrieved successfully."
            }

        except Exception:
            return {
                "success": False,
                "job_id": job_id,
                "total_shortlisted_candidates": 0,
                "shortlist": [],
                "message": "Unable to retrieve the shortlist for this job."
            }

    @tool
    def view_recruitment_pipeline(job_id: str) -> dict:
        """Retrieve current stages and recorded stage history."""

        return get_recruitment_pipeline(job_id, recruiter)

    @tool
    def shortlist_candidate(
        job_id: str,
        candidate_id: str,
        match_score: int | None = None,
        notes: str | None = None
    ) -> dict:
        """
        Shortlist a candidate for a job after an explicit recruiter request.
        """

        return save_shortlist(
            job_id=job_id,
            candidate_id=candidate_id,
            recruiter=recruiter,
            match_score=match_score,
            notes=notes
        )

    @tool
    def update_candidate_stage(
        job_id: str,
        candidate_id: str,
        stage: str,
        notes: str | None = None
    ) -> dict:
        """Update a shortlisted candidate's recruitment stage."""

        return change_candidate_stage(
            job_id=job_id,
            candidate_id=candidate_id,
            stage=stage,
            notes=notes,
            recruiter=recruiter
        )

    return [
        list_my_jobs,
        find_candidates_for_job,
        view_job_shortlist,
        view_recruitment_pipeline,
        shortlist_candidate,
        update_candidate_stage
    ]
