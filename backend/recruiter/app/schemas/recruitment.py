from pydantic import BaseModel, Field


class ShortlistRequest(BaseModel):
    job_id: str = Field(min_length=36, max_length=36)
    candidate_id: str = Field(min_length=1, max_length=50)


class StageUpdateRequest(BaseModel):
    job_id: str
    candidate_id: str
    stage: str
    notes: str | None = Field(default=None, max_length=2000)