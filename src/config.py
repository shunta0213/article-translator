"""
Configuration module for the PDF translator application.
"""
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class OllamaConfig:
    """Ollama service configuration."""

    host: str
    model: str
    thread_count: int = 1
    output_mode: str = "mono"  # "mono" or "dual"

    @classmethod
    def from_env(cls) -> "OllamaConfig":
        """Create configuration from environment variables."""
        return cls(
            host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
            model=os.getenv("OLLAMA_MODEL", "gemma2:2b"),
            thread_count=int(os.getenv("OLLAMA_THREADS", "1")),
            output_mode=os.getenv("PDF_OUTPUT_MODE", "mono"),
        )


@dataclass
class TranslationConfig:
    """Translation service configuration."""

    source_lang: str
    target_lang: str

    @classmethod
    def from_env(cls) -> "TranslationConfig":
        """Create configuration from environment variables."""
        return cls(
            source_lang=os.getenv("SOURCE_LANG", "en"),
            target_lang=os.getenv("TARGET_LANG", "ja"),
        )


@dataclass
class FlaskConfig:
    """Flask application configuration."""

    secret_key: str
    debug: bool
    max_content_length: int
    host: str
    port: int

    @classmethod
    def from_env(cls) -> "FlaskConfig":
        """Create configuration from environment variables."""
        return cls(
            secret_key=os.getenv("SECRET_KEY", "dev-secret-key-change-in-production"),
            debug=os.getenv("DEBUG", "False").lower() == "true",
            max_content_length=int(os.getenv("MAX_CONTENT_LENGTH", str(50 * 1024 * 1024))),
            host=os.getenv("FLASK_HOST", "0.0.0.0"),
            port=int(os.getenv("FLASK_PORT", "8000")),
        )


@dataclass
class PathConfig:
    """File path configuration."""

    input_dir: Path
    output_dir: Path

    def __post_init__(self):
        """Ensure directories exist."""
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls) -> "PathConfig":
        """Create configuration from environment variables."""
        return cls(
            input_dir=Path(os.getenv("INPUT_DIR", "/app/input")),
            output_dir=Path(os.getenv("OUTPUT_DIR", "/app/output")),
        )


@dataclass
class AppConfig:
    """Main application configuration."""

    ollama: OllamaConfig
    translation: TranslationConfig
    flask: FlaskConfig
    paths: PathConfig

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Create complete configuration from environment variables."""
        return cls(
            ollama=OllamaConfig.from_env(),
            translation=TranslationConfig.from_env(),
            flask=FlaskConfig.from_env(),
            paths=PathConfig.from_env(),
        )


# Language code mapping
SUPPORTED_LANGUAGES = {
    "en": "English",
    "ja": "Japanese",
    "zh": "Chinese",
    "ko": "Korean",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
}

# Allowed file extensions
ALLOWED_EXTENSIONS = {"pdf"}
