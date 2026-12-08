
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest

from google.genai import errors

from app.core.ai_config import AIConfig

from app.core.ai_exceptions import (
    AIUnavailableError,
    AIRateLimitError,
    AITimeoutError,
    AIAuthenticationError,
    AIResponseError,
    AIServiceError,
)

from app.services.gemini_service import GeminiService


@pytest.fixture
def ai_config():
    """Provide a safe configuration for testing."""

    return AIConfig(
        provider="gemini",
        model="gemini-primary-test",
        fallback_model="gemini-fallback-test",
        api_key="fake-test-api-key",
        temperature=0.7,
        max_output_tokens=2048,
        timeout_seconds=60,
    )


@pytest.fixture
def mock_generate():
    """Replace the real Gemini client with a mock."""

    with patch(
        "app.services.gemini_service.genai.Client"
    ) as mock_client:

        client = (
            mock_client.return_value
            .__enter__.return_value
        )

        yield client.models.generate_content


def create_mock_response(
    content="Alex discovered a mysterious letter.",
):
    """Create a simulated Gemini response."""

    return SimpleNamespace(
        text=content,
        usage_metadata=SimpleNamespace(
            prompt_token_count=100,
            candidates_token_count=50,
            thoughts_token_count=0,
            total_token_count=150,
        ),
    )


def create_api_error(status_code):
    """Create a simulated Gemini API error."""

    response_json = {
        "error": {
            "code": status_code,
            "message": "Simulated API failure",
        }
    }

    error_class = (
        errors.ServerError
        if status_code >= 500
        else errors.ClientError
    )

    return error_class(
        status_code,
        response_json,
        None,
    )


def test_successful_generation(
    ai_config,
    mock_generate,
):
    mock_generate.return_value = (
        create_mock_response()
    )

    service = GeminiService(ai_config)

    result = service.generate("Write a mystery scene.")

    assert result.content == (
        "Alex discovered a mysterious letter."
    )

    assert result.provider == "gemini"
    assert result.model == ai_config.model
    assert result.fallback_used is False
    assert result.input_tokens == 100
    assert result.output_tokens == 50
    assert result.reasoning_tokens == 0
    assert result.total_tokens == 150
    assert result.duration_seconds >= 0

    mock_generate.assert_called_once()


def test_fallback_after_primary_503(
    ai_config,
    mock_generate,
):
    mock_generate.side_effect = [
        create_api_error(503),
        create_mock_response(),
    ]

    service = GeminiService(ai_config)

    result = service.generate("Write a mystery scene.")

    assert result.model == ai_config.fallback_model
    assert result.fallback_used is True
    assert mock_generate.call_count == 2

    calls = mock_generate.call_args_list

    assert calls[0].kwargs["model"] == ai_config.model

    assert calls[1].kwargs["model"] == (
        ai_config.fallback_model
    )

    assert calls[0].kwargs["contents"] == (
        calls[1].kwargs["contents"]
    )


def test_both_models_unavailable(
    ai_config,
    mock_generate,
):
    mock_generate.side_effect = [
        create_api_error(503),
        create_api_error(503),
    ]

    service = GeminiService(ai_config)

    with pytest.raises(AIUnavailableError):
        service.generate("Write a mystery scene.")

    assert mock_generate.call_count == 2


def test_unavailable_without_fallback(
    ai_config,
    mock_generate,
):
    ai_config.fallback_model = None

    mock_generate.side_effect = create_api_error(503)

    service = GeminiService(ai_config)

    with pytest.raises(AIUnavailableError):
        service.generate("Write a mystery scene.")

    mock_generate.assert_called_once()


def test_rate_limit_does_not_trigger_fallback(
    ai_config,
    mock_generate,
):
    mock_generate.side_effect = create_api_error(429)

    service = GeminiService(ai_config)

    with pytest.raises(AIRateLimitError):
        service.generate("Write a mystery scene.")

    mock_generate.assert_called_once()


@pytest.mark.parametrize("status_code", [401, 403])
def test_authentication_error(
    ai_config,
    mock_generate,
    status_code,
):
    mock_generate.side_effect = create_api_error(
        status_code
    )

    service = GeminiService(ai_config)

    with pytest.raises(AIAuthenticationError):
        service.generate("Write a mystery scene.")

    mock_generate.assert_called_once()


def test_request_timeout(
    ai_config,
    mock_generate,
):
    mock_generate.side_effect = httpx.ReadTimeout(
        "Simulated request timeout"
    )

    service = GeminiService(ai_config)

    with pytest.raises(AITimeoutError):
        service.generate("Write a mystery scene.")

    mock_generate.assert_called_once()


def test_empty_response(
    ai_config,
    mock_generate,
):
    mock_generate.return_value = (
        create_mock_response("   ")
    )

    service = GeminiService(ai_config)

    with pytest.raises(AIResponseError):
        service.generate("Write a mystery scene.")


def test_empty_prompt(
    ai_config,
    mock_generate,
):
    service = GeminiService(ai_config)

    with pytest.raises(ValueError):
        service.generate("   ")

    mock_generate.assert_not_called()


def test_missing_usage_metadata(
    ai_config,
    mock_generate,
):
    mock_generate.return_value = SimpleNamespace(
        text="A mysterious letter appeared.",
        usage_metadata=None,
    )

    service = GeminiService(ai_config)

    result = service.generate("Write a mystery scene.")

    assert result.input_tokens == 0
    assert result.output_tokens == 0
    assert result.reasoning_tokens == 0
    assert result.total_tokens == 0


def test_unexpected_api_error(
    ai_config,
    mock_generate,
):
    mock_generate.side_effect = create_api_error(400)

    service = GeminiService(ai_config)

    with pytest.raises(AIServiceError):
        service.generate("Write a mystery scene.")

    mock_generate.assert_called_once()


def test_network_connection_error(
    ai_config,
    mock_generate,
):
    mock_generate.side_effect = httpx.ConnectError(
        "Simulated connection failure"
    )

    service = GeminiService(ai_config)

    with pytest.raises(AIServiceError):
        service.generate("Write a mystery scene.")

    mock_generate.assert_called_once()


def test_identical_fallback_model(
    ai_config,
    mock_generate,
):
    ai_config.fallback_model = ai_config.model

    mock_generate.side_effect = create_api_error(503)

    service = GeminiService(ai_config)

    with pytest.raises(AIUnavailableError):
        service.generate("Write a mystery scene.")

    mock_generate.assert_called_once()
