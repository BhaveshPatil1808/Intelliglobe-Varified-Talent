from fastapi import APIRouter, Depends

from app.core.security import get_current_recruiter
from app.data.database import SessionLocal
from app.data.job_models import Job
from app.data.workflow_models import Shortlist
from app.data.candidate_models import Candidate


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Recruiter Dashboard"]
)


@router.get("/summary")
def get_dashboard_summary(
    recruiter: dict = Depends(get_current_recruiter)
):
    db = SessionLocal()

    try:
        employer_id = recruiter["employer_id"]

        total_jobs = (
            db.query(Job)
            .filter(Job.employer_id == employer_id)
            .count()
        )

        open_jobs = (
            db.query(Job)
            .filter(
                Job.employer_id == employer_id,
                Job.status == "open"
            )
            .count()
        )

        closed_jobs = (
            db.query(Job)
            .filter(
                Job.employer_id == employer_id,
                Job.status == "closed"
            )
            .count()
        )

        total_candidates = db.query(Candidate).count()

        shortlist_records = (
            db.query(Shortlist)
            .filter(Shortlist.employer_id == employer_id)
            .all()
        )

        stage_counts = {
            "shortlisted": 0,
            "interview": 0,
            "selected": 0,
            "rejected": 0,
            "on_hold": 0,
            "discovered": 0,
        }

        for record in shortlist_records:
            stage = (record.status or "").lower()

            if stage in stage_counts:
                stage_counts[stage] += 1

        return {
            "total_jobs": total_jobs,
            "open_jobs": open_jobs,
            "closed_jobs": closed_jobs,
            "total_candidates": total_candidates,
            "total_shortlisted": len(shortlist_records),
            "stage_counts": stage_counts,
        }

    finally:
        db.close()