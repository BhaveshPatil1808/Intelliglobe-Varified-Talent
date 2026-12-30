
import logging

from langchain_core.messages import HumanMessage, AIMessage

from app.core.output_guardrails import (
    clean_agent_output,
    validate_agent_output,
    get_safe_fallback_message,
)

from app.agents.candidate_agent import create_candidate_agent
from app.services.conversation_service import conversation_service


logger = logging.getLogger(__name__)


async def chat_with_candidate_agent(
    candidate_id: str,
    message: str,
    conversation_id: str = None,
):
    current_conversation_id = None

    try:
        # 1. Load or create candidate-owned conversation.
        current_conversation_id, history = (
            conversation_service.load_history(
                candidate_id=candidate_id,
                conversation_id=conversation_id,
                limit=20,
            )
        )

        # 2. Reconstruct previous conversation messages.
        chat_messages = []

        for item in history:
            if item["role"] == "user":
                chat_messages.append(
                    HumanMessage(content=item["content"])
                )

            elif item["role"] == "assistant":
                chat_messages.append(
                    AIMessage(content=item["content"])
                )

        # 3. Add current candidate message.
        chat_messages.append(
            HumanMessage(content=message)
        )

        # 4. Create authenticated candidate agent.
        agent = create_candidate_agent(candidate_id)

        # 5. Execute LangGraph.
        result = await agent.ainvoke({
            "messages": chat_messages
        })

        messages = result.get("messages", [])

        # 6. Extract the final assistant response.
        final_ai_message = next(
            (
                msg for msg in reversed(messages)
                if isinstance(msg, AIMessage)
                and not getattr(msg, "tool_calls", None)
                and isinstance(msg.content, str)
                and msg.content.strip()
            ),
            None,
        )

        if not final_ai_message:
            safe_reply = get_safe_fallback_message()

            conversation_service.append_exchange(
                candidate_id=candidate_id,
                conversation_id=current_conversation_id,
                user_text=message,
                assistant_text=safe_reply,
            )

            return {
                "reply": safe_reply,
                "conversation_id": current_conversation_id,
            }

        # 7. Validate and clean the response.
        validated_output = validate_agent_output(
            final_ai_message.content
        )

        clean_output = clean_agent_output(validated_output)

        # 8. Persist only the validated exchange.
        conversation_service.append_exchange(
            candidate_id=candidate_id,
            conversation_id=current_conversation_id,
            user_text=message,
            assistant_text=clean_output,
        )

        return {
            "reply": clean_output,
            "conversation_id": current_conversation_id,
        }

    except PermissionError:
        return {
            "reply": "This conversation is not accessible.",
            "conversation_id": None,
        }

    except ValueError:
        logger.warning(
            "Candidate chat validation failed."
        )
        return {
            "reply": get_safe_fallback_message(),
            "conversation_id": current_conversation_id,
        }

    except Exception:
        # Log the traceback for backend debugging.
        # Do not log candidate messages, tokens, or sensitive data.
        logger.exception("Candidate agent execution failed.")

        return {
            "reply": get_safe_fallback_message(),
            "conversation_id": current_conversation_id,
        }
