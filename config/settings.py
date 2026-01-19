"""Application settings and configuration."""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
AGENTS_DIR = PROJECT_ROOT / "agents"


@dataclass
class Settings:
    """Application settings."""
    
    # API Configuration
    openrouter_api_key: str = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY", ""))
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    
    # Default model settings
    default_model: str = "google/gemini-2.0-flash-exp:free"
    default_temperature: float = 0.7
    
    # Fallback to cheapest paid model if free model fails
    fallback_model: str = "google/gemini-2.0-flash-001"
    
    # Available models (in fallback order) - free first, then cheapest paid
    fallback_models: list = field(default_factory=lambda: [
        "google/gemini-2.0-flash-exp:free",  # Primary free model
        "google/gemini-2.0-flash-001",        # Cheapest paid fallback
    ])
    
    # Retry settings
    max_retries: int = 2
    retry_delay_base: int = 5  # seconds
    
    # Paths
    project_root: Path = field(default_factory=lambda: PROJECT_ROOT)
    data_dir: Path = field(default_factory=lambda: DATA_DIR)
    
    def validate(self) -> bool:
        """Validate required settings."""
        if not self.openrouter_api_key:
            raise ValueError(
                "OPENROUTER_API_KEY not found. "
                "Please set it in your .env file."
            )
        return True


# Singleton instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
