"""
AI-Agents for Medical Diagnostics - Configuration
"""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Groq API
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"  # Reasoning model for medical diagnostics
    groq_temperature: float = 0.2  # Low temperature for consistent results
    groq_max_tokens: int = 8192  # Higher for detailed reasoning
    groq_timeout: int = 90  # Longer timeout for reasoning
    
    # Reasoning Model Configuration
    groq_reasoning_effort: str = "high"  # low, medium, high - use high for medical
    groq_reasoning_format: str = "parsed"  # raw, parsed, hidden
    
    # Database
    database_url: str = "sqlite:///./medical_diagnostics.db"
    
    # Security
    secret_key: str = "change-this-in-production"
    encryption_key: str = ""
    
    # Features
    enable_history: bool = True
    max_history_days: int = 30
    
    # API
    api_v1_prefix: str = "/api/v1"
    debug: bool = False
    
    # Agent Configuration
    agent_timeout: int = 30  # seconds
    max_retries: int = 2
    
    # Input Validation
    min_input_length: int = 50
    max_input_length: int = 10000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
