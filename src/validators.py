"""
Validation utilities for the PDF translator.
"""
from pathlib import Path
from typing import Optional

from .config import ALLOWED_EXTENSIONS, SUPPORTED_LANGUAGES


class ValidationError(Exception):
    """Custom exception for validation errors."""

    pass


def validate_file_extension(filename: str) -> bool:
    """
    Check if file extension is allowed.

    Args:
        filename: Name of the file to validate

    Returns:
        True if extension is allowed, False otherwise
    """
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_language_code(lang_code: str) -> None:
    """
    Validate language code.

    Args:
        lang_code: Language code to validate

    Raises:
        ValidationError: If language code is not supported
    """
    if lang_code not in SUPPORTED_LANGUAGES:
        raise ValidationError(
            f"Unsupported language code: {lang_code}. "
            f"Supported languages: {', '.join(SUPPORTED_LANGUAGES.keys())}"
        )


def validate_language_pair(source_lang: str, target_lang: str) -> None:
    """
    Validate language pair for translation.

    Args:
        source_lang: Source language code
        target_lang: Target language code

    Raises:
        ValidationError: If language codes are invalid or identical
    """
    validate_language_code(source_lang)
    validate_language_code(target_lang)

    if source_lang == target_lang:
        raise ValidationError(
            "Source and target languages must be different. "
            f"Both are set to: {source_lang}"
        )


def validate_pdf_file(file_path: Path) -> None:
    """
    Validate PDF file path.

    Args:
        file_path: Path to PDF file

    Raises:
        ValidationError: If file is invalid
    """
    if not file_path.exists():
        raise ValidationError(f"File not found: {file_path}")

    if not file_path.is_file():
        raise ValidationError(f"Path is not a file: {file_path}")

    if not file_path.suffix.lower() == ".pdf":
        raise ValidationError(f"File is not a PDF: {file_path}")

    # Check if file is readable
    try:
        with open(file_path, "rb") as f:
            header = f.read(5)
            if header != b"%PDF-":
                raise ValidationError(f"Invalid PDF file: {file_path}")
    except IOError as e:
        raise ValidationError(f"Cannot read file {file_path}: {e}") from e


def validate_directory(dir_path: Path, must_exist: bool = True) -> None:
    """
    Validate directory path.

    Args:
        dir_path: Path to directory
        must_exist: Whether directory must already exist

    Raises:
        ValidationError: If directory is invalid
    """
    if must_exist and not dir_path.exists():
        raise ValidationError(f"Directory not found: {dir_path}")

    if dir_path.exists() and not dir_path.is_dir():
        raise ValidationError(f"Path is not a directory: {dir_path}")
