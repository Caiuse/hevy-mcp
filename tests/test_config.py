"""Unit tests for configuration module."""

import os
import pytest
from pydantic import ValidationError
from hevy_mcp.config import HevyConfig


class TestHevyConfig:
    """Tests for HevyConfig class."""
    
    def test_config_with_all_fields(self):
        """Test configuration with all fields provided."""
        config = HevyConfig(
            api_key="test-api-key-123",
            api_base_url="https://test.api.com",
            request_timeout=60,
            log_level="DEBUG"
        )
        
        assert config.api_key == "test-api-key-123"
        assert config.api_base_url == "https://test.api.com"
        assert config.request_timeout == 60
        assert config.log_level == "DEBUG"
    
    def test_config_with_defaults(self):
        """Test configuration uses default values for optional fields."""
        config = HevyConfig(api_key="test-api-key-123")
        
        assert config.api_key == "test-api-key-123"
        assert config.api_base_url == "https://api.hevyapp.com"
        assert config.request_timeout == 30
        assert config.log_level == "INFO"
    
    def test_config_missing_api_key(self):
        """Test validation error when api_key is missing."""
        with pytest.raises(ValidationError) as exc_info:
            HevyConfig()
        
        assert "api_key" in str(exc_info.value)
    
    def test_config_empty_api_key(self):
        """Test validation error when api_key is empty."""
        with pytest.raises(ValidationError) as exc_info:
            HevyConfig(api_key="")
        
        assert "api_key cannot be empty" in str(exc_info.value)
    
    def test_config_whitespace_api_key(self):
        """Test validation error when api_key is only whitespace."""
        with pytest.raises(ValidationError) as exc_info:
            HevyConfig(api_key="   ")
        
        assert "api_key cannot be empty" in str(exc_info.value)
    
    def test_from_env_success(self, monkeypatch):
        """Test successful configuration loading from environment."""
        monkeypatch.setenv("HEVY_API_KEY", "env-api-key-456")
        monkeypatch.setenv("HEVY_API_BASE_URL", "https://custom.api.com")
        monkeypatch.setenv("HEVY_REQUEST_TIMEOUT", "45")
        monkeypatch.setenv("LOG_LEVEL", "WARNING")
        
        config = HevyConfig.from_env()
        
        assert config.api_key == "env-api-key-456"
        assert config.api_base_url == "https://custom.api.com"
        assert config.request_timeout == 45
        assert config.log_level == "WARNING"
    
    def test_from_env_with_defaults(self, monkeypatch):
        """Test configuration loading from environment with default values."""
        monkeypatch.setenv("HEVY_API_KEY", "env-api-key-789")
        # Clear other env vars to test defaults
        monkeypatch.delenv("HEVY_API_BASE_URL", raising=False)
        monkeypatch.delenv("HEVY_REQUEST_TIMEOUT", raising=False)
        monkeypatch.delenv("LOG_LEVEL", raising=False)
        
        config = HevyConfig.from_env()
        
        assert config.api_key == "env-api-key-789"
        assert config.api_base_url == "https://api.hevyapp.com"
        assert config.request_timeout == 30
        assert config.log_level == "INFO"
    
    def test_from_env_missing_api_key(self, monkeypatch):
        """Test validation error when HEVY_API_KEY is missing from environment."""
        monkeypatch.delenv("HEVY_API_KEY", raising=False)
        
        with pytest.raises(ValidationError) as exc_info:
            HevyConfig.from_env()
        
        assert "api_key" in str(exc_info.value)
    
    def test_api_key_strips_whitespace(self):
        """Test that api_key strips leading/trailing whitespace."""
        config = HevyConfig(api_key="  test-key-with-spaces  ")
        
        assert config.api_key == "test-key-with-spaces"
