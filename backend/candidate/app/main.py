
import os
import hmac
from datetime import datetime, timedelta, timezone

import jwt

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    status
)
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field, ConfigDict

from app.core.input_guardrails import validate_candidate_message
from app.core.sensitive_data_guardrails import assess_sensitive_data
from app.core.security import get_current_candidate_id

from app.data.database import Base, engine
from app.data import models, workflow_models
from app.data.candidate_repository import candidate_repository

from app.services.candidate_service import chat_with_candidate_agent


app = FastAPI(
    title="IntelliGlobe Candidate AI Agent",
    version="1.5.0"
)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class ChatRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    message: str = Field(
        min_length=1,
        max_length=4000
    )

    conversation_id: str | None = Field(
        default=None,
        min_length=36,
        max_length=36
    )


class DevTokenRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    candidate_id: str = Field(
        min_length=1,
        max_length=50
    )

    dev_secret: str = Field(
        min_length=32,
        max_length=200
    )


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

@app.on_event("startup")
def initialize_database():

    # Both models and workflow_models must be imported
    # before create_all so their tables are registered.

    Base.metadata.create_all(bind=engine)

    result = candidate_repository.create_demo_candidate()

    print("Database initialization:", result)


# --------------------------------------------------
# PUBLIC ENDPOINTS
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "IntelliGlobe Candidate Agent is running",
        "version": "1.5.0"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# --------------------------------------------------
# DEVELOPMENT TOKEN ISSUER
# --------------------------------------------------


@app.post("/dev/auth/token")
def create_development_token(request: DevTokenRequest):

    if (
        os.getenv("APP_ENV") != "development"
        or os.getenv("ENABLE_DEV_TOKEN_ISSUER", "false").lower() != "true"
    ):
        raise HTTPException(
            status_code=404,
            detail="Not found",
        )

    expected_secret = os.getenv("DEV_AUTH_SECRET")

    if (
        not expected_secret
        or len(expected_secret) < 32
        or not hmac.compare_digest(request.dev_secret, expected_secret)
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid development credentials",
        )

    jwt_secret = os.getenv("JWT_SECRET_KEY")
    algorithm = os.getenv("JWT_ALGORITHM", "HS256")

    if not jwt_secret or len(jwt_secret) < 32:
        raise HTTPException(
            status_code=500,
            detail="Authentication service is not configured",
        )

    if algorithm not in {"HS256", "HS384", "HS512"}:
        raise HTTPException(
            status_code=500,
            detail="Authentication algorithm is not supported",
        )

    candidate = candidate_repository.get_candidate(
        request.candidate_id
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        )

    now = datetime.now(timezone.utc)

    try:
        expiry_minutes = int(
            os.getenv("JWT_EXPIRE_MINUTES", "15")
        )
    except ValueError:
        raise HTTPException(
            status_code=500,
            detail="Invalid token expiry configuration",
        )

    if not 1 <= expiry_minutes <= 1440:
        raise HTTPException(
            status_code=500,
            detail="Invalid token expiry configuration",
        )

    payload = {
        "sub": candidate["candidate_id"],
        "iss": os.getenv(
            "JWT_ISSUER",
            "intelliglobe-candidate-agent",
        ),
        "aud": os.getenv(
            "JWT_AUDIENCE",
            "intelliglobe-candidates",
        ),
        "iat": now,
        "exp": now + timedelta(minutes=expiry_minutes),
    }

    token = jwt.encode(
        payload,
        jwt_secret,
        algorithm=algorithm,
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": expiry_minutes * 60,
    }


# --------------------------------------------------
# AUTHENTICATED CANDIDATE STATUS
# --------------------------------------------------

@app.get("/candidate/{candidate_id}/status")
def candidate_status(

    candidate_id: str,

    authenticated_candidate_id: str = Depends(
        get_current_candidate_id
    )
):

    # Candidate isolation
    if candidate_id != authenticated_candidate_id:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access this candidate."
        )

    candidate = candidate_repository.get_candidate(
        authenticated_candidate_id
    )

    if not candidate:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return candidate_repository.get_status(
        authenticated_candidate_id
    )


# --------------------------------------------------
# AUTHENTICATED CANDIDATE CHAT
# --------------------------------------------------

@app.post(
    "/candidate/{candidate_id}/chat",
    response_class=PlainTextResponse
)
async def candidate_chat(

    candidate_id: str,

    request: ChatRequest,

    authenticated_candidate_id: str = Depends(
        get_current_candidate_id
    )
):

    # 1. Verify candidate identity
    if candidate_id != authenticated_candidate_id:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access this candidate."
        )

    # 2. Verify candidate exists
    candidate = candidate_repository.get_candidate(
        authenticated_candidate_id
    )

    if not candidate:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    # 3. Validate conversation ID format
    # Ownership is checked again by conversation_service.

    conversation_id = request.conversation_id

    # 4. Basic input validation
    try:

        validated_message = validate_candidate_message(
            request.message
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    # 5. Sensitive data detection
    risk_assessment = assess_sensitive_data(
        validated_message
    )

    if risk_assessment.action in ("BLOCK", "WARN"):

        raise HTTPException(
            status_code=400,
            detail={
                "risk_level": risk_assessment.risk_level,
                "action": risk_assessment.action,
                "detected_categories": risk_assessment.detected_categories,
                "message": risk_assessment.message
            }
        )

    # 6. Execute Candidate AI Agent
    try:

        result = await chat_with_candidate_agent(
            candidate_id=authenticated_candidate_id,
            message=validated_message,
            conversation_id=conversation_id
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to process your request currently."
        )

    # 7. Extract response
    reply = result.get("reply")

    if not isinstance(reply, str) or not reply.strip():

        raise HTTPException(
            status_code=500,
            detail="Unable to generate a valid response."
        )

    # 8. Return plain text and conversation ID
    response = PlainTextResponse(
        content=reply,
        status_code=200
    )

    if result.get("conversation_id"):

        response.headers["X-Conversation-ID"] = (
            result["conversation_id"]
        )

    return response
