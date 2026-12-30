
import uuid

from app.data.database import SessionLocal
from app.data.models import Candidate
from app.data.workflow_models import (
    CandidateConversation,
    CandidateConversationMessage,
)


class ConversationService:

    def load_history(
        self,
        candidate_id: str,
        conversation_id: str = None,
        limit: int = 20,
    ):
        if not isinstance(limit, int) or not 1 <= limit <= 100:
            raise ValueError("Invalid conversation history limit.")

        with SessionLocal() as db:
            candidate = db.query(Candidate).filter_by(
                candidate_id=candidate_id
            ).first()

            if not candidate:
                raise ValueError("Candidate not found.")

            if conversation_id:
                try:
                    conversation_id = str(uuid.UUID(conversation_id))
                except (ValueError, TypeError, AttributeError):
                    raise PermissionError(
                        "Conversation not found or not accessible."
                    )

                conversation = db.query(
                    CandidateConversation
                ).filter_by(
                    id=conversation_id,
                    candidate_id=candidate_id,
                ).first()

                if not conversation:
                    raise PermissionError(
                        "Conversation not found or not accessible."
                    )

            else:
                conversation_id = str(uuid.uuid4())

                conversation = CandidateConversation(
                    id=conversation_id,
                    candidate_id=candidate_id,
                )

                db.add(conversation)
                db.commit()

            rows = db.query(
                CandidateConversationMessage
            ).filter_by(
                conversation_id=conversation_id,
                candidate_id=candidate_id,
            ).order_by(
                CandidateConversationMessage.sequence.desc()
            ).limit(limit).all()

            rows.reverse()

            history = [
                {
                    "role": row.role,
                    "content": row.content,
                }
                for row in rows
            ]

            return conversation_id, history

    def append_exchange(
        self,
        candidate_id: str,
        conversation_id: str,
        user_text: str,
        assistant_text: str,
    ):
        if not isinstance(user_text, str) or not user_text.strip():
            raise ValueError("Invalid user message.")

        if not isinstance(assistant_text, str) or not assistant_text.strip():
            raise ValueError("Invalid assistant message.")

        with SessionLocal() as db:
            # Lock the parent conversation row to serialize appends
            # for this conversation in PostgreSQL.
            conversation = db.query(
                CandidateConversation
            ).filter_by(
                id=conversation_id,
                candidate_id=candidate_id,
            ).with_for_update().first()

            if not conversation:
                raise PermissionError(
                    "Conversation not found or not accessible."
                )

            last_message = db.query(
                CandidateConversationMessage
            ).filter_by(
                conversation_id=conversation_id,
                candidate_id=candidate_id,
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
                    content=user_text,
                ),
                CandidateConversationMessage(
                    id=str(uuid.uuid4()),
                    conversation_id=conversation_id,
                    candidate_id=candidate_id,
                    sequence=sequence + 2,
                    role="assistant",
                    content=assistant_text,
                ),
            ])

            db.commit()


conversation_service = ConversationService()
