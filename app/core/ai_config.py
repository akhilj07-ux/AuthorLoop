
import os

from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr


BASE_DIR = Path(__file__).resolve().parents[2]


class AIConfig(BaseModel):
    """Configuration for AuthorLoop's AI services."""

    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)
    fallback_model: str | None = None

    api_key: SecretStr

    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
    )

    max_output_tokens: int = Field(
        default=2048,
        gt=0,
    )

    timeout_seconds: int = Field(
        default=60,
        gt=0,
    )


def load_ai_config() -> AIConfig:
    """Load and validate AI configuration."""

    load_dotenv(BASE_DIR / ".env")

    provider = os.getenv(
        "LLM_PROVIDER", ""
    ).strip().lower()

    model = os.getenv(
        "LLM_MODEL", ""
    ).strip()

    fallback_model = os.getenv(
        "LLM_FALLBACK_MODEL", ""
    ).strip() or None

    if provider != "gemini":
        raise ValueError(
            "The configured AI provider is not supported."
        )

    if not model:
        raise ValueError(
            "LLM_MODEL is missing from the .env file."
        )

    api_key = os.getenv(
        "GEMINI_API_KEY", ""
    ).strip()

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing from the .env file."
        )

    return AIConfig(
        provider=provider,
        model=model,
        fallback_model=fallback_model,
        api_key=api_key,
        temperature=0.7,
        max_output_tokens=2048,
        timeout_seconds=60,
    )
