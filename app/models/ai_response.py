
from pydantic import BaseModel, Field


class AIResponse(BaseModel):
    """Standard response returned by an AI service."""

    provider: str
    model: str

    content: str = Field(min_length=1)

    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    reasoning_tokens: int = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)

    duration_seconds: float = Field(ge=0)

    fallback_used: bool = False
