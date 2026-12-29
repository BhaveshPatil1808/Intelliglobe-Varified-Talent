
import uuid

from sqlalchemy.orm import Session

from app.data.database import SessionLocal
from app.data.models import Candidate
from app.data.workflow_models import (
    CandidateConversation,
    CandidateConversationMessage
)


class ConversationService:

    def load_history(
        self,
        candidate_id: str,
        conversation_id: str = None,
        limit: int = 20
    ):

        with SessionLocal() as db:

            if not db.query(Candidate).filter_by(
                candidate_id=candidate_id
            ).first():
                raise ValueError("Candidate not found.")

            if conversation_id:

                conversation = db.query(
                    CandidateConversation
                ).filter_by(
                    id=conversation_id,
                    candidate_id=candidate_id
                ).first()

                if not conversation:
                    raise PermissionError(
                        "Conversation not found or not accessible."
                    )

            else:

                conversation = CandidateConversation(
                    id=str(uuid.uuid4()),
                    candidate_id=candidate_id
                )

                db.add(conversation)
                db.commit()
                db.refresh(conversation)

                conversation_id = conversation.id

            rows = db.query(
                CandidateConversationMessage
            ).filter_by(
                conversation_id=conversation_id,
                candidate_id=candidate_id
            ).order_by(
                CandidateConversationMessage.sequence.desc()
            ).limit(limit).all()

            rows.reverse()

            history = [
                {
                    "role": row.role,
                    "content": row.content
                }
                for row in rows
            ]

            return conversation_id, history

    def append_exchange(
        self,
        candidate_id: str,
        conversation_id: str,
        user_text: str,
        assistant_text: str
    ):

        with SessionLocal() as db:

            conversation = db.query(
                CandidateConversation
            ).filter_by(
                id=conversation_id,
                candidate_id=candidate_id
            ).first()

            if not conversation:
                raise PermissionError(
                    "Conversation not found or not accessible."
                )

            last_message = db.query(
                CandidateConversationMessage
            ).filter_by(
                conversation_id=conversation_id,
                candidate_id=candidate_id
            ).order_by(
                CandidateConversationMessage.sequence.desc()
            ).first()

            sequence = last_message.sequence if last_message else 0

            db.add_all([
                CandidateConversationMessage(
                    id=str(uuid.uuid4()),
                    conversation_id=conversation_id,
                    candidate_id=candidate_id,
                    sequence=sequence + 1,
                    role="user",
                    content=user_text
                ),
                CandidateConversationMessage(
                    id=str(uuid.uuid4()),
                    conversation_id=conversation_id,
                    candidate_id=candidate_id,
                    sequence=sequence + 2,
                    role="assistant",
                    content=assistant_text
                )
            ])

            db.commit()


conversation_service = ConversationService()
