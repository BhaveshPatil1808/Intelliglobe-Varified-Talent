
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from app.core.output_guardrails import (
    clean_agent_output,
    validate_agent_output,
    get_safe_fallback_message
)

from app.agents.candidate_agent import create_candidate_agent

from app.services.conversation_service import conversation_service


async def chat_with_candidate_agent(
    candidate_id: str,
    message: str,
    conversation_id: str = None
):

    try:

        # 1. Load or create candidate-owned conversation
        conversation_id, history = conversation_service.load_history(
            candidate_id=candidate_id,
            conversation_id=conversation_id,
            limit=20
        )

        # 2. Reconstruct LangChain message history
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

        # 3. Add current candidate message
        chat_messages.append(
            HumanMessage(content=message)
        )

        # 4. Create candidate agent
        agent = create_candidate_agent(candidate_id)

        # 5. Execute LangGraph agent
        result = await agent.ainvoke({
            "messages": chat_messages
        })

        messages = result.get("messages", [])

        # 6. Extract final AI response
        final_ai_message = next(
            (
                msg for msg in reversed(messages)
                if isinstance(msg, AIMessage)
                and not getattr(msg, "tool_calls", None)
                and isinstance(msg.content, str)
                and msg.content.strip()
            ),
            None
        )

        if not final_ai_message:
            return {
                "reply": get_safe_fallback_message(),
                "conversation_id": conversation_id
            }

        raw_output = final_ai_message.content

        # 7. Validate AI response
        validated_output = validate_agent_output(raw_output)

        clean_output = clean_agent_output(validated_output)

        # 8. Persist successful exchange
        conversation_service.append_exchange(
            candidate_id=candidate_id,
            conversation_id=conversation_id,
            user_text=message,
            assistant_text=clean_output
        )

        return {
            "reply": clean_output,
            "conversation_id": conversation_id
        }

    except PermissionError:
        return {
            "reply": "This conversation is not accessible.",
            "conversation_id": None
        }

    except ValueError:
        return {
            "reply": get_safe_fallback_message(),
            "conversation_id": conversation_id
        }

    except Exception:
        # Do not expose internal errors or database details.
        return {
            "reply": get_safe_fallback_message(),
            "conversation_id": conversation_id
        }
