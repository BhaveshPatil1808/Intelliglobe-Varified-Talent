import uuid

from sqlalchemy import Column, String, DateTime, ForeignKey, func
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Boolean
RecruiterBase = declarative_base()


class Employer(RecruiterBase):
    __tablename__ = "recruiter_employers"

    employer_id = Column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    company_name = Column(String(200), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    recruiters = relationship("Recruiter", back_populates="employer")


class Recruiter(RecruiterBase):
    __tablename__ = "recruiter_accounts"

    recruiter_id = Column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    employer_id = Column(
        String(36),
        ForeignKey("recruiter_employers.employer_id"),
        nullable=False,
        index=True
    )

    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    role = Column(String(30), nullable=False, default="recruiter")
    status = Column(String(20), nullable=False, default="active")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    employer = relationship("Employer", back_populates="recruiters")
    
    
    
class RecruiterRefreshSession(RecruiterBase):
    __tablename__ = "recruiter_refresh_sessions"

    session_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    family_id = Column(String(36), nullable=False, index=True)

    recruiter_id = Column(
        String(36),
        ForeignKey("recruiter_accounts.recruiter_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    token_hash = Column(String(64), unique=True, nullable=False, index=True)

    expires_at = Column(DateTime(timezone=True), nullable=False)

    revoked_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )