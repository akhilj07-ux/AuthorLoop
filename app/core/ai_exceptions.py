
class AIServiceError(Exception):
    """Base exception for AuthorLoop AI services."""

    pass


class AIUnavailableError(AIServiceError):
    """Raised when an AI provider is unavailable."""

    pass


class AIRateLimitError(AIServiceError):
    """Raised when an AI provider's rate limit is exceeded."""

    pass


class AITimeoutError(AIServiceError):
    """Raised when an AI request times out."""

    pass


class AIAuthenticationError(AIServiceError):
    """Raised when AI authentication fails."""

    pass


class AIResponseError(AIServiceError):
    """Raised when an AI response is empty or invalid."""

    pass
