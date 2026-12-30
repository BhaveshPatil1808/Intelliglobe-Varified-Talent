
from sqlalchemy import select, func

from app.data.database import SessionLocal
from app.data.job_models import Job
from app.schemas.job import JobCreate, JobUpdate


def create_job(data: JobCreate, recruiter):
    with SessionLocal() as session:
        job_data = data.model_dump()

        # Employer identity comes from the authenticated token.
        job_data["employer_id"] = recruiter["employer_id"]

        job = Job(**job_data)

        session.add(job)
        session.commit()
        session.refresh(job)

        return job


def get_all_jobs(recruiter):
    with SessionLocal() as session:
        return session.scalars(
            select(Job)
            .where(
                Job.employer_id == recruiter["employer_id"]
            )
            .order_by(Job.created_at.desc())
        ).all()


def get_job_by_id(job_id, recruiter):
    with SessionLocal() as session:
        return session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == recruiter["employer_id"]
            )
        )


def update_job(job_id, data: JobUpdate, recruiter):
    with SessionLocal() as session:
        job = session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == recruiter["employer_id"]
            )
        )

        if not job:
            return None

        updates = data.model_dump(exclude_unset=True)

        # Never allow the client to change ownership.
        updates.pop("employer_id", None)
        updates.pop("job_id", None)

        for field, value in updates.items():
            setattr(job, field, value)

        minimum = job.experience_min_years
        maximum = job.experience_max_years

        if (
            minimum is not None
            and maximum is not None
            and maximum < minimum
        ):
            raise ValueError(
                "Maximum experience cannot be less than minimum experience."
            )

        session.commit()
        session.refresh(job)

        return job


def close_job(job_id, recruiter):
    with SessionLocal() as session:
        job = session.scalar(
            select(Job).where(
                Job.job_id == job_id,
                Job.employer_id == recruiter["employer_id"]
            )
        )

        if not job:
            return None

        job.status = "closed"

        session.commit()
        session.refresh(job)

        return job


def count_jobs(recruiter):
    with SessionLocal() as session:
        total = session.scalar(
            select(func.count())
            .select_from(Job)
            .where(
                Job.employer_id == recruiter["employer_id"]
            )
        )

        return total or 0
