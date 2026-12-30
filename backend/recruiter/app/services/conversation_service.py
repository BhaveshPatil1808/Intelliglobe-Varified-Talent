from uuid import uuid4

from app.data.database import SessionLocal
from app.data.workflow_models import RecruiterConversation


MAX_HISTORY_MESSAGES = 30


def get_or_create_conversation(thread_id, recruiter):
    db = SessionLocal()

    try:
        if thread_id:
            existing = (
                db.query(RecruiterConversation)
                .filter(
                    RecruiterConversation.conversation_id == thread_id,
                    RecruiterConversation.employer_id
                    == recruiter["employer_id"],
                    RecruiterConversation.recruiter_id
                    == recruiter["recruiter_id"],
                )
                .first()
            )

            if not existing:
                from fastapi import HTTPException
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found."
                )

            return thread_id

        return str(uuid4())

    finally:
        db.close()


def load_conversation_history(thread_id, recruiter):
    db = SessionLocal()

    try:
        messages = (
            db.query(RecruiterConversation)
            .filter(
                RecruiterConversation.conversation_id == thread_id,
                RecruiterConversation.employer_id
                == recruiter["employer_id"],
                RecruiterConversation.recruiter_id
                == recruiter["recruiter_id"],
            )
            .order_by(RecruiterConversation.created_at.desc())
            .limit(MAX_HISTORY_MESSAGES)
            .all()
        )

        messages.reverse()

        return [
            {"role": item.role, "content": item.content}
            for item in messages
        ]

    finally:
        db.close()


def save_conversation_message(thread_id, role, content, recruiter):
    db = SessionLocal()

    try:
        message = RecruiterConversation(
            message_id=str(uuid4()),
            conversation_id=thread_id,
            employer_id=recruiter["employer_id"],
            recruiter_id=recruiter["recruiter_id"],
            role=role,
            content=content,
        )

        db.add(message)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()