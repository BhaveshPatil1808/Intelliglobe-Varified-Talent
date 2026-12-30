import uuid
from sqlalchemy import Text
from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text,
    UniqueConstraint, func
)
from sqlalchemy.orm import declarative_base

from datetime import datetime
WorkflowBase = declarative_base()


class Shortlist(WorkflowBase):
    __tablename__ = "recruiter_shortlists"

    shortlist_id = Column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    employer_id = Column(String(36), nullable=False, index=True)
    job_id = Column(String(36), nullable=False, index=True)
    candidate_id = Column(String(50), nullable=False, index=True)

    recruiter_id = Column(String(36), nullable=False)

    match_score = Column(String(10), nullable=True)
    notes = Column(Text, nullable=True)

    status = Column(String(30), nullable=False, default="shortlisted")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "employer_id",
            "job_id",
            "candidate_id",
            name="uq_employer_job_candidate"
        ),
    )


class RecruitmentStage(WorkflowBase):
    __tablename__ = "recruitment_stages"

    stage_id = Column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    employer_id = Column(String(36), nullable=False, index=True)
    job_id = Column(String(36), nullable=False, index=True)
    candidate_id = Column(String(50), nullable=False, index=True)

    stage = Column(
        String(40),
        nullable=False,
        default="discovered"
    )

    updated_by = Column(String(36), nullable=False)

    notes = Column(Text, nullable=True)

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    

class RecruiterConversation(WorkflowBase):
    __tablename__ = "recruiter_conversations"

    message_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    conversation_id = Column(
        String(36),
        nullable=False,
        index=True
    )

    employer_id = Column(
        String(36),
        nullable=False,
        index=True
    )

    recruiter_id = Column(
        String(36),
        nullable=False,
        index=True
    )

    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )