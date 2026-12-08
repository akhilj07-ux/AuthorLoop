
import pytest

from app.core.ai_exceptions import (
    AIServiceError,
    AIUnavailableError,
    AIRateLimitError,
    AITimeoutError,
    AIAuthenticationError,
    AIResponseError,
)


@pytest.mark.parametrize(
    "exception_class",
    [
        AIUnavailableError,
        AIRateLimitError,
        AITimeoutError,
        AIAuthenticationError,
        AIResponseError,
    ],
)
def test_ai_exception_inherits_from_base(
    exception_class,
):
    assert issubclass(
        exception_class,
        AIServiceError,
    )


def test_ai_exception_preserves_message():
    error = AIUnavailableError(
        "AI provider is temporarily unavailable."
    )

    assert str(error) == (
        "AI provider is temporarily unavailable."
    )


def test_specific_ai_error_can_be_caught_by_base():
    with pytest.raises(AIServiceError):
        raise AITimeoutError(
            "AI request timed out."
        )
