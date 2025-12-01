#!/usr/bin/env python3
"""
CLI application for PDF translation service using Ollama.
"""
import argparse
import logging
import sys
from pathlib import Path
from typing import Optional

from .config import AppConfig, SUPPORTED_LANGUAGES
from .logging_config import setup_logging
from .translator import PDFTranslator, TranslationError, OllamaConnectionError
from .validators import (
    validate_language_pair,
    validate_pdf_file,
    validate_directory,
    ValidationError,
)


logger = logging.getLogger(__name__)


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Translate PDF files using Ollama",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Supported languages:
  {', '.join(f"{code} ({name})" for code, name in SUPPORTED_LANGUAGES.items())}

Examples:
  # Translate a single file
  %(prog)s -i paper.pdf -o paper_ja.pdf -s en -t ja

  # Translate all PDFs in a directory
  %(prog)s -i ./input -o ./output -s en -t ja

Environment variables:
  SOURCE_LANG       Default source language
  TARGET_LANG       Default target language
  OLLAMA_HOST       Ollama server URL
  OLLAMA_MODEL      Ollama model name
        """,
    )

    parser.add_argument(
        "-i",
        "--input",
        type=str,
        required=True,
        help="Input PDF file or directory",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        required=True,
        help="Output PDF file or directory",
    )
    parser.add_argument(
        "-s",
        "--source-lang",
        type=str,
        help="Source language code (default: from SOURCE_LANG env or 'en')",
    )
    parser.add_argument(
        "-t",
        "--target-lang",
        type=str,
        help="Target language code (default: from TARGET_LANG env or 'ja')",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )
    parser.add_argument(
        "--list-languages",
        action="store_true",
        help="List supported languages and exit",
    )

    return parser.parse_args()


def list_languages() -> None:
    """Print supported languages and exit."""
    print("Supported languages:")
    print()
    for code, name in sorted(SUPPORTED_LANGUAGES.items()):
        print(f"  {code:5s} - {name}")
    print()
    print(f"Total: {len(SUPPORTED_LANGUAGES)} languages")


def translate_single_file(
    translator: PDFTranslator,
    input_file: Path,
    output_file: Path,
    source_lang: str,
    target_lang: str,
) -> bool:
    """
    Translate a single PDF file.

    Returns:
        True if successful, False otherwise
    """
    try:
        validate_pdf_file(input_file)
        validate_language_pair(source_lang, target_lang)

        logger.info(f"Translating: {input_file} -> {output_file}")
        logger.info(f"Languages: {source_lang} -> {target_lang}")

        translator.translate(input_file, output_file, source_lang, target_lang)

        logger.info(f"✓ Translation completed: {output_file}")
        return True

    except ValidationError as e:
        logger.error(f"✗ Validation error: {e}")
        return False

    except OllamaConnectionError as e:
        logger.error(f"✗ Ollama connection error: {e}")
        logger.error("Please ensure Ollama is running and accessible")
        return False

    except TranslationError as e:
        logger.error(f"✗ Translation error: {e}")
        return False

    except Exception as e:
        logger.exception(f"✗ Unexpected error: {e}")
        return False


def translate_directory(
    translator: PDFTranslator,
    input_dir: Path,
    output_dir: Path,
    source_lang: str,
    target_lang: str,
) -> tuple[int, int]:
    """
    Translate all PDF files in a directory.

    Returns:
        Tuple of (successful_count, failed_count)
    """
    try:
        validate_directory(input_dir, must_exist=True)
        validate_directory(output_dir, must_exist=False)
        validate_language_pair(source_lang, target_lang)

        # Ensure output directory exists
        output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Translating PDFs from: {input_dir}")
        logger.info(f"Output directory: {output_dir}")
        logger.info(f"Languages: {source_lang} -> {target_lang}")

        successful, failed = translator.translate_batch(
            input_dir, output_dir, source_lang, target_lang
        )

        # Print summary
        print()
        print("=" * 60)
        print("Translation Summary")
        print("=" * 60)
        print(f"Total files:      {len(successful) + len(failed)}")
        print(f"✓ Successful:     {len(successful)}")
        print(f"✗ Failed:         {len(failed)}")
        print("=" * 60)

        if failed:
            print()
            print("Failed files:")
            for file_path, error in failed:
                print(f"  - {file_path.name}: {error}")

        return len(successful), len(failed)

    except ValidationError as e:
        logger.error(f"✗ Validation error: {e}")
        return 0, 0

    except Exception as e:
        logger.exception(f"✗ Unexpected error: {e}")
        return 0, 0


def main() -> int:
    """
    Main entry point for the CLI application.

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    args = parse_arguments()

    # Handle --list-languages
    if args.list_languages:
        list_languages()
        return 0

    # Setup logging
    log_level = "DEBUG" if args.verbose else "INFO"
    setup_logging(level=log_level)

    # Load configuration
    config = AppConfig.from_env()

    # Get language configuration
    source_lang = args.source_lang or config.translation.source_lang
    target_lang = args.target_lang or config.translation.target_lang

    # Initialize translator
    translator = PDFTranslator(config.ollama)

    # Log configuration
    logger.info("PDF Translator CLI")
    logger.info(f"Ollama: {config.ollama.host}")
    logger.info(f"Model: {config.ollama.model}")

    # Parse input and output paths
    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve()

    # Determine if single file or directory mode
    if input_path.is_file():
        # Single file mode
        success = translate_single_file(
            translator, input_path, output_path, source_lang, target_lang
        )
        return 0 if success else 1

    elif input_path.is_dir():
        # Directory mode
        if not output_path.is_dir() and output_path.exists():
            logger.error("Output must be a directory when input is a directory")
            return 1

        successful_count, failed_count = translate_directory(
            translator, input_path, output_path, source_lang, target_lang
        )

        return 0 if failed_count == 0 else 1

    else:
        logger.error(f"Input path not found: {input_path}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
