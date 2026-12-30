from fastapi import APIRouter, Depends

from app.core.security import get_current_recruiter
from app.schemas.recruitment import (
    ShortlistRequest,
    StageUpdateRequest
)

from app.services.recruitment_service import (
    shortlist_candidate,
    update_candidate_stage,
    get_shortlist,
    get_recruitment_pipeline
)

from app.services.matching_service import match_candidates

router = APIRouter(
    prefix="/api/recruitment",
    tags=["Recruitment Workflow"]
)


@router.get("/jobs/{job_id}/matches")
def discover_candidates(
    job_id: str,
    recruiter=Depends(get_current_recruiter)
):
    result = match_candidates(
        job_id,
        recruiter["employer_id"]
    )

    if result is None:
        from fastapi import HTTPException
        raise HTTPException(404, "Open job not found")

    return result


@router.post("/shortlist", status_code=201)
def shortlist(
    request: ShortlistRequest,
    recruiter=Depends(get_current_recruiter)
):
    return shortlist_candidate(
        request.job_id,
        request.candidate_id,
        recruiter
    )


@router.get("/jobs/{job_id}/shortlist")
def shortlist_list(
    job_id: str,
    recruiter=Depends(get_current_recruiter)
):
    return get_shortlist(job_id, recruiter)


@router.patch("/stage")
def update_stage(
    request: StageUpdateRequest,
    recruiter=Depends(get_current_recruiter)
):
    return update_candidate_stage(
        request.job_id,
        request.candidate_id,
        request.stage,
        request.notes,
        recruiter
    )
    
    

@router.get("/jobs/{job_id}/pipeline")
def recruitment_pipeline(
    job_id: str,
    recruiter=Depends(get_current_recruiter)
):
    return get_recruitment_pipeline(job_id, recruiter)
