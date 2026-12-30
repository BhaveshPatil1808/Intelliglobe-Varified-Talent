
from fastapi import APIRouter, HTTPException, status, Depends

from app.core.security import get_current_recruiter

from app.schemas.job import (
    JobCreate,
    JobUpdate,
    JobResponse
)

from app.services.job_service import (
    create_job,
    get_all_jobs,
    get_job_by_id,
    update_job,
    close_job,
    count_jobs
)


router = APIRouter(
    prefix="/api/jobs",
    tags=["Job Management"]
)


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED
)
def create_job_endpoint(
    request: JobCreate,
    recruiter: dict = Depends(get_current_recruiter)
):
    try:
        return create_job(request, recruiter)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to create job."
        )


@router.get("", response_model=list[JobResponse])
def get_all_jobs_endpoint(
    recruiter: dict = Depends(get_current_recruiter)
):
    try:
        return get_all_jobs(recruiter)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve jobs."
        )


@router.get("/count")
def get_job_count_endpoint(
    recruiter: dict = Depends(get_current_recruiter)
):
    try:
        return {
            "total_jobs": count_jobs(recruiter)
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to count jobs."
        )


@router.get("/{job_id}", response_model=JobResponse)
def get_job_endpoint(
    job_id: str,
    recruiter: dict = Depends(get_current_recruiter)
):
    job = get_job_by_id(job_id, recruiter)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    return job


@router.put("/{job_id}", response_model=JobResponse)
def update_job_endpoint(
    job_id: str,
    request: JobUpdate,
    recruiter: dict = Depends(get_current_recruiter)
):
    try:
        job = update_job(
            job_id,
            request,
            recruiter
        )

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found."
            )

        return job

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to update job."
        )


@router.patch("/{job_id}/close", response_model=JobResponse)
def close_job_endpoint(
    job_id: str,
    recruiter: dict = Depends(get_current_recruiter)
):
    try:
        job = close_job(job_id, recruiter)

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found."
            )

        return job

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to close job."
        )
