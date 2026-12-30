
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    thread_id: str | None = Field(default=None, min_length=36, max_length=36)


class ChatResponse(BaseModel):
    response: str
    thread_id: str
