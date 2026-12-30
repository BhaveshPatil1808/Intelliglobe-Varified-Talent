from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    String,
    func
)

from sqlalchemy.orm import (
    declarative_base,
    relationship
)

CandidateReadBase = declarative_base()


class Candidate(CandidateReadBase):

    __tablename__ = "candidates"

    candidate_id = Column(
        String(50),
        primary_key=True
    )

    name = Column(
        String(150),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    profile = relationship(
        "CandidateProfile",
        back_populates="candidate",
        uselist=False
    )


class CandidateProfile(CandidateReadBase):

    __tablename__ = "candidate_profiles"

    candidate_id = Column(
        String(50),
        ForeignKey(
            "candidates.candidate_id",
            ondelete="CASCADE"
        ),
        primary_key=True
    )

    preferred_role = Column(
        String(150),
        nullable=True
    )

    location = Column(
        String(150),
        nullable=True
    )

    notice_period = Column(
        String(100),
        nullable=True
    )

    candidate = relationship(
        "Candidate",
        back_populates="profile"
    )