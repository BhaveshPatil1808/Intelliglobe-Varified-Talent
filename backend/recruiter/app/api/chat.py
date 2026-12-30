
from fastapi import APIRouter, Depends, HTTPException

from app.agents.recruiter_agent import ask_recruiter_agent
from app.schemas.chat import ChatRequest, ChatResponse
from app.core.security import get_current_recruiter
import logging

logger = logging.getLogger(__name__)
from app.services.conversation_service import (
    get_or_create_conversation,
    load_conversation_history,
    save_conversation_message
)

router = APIRouter(prefix="/api", tags=["Recruiter Agent"])


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    recruiter: dict = Depends(get_current_recruiter)
):
    thread_id = get_or_create_conversation(
        request.thread_id,
        recruiter
    )

    try:
        history = load_conversation_history(
            thread_id,
            recruiter
        )

        answer = ask_recruiter_agent(
            request.message,
            recruiter,
            history
        )

        save_conversation_message(
            thread_id,
            "user",
            request.message,
            recruiter
        )

        save_conversation_message(
            thread_id,
            "assistant",
            answer,
            recruiter
        )

        return ChatResponse(
            response=answer,
            thread_id=thread_id
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Recruiter Agent chat processing failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Recruiter Agent could not process the request."
        )
