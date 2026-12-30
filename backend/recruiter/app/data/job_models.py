
import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    DateTime,
    JSON,
    func,
)

from sqlalchemy.orm import declarative_base


JobBase = declarative_base()


class Job(JobBase):
    __tablename__ = "recruiter_jobs"

    job_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    location = Column(String(150), nullable=True)
    employment_type = Column(String(50), nullable=True)

    experience_min_years = Column(Integer, nullable=True)
    experience_max_years = Column(Integer, nullable=True)

    required_skills = Column(JSON, nullable=False, default=list)
    qualifications = Column(Text, nullable=True)
    employer_id = Column(
        String(36),
        nullable=True,
        index=True
    )
    status = Column(
        String(20),
        nullable=False,
        default="open",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
