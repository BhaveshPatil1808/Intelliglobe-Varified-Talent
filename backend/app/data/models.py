
from sqlalchemy import (
    Column,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    Text,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import relationship

from app.data.database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    candidate_id = Column(String(50), primary_key=True)
    name = Column(String(150), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    profile = relationship(
        "CandidateProfile",
        back_populates="candidate",
        uselist=False,
        cascade="all, delete-orphan"
    )

    documents = relationship(
        "CandidateDocument",
        back_populates="candidate",
        cascade="all, delete-orphan"
    )

    consents = relationship(
        "CandidateConsent",
        back_populates="candidate",
        cascade="all, delete-orphan"
    )


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    candidate_id = Column(
        String(50),
        ForeignKey("candidates.candidate_id", ondelete="CASCADE"),
        primary_key=True
    )

    preferred_role = Column(String(150), nullable=True)
    location = Column(String(150), nullable=True)
    notice_period = Column(String(100), nullable=True)

    candidate = relationship(
        "Candidate",
        back_populates="profile"
    )


class CandidateDocument(Base):
    __tablename__ = "candidate_documents"

    id = Column(String(50), primary_key=True)

    candidate_id = Column(
        String(50),
        ForeignKey("candidates.candidate_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    document_type = Column(String(100), nullable=False)
    status = Column(String(30), nullable=False, default="pending")

    # Store document metadata/reference only.
    # Actual document bytes belong in secure object storage.
    storage_key = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    candidate = relationship(
        "Candidate",
        back_populates="documents"
    )

    __table_args__ = (
        UniqueConstraint(
            "candidate_id",
            "document_type",
            name="uq_candidate_document_type"
        ),
    )


class CandidateConsent(Base):
    __tablename__ = "candidate_consents"

    id = Column(String(50), primary_key=True)

    candidate_id = Column(
        String(50),
        ForeignKey("candidates.candidate_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    consent_type = Column(String(100), nullable=False)
    purpose = Column(Text, nullable=False)
    granted = Column(Boolean, nullable=False, default=False)
    captured_at = Column(DateTime(timezone=True), nullable=True)

    candidate = relationship(
        "Candidate",
        back_populates="consents"
    )
