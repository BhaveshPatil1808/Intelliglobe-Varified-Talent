
import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    Integer,
    ForeignKey,
    UniqueConstraint,
    func
)

from app.data.database import Base


# --------------------------------------------------
# SUPPORT TICKET MODEL
# --------------------------------------------------

class CandidateSupportTicket(Base):

    __tablename__ = "candidate_support_tickets"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    candidate_id = Column(
        String(50),
        ForeignKey(
            "candidates.candidate_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    category = Column(
        String(50),
        nullable=False
    )

    subject = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="OPEN"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# --------------------------------------------------
# CONVERSATION MODEL
# --------------------------------------------------

class CandidateConversation(Base):

    __tablename__ = "candidate_conversations"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    candidate_id = Column(
        String(50),
        ForeignKey(
            "candidates.candidate_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# --------------------------------------------------
# CONVERSATION MESSAGE MODEL
# --------------------------------------------------

class CandidateConversationMessage(Base):

    __tablename__ = "candidate_conversation_messages"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    conversation_id = Column(
        String(36),
        ForeignKey(
            "candidate_conversations.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    candidate_id = Column(
        String(50),
        ForeignKey(
            "candidates.candidate_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    sequence = Column(
        Integer,
        nullable=False
    )

    role = Column(
        String(20),
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "conversation_id",
            "sequence",
            name="uq_candidate_conversation_sequence"
        ),
    )
