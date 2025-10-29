"""Configuration management for Hevy MCP server."""

import os
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class HevyConfig(BaseModel):
    """Configuration for Hevy MCP server."""
    
    api_key: str = Field(..., description="Hevy API key (required)")
    api_base_url: str = Field(
        default="https://api.hevyapp.com",
        description="Base URL for Hevy API"
    )
    request_timeout: int = Field(
        default=30,
        description="Request timeout in seconds"
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    
    @field_validator("api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Validate that api_key is not empty."""
        if not v or not v.strip():
            raise ValueError("api_key cannot be empty")
        return v.strip()
    
    @classmethod
    def from_env(cls) -> "HevyConfig":
        """Load configuration from environment variables.
        
        Returns:
            HevyConfig: Configuration instance loaded from environment.
            
        Raises:
            ValueError: If required environment variables are missing.
        """
        api_key = os.getenv("HEVY_API_KEY", "")
        api_base_url = os.getenv("HEVY_API_BASE_URL", "https://api.hevyapp.com")
        request_timeout = int(os.getenv("HEVY_REQUEST_TIMEOUT", "30"))
        log_level = os.getenv("LOG_LEVEL", "INFO")
        
        return cls(
            api_key=api_key,
            api_base_url=api_base_url,
            request_timeout=request_timeout,
            log_level=log_level
        )
