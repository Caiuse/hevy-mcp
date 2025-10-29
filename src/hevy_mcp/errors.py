"""Custom exceptions for Hevy MCP server."""


class HevyMCPError(Exception):
    """Base exception for Hevy MCP server."""
    pass


class ConfigurationError(HevyMCPError):
    """Configuration validation failed."""
    pass


class HevyAPIError(HevyMCPError):
    """Base exception for Hevy API errors."""
    pass


class AuthenticationError(HevyAPIError):
    """API authentication failed."""
    pass


class RateLimitError(HevyAPIError):
    """API rate limit exceeded."""
    pass


class NotFoundError(HevyAPIError):
    """Requested resource not found."""
    pass


class NetworkError(HevyAPIError):
    """Network connectivity issue."""
    pass
