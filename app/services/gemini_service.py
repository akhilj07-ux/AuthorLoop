
import logging

from time import perf_counter

import httpx

from google import genai
from google.genai import types, errors

from app.core.ai_config import AIConfig, load_ai_config

from app.core.ai_exceptions import (
    AIServiceError,
    AIUnavailableError,
    AIRateLimitError,
    AITimeoutError,
    AIAuthenticationError,
    AIResponseError,
)

from app.models.ai_response import AIResponse


logger = logging.getLogger(__name__)


class GeminiService:
    """Reusable AI generation service for AuthorLoop."""

    def __init__(
        self,
        config: AIConfig | None = None,
    ):
        self.config = (
            config if config is not None
            else load_ai_config()
        )

    def generate(self, prompt: str) -> AIResponse:
        """Generate content with optional model fallback."""

        prompt = prompt.strip()

        if not prompt:
            raise ValueError(
                "The AI prompt cannot be empty."
            )

        start_time = perf_counter()

        try:
            return self._generate_with_model(
                prompt=prompt,
                model=self.config.model,
                fallback_used=False,
                start_time=start_time,
            )

        except AIUnavailableError:

            fallback_model = self.config.fallback_model

            if (
                not fallback_model
                or fallback_model == self.config.model
            ):
                raise

            logger.warning(
                "Primary model %s unavailable. "
                "Attempting fallback model %s.",
                self.config.model,
                fallback_model,
            )

            return self._generate_with_model(
                prompt=prompt,
                model=fallback_model,
                fallback_used=True,
                start_time=start_time,
            )

    def _generate_with_model(
        self,
        prompt: str,
        model: str,
        fallback_used: bool,
        start_time: float,
    ) -> AIResponse:
        """Generate content using a specific Gemini model."""

        try:

            with genai.Client(
                api_key=(
                    self.config.api_key.get_secret_value()
                ),
                http_options=types.HttpOptions(
                    timeout=(
                        self.config.timeout_seconds * 1000
                    ),
                    retry_options=types.HttpRetryOptions(
                        attempts=1,
                    ),
                ),
            ) as client:

                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=self.config.temperature,
                        max_output_tokens=(
                            self.config.max_output_tokens
                        ),
                    ),
                )

        except errors.APIError as error:

            status_code = error.code

            if status_code in (500, 502, 503, 504):
                raise AIUnavailableError(
                    "The AI model is temporarily unavailable."
                ) from error

            if status_code == 429:
                raise AIRateLimitError(
                    "The AI usage limit has been reached. "
                    "Please check your quota or try again later."
                ) from error

            if status_code in (401, 403):
                raise AIAuthenticationError(
                    "AI authentication or access failed."
                ) from error

            raise AIServiceError(
                f"The AI request failed with status "
                f"{status_code}."
            ) from error

        except (httpx.TimeoutException, TimeoutError) as error:

            raise AITimeoutError(
                "The AI request timed out."
            ) from error

        except httpx.TransportError as error:

            raise AIServiceError(
                "Unable to communicate with the AI provider."
            ) from error

        content = (response.text or "").strip()

        if not content:
            raise AIResponseError(
                "The AI model returned an empty response."
            )

        usage = response.usage_metadata

        duration = perf_counter() - start_time

        return AIResponse(
            provider=self.config.provider,
            model=model,
            content=content,
            input_tokens=(
                usage.prompt_token_count or 0
                if usage else 0
            ),
            output_tokens=(
                usage.candidates_token_count or 0
                if usage else 0
            ),
            reasoning_tokens=(
                usage.thoughts_token_count or 0
                if usage else 0
            ),
            total_tokens=(
                usage.total_token_count or 0
                if usage else 0
            ),
            duration_seconds=round(duration, 2),
            fallback_used=fallback_used,
        )
