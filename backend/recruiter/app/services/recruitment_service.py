
from fastapi import HTTPException
from sqlalchemy import select

from app.data.database import SessionLocal
from app.data.job_models import Job
from app.data.candidate_models import Candidate
from app.data.workflow_models import Shortlist, RecruitmentStage


ALLOWED_STAGES = {
    "discovered",
    "shortlisted",
    "interview",
    "selected",
    "rejected",
    "on_hold"
}


def shortlist_candidate(
    job_id,
    candidate_id,
    recruiter,
    match_score=None,
    notes=None
):
    if match_score is not None:
        if not 0 <= match_score <= 100:
            raise HTTPException(
                status_code=422,
                detail="Match score must be between 0 and 100"
            )

    with SessionLocal() as session:
        employer_id = recruiter["employer_id"]

        job = session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == employer_id,
                Job.status == "open"
            )
        )

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Open job not found"
            )

        candidate = session.get(Candidate, candidate_id)

        if not candidate:
            raise HTTPException(
                status_code=404,
                detail="Candidate not found"
            )

        existing = session.scalar(
            select(Shortlist).where(
                Shortlist.employer_id == employer_id,
                Shortlist.job_id == job_id,
                Shortlist.candidate_id == candidate_id
            )
        )

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Candidate already shortlisted"
            )

        record = Shortlist(
            employer_id=employer_id,
            job_id=job_id,
            candidate_id=candidate_id,
            recruiter_id=recruiter["recruiter_id"],
            status="shortlisted",
            match_score=(
                str(match_score)
                if match_score is not None
                else None
            ),
            notes=notes
        )

        stage_record = RecruitmentStage(
            employer_id=employer_id,
            job_id=job_id,
            candidate_id=candidate_id,
            stage="shortlisted",
            updated_by=recruiter["recruiter_id"],
            notes=notes
        )

        session.add(record)
        session.add(stage_record)

        session.commit()
        session.refresh(record)

        return {
            "success": True,
            "shortlist_id": record.shortlist_id,
            "candidate_id": candidate_id,
            "job_id": job_id,
            "status": record.status,
            "match_score": record.match_score
        }


def update_candidate_stage(
    job_id,
    candidate_id,
    stage,
    notes,
    recruiter
):
    if stage not in ALLOWED_STAGES:
        raise HTTPException(
            status_code=422,
            detail="Invalid recruitment stage"
        )

    with SessionLocal() as session:
        employer_id = recruiter["employer_id"]

        job = session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == employer_id
            )
        )

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )

        shortlist = session.scalar(
            select(Shortlist).where(
                Shortlist.employer_id == employer_id,
                Shortlist.job_id == job_id,
                Shortlist.candidate_id == candidate_id
            )
        )

        if not shortlist:
            raise HTTPException(
                status_code=404,
                detail="Candidate must be shortlisted first"
            )

        record = RecruitmentStage(
            employer_id=employer_id,
            job_id=job_id,
            candidate_id=candidate_id,
            stage=stage,
            updated_by=recruiter["recruiter_id"],
            notes=notes
        )

        shortlist.status = stage

        session.add(record)
        session.commit()

        return {
            "success": True,
            "candidate_id": candidate_id,
            "job_id": job_id,
            "stage": stage
        }


def get_shortlist(job_id, recruiter):
    with SessionLocal() as session:
        employer_id = recruiter["employer_id"]

        job = session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == employer_id
            )
        )

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )

        results = session.execute(
            select(Shortlist, Candidate)
            .join(
                Candidate,
                Candidate.candidate_id == Shortlist.candidate_id
            )
            .where(
                Shortlist.employer_id == employer_id,
                Shortlist.job_id == job_id
            )
            .order_by(Shortlist.created_at.desc())
        ).all()

        return [
            {
                "shortlist_id": shortlist.shortlist_id,
                "candidate_id": shortlist.candidate_id,
                "candidate_name": candidate.name,
                "status": shortlist.status,
                "match_score": shortlist.match_score,
                "notes": shortlist.notes,
                "created_at": (
                    shortlist.created_at.isoformat()
                    if shortlist.created_at
                    else None
                )
            }
            for shortlist, candidate in results
        ]


def get_recruitment_pipeline(job_id, recruiter):
    with SessionLocal() as session:
        employer_id = recruiter["employer_id"]

        job = session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == employer_id
            )
        )

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )

        shortlist_records = session.scalars(
            select(Shortlist).where(
                Shortlist.employer_id == employer_id,
                Shortlist.job_id == job_id
            )
        ).all()

        stage_records = session.execute(
            select(RecruitmentStage, Candidate)
            .join(
                Candidate,
                Candidate.candidate_id == RecruitmentStage.candidate_id
            )
            .where(
                RecruitmentStage.employer_id == employer_id,
                RecruitmentStage.job_id == job_id
            )
            .order_by(
                RecruitmentStage.updated_at.asc(),
                RecruitmentStage.stage_id.asc()
            )
        ).all()

        history_by_candidate = {}

        for stage_record, candidate in stage_records:
            candidate_id = stage_record.candidate_id

            if candidate_id not in history_by_candidate:
                history_by_candidate[candidate_id] = {
                    "candidate_id": candidate_id,
                    "candidate_name": candidate.name,
                    "stage_history": []
                }

            history_by_candidate[candidate_id]["stage_history"].append({
                "stage": stage_record.stage,
                "notes": stage_record.notes,
                "updated_by": stage_record.updated_by,
                "updated_at": (
                    stage_record.updated_at.isoformat()
                    if stage_record.updated_at
                    else None
                )
            })

        candidates = []

        for shortlist in shortlist_records:
            candidate = session.get(
                Candidate,
                shortlist.candidate_id
            )

            if not candidate:
                continue

            history = history_by_candidate.get(
                shortlist.candidate_id,
                {
                    "candidate_id": shortlist.candidate_id,
                    "candidate_name": candidate.name,
                    "stage_history": []
                }
            )

            candidates.append({
                "candidate_id": shortlist.candidate_id,
                "candidate_name": candidate.name,
                "current_stage": shortlist.status,
                "match_score": shortlist.match_score,
                "stage_history": history["stage_history"]
            })

        stage_counts = {}

        for item in candidates:
            stage = item["current_stage"]

            stage_counts[stage] = (
                stage_counts.get(stage, 0) + 1
            )

        return {
            "job_id": job.job_id,
            "job_title": job.title,
            "total_shortlisted_candidates": len(candidates),
            "stage_counts": stage_counts,
            "candidates": candidates
        }
