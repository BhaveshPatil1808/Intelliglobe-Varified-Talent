
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict, model_validator


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(min_length=10)

    location: Optional[str] = Field(default=None, max_length=150)
    employment_type: Optional[str] = Field(default=None, max_length=50)

    experience_min_years: Optional[int] = Field(default=None, ge=0)
    experience_max_years: Optional[int] = Field(default=None, ge=0)

    required_skills: list[str] = Field(default_factory=list)
    qualifications: Optional[str] = None

    @model_validator(mode="after")
    def validate_experience(self):
        minimum = self.experience_min_years
        maximum = self.experience_max_years

        if minimum is not None and maximum is not None:
            if maximum < minimum:
                raise ValueError(
                    "Maximum experience cannot be less than minimum experience."
                )

        return self


class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=200)
    description: Optional[str] = Field(default=None, min_length=10)

    location: Optional[str] = Field(default=None, max_length=150)
    employment_type: Optional[str] = Field(default=None, max_length=50)

    experience_min_years: Optional[int] = Field(default=None, ge=0)
    experience_max_years: Optional[int] = Field(default=None, ge=0)

    required_skills: Optional[list[str]] = None
    qualifications: Optional[str] = None

    @model_validator(mode="after")
    def validate_experience(self):
        minimum = self.experience_min_years
        maximum = self.experience_max_years

        if minimum is not None and maximum is not None:
            if maximum < minimum:
                raise ValueError(
                    "Maximum experience cannot be less than minimum experience."
                )

        return self


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_id: str
    title: str
    description: str
    location: Optional[str]
    employment_type: Optional[str]
    experience_min_years: Optional[int]
    experience_max_years: Optional[int]
    required_skills: list[str]
    qualifications: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime
