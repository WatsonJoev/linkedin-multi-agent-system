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
    # Use the stable paid Gemini 2.0 Flash endpoint by default.
    # You can override this via a DEFAULT_MODEL env var if needed.
    default_model: str = field(
        default_factory=lambda: os.getenv("DEFAULT_MODEL", "google/gemini-2.0-flash-001")
    )
    default_temperature: float = 0.7
    
    # Fallback to an alternative model if the default fails
    fallback_model: str = field(
        default_factory=lambda: os.getenv("FALLBACK_MODEL", "google/gemini-2.0-flash-001")
    )
    
    # Available models (in fallback order)
    # Keep this in sync with DEFAULT_MODEL / FALLBACK_MODEL env vars if you customize them.
    fallback_models: list = field(
        default_factory=lambda: [
            os.getenv("DEFAULT_MODEL", "google/gemini-2.0-flash-001"),
            os.getenv("FALLBACK_MODEL", "google/gemini-2.0-flash-001"),
        ]
    )
    
    # Retry settings
    max_retries: int = 2
    retry_delay_base: int = 5  # seconds

    # Review loop - max iterations before approving draft
    max_review_iterations: int = field(
        default_factory=lambda: int(os.getenv("MAX_REVIEW_ITERATIONS", "3"))
    )
    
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
