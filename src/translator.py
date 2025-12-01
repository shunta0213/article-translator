"""
PDF translation service using Ollama backend.
"""

import logging
import os
import subprocess
from pathlib import Path
from typing import Optional

from .config import OllamaConfig


logger = logging.getLogger(__name__)


class TranslationError(Exception):
    """Custom exception for translation errors."""

    pass


class OllamaConnectionError(TranslationError):
    """Exception raised when Ollama connection fails."""

    pass


class PDFTranslator:
    """PDF translation service using Ollama."""

    def __init__(self, config: OllamaConfig):
        """
        Initialize the PDF translator.

        Args:
            config: Ollama configuration
        """
        self.config = config
        self._setup_environment()

    def _setup_environment(self) -> None:
        """Set up environment variables for pdf2zh."""
        os.environ["OLLAMA_HOST"] = self.config.host
        logger.info(f"Ollama host configured: {self.config.host}")
        logger.info(f"Using model: {self.config.model}")

    def translate(
        self,
        input_path: Path,
        output_path: Path,
        source_lang: str,
        target_lang: str,
    ) -> None:
        """
        Translate a PDF file from source language to target language.

        Args:
            input_path: Path to input PDF file
            output_path: Path to output PDF file
            source_lang: Source language code (e.g., 'en')
            target_lang: Target language code (e.g., 'ja')

        Raises:
            TranslationError: If translation fails
            OllamaConnectionError: If cannot connect to Ollama
        """
        if not input_path.exists():
            raise TranslationError(f"Input file not found: {input_path}")

        if not input_path.suffix.lower() == ".pdf":
            raise TranslationError(f"Input file must be a PDF: {input_path}")

        logger.info(
            f"Starting translation: {input_path.name} ({source_lang} -> {target_lang})"
        )

        try:
            # Get the working directory where pdf2zh will output files
            work_dir = input_path.parent
            input_stem = input_path.stem

            # pdf2zh outputs files with -mono.pdf and -dual.pdf suffixes
            # Example: input.pdf -> input-mono.pdf, input-dual.pdf
            expected_mono = work_dir / f"{input_stem}-mono.pdf"
            expected_dual = work_dir / f"{input_stem}-dual.pdf"

            # Build pdf2zh command (without -o flag)
            cmd = [
                "pdf2zh",
                str(input_path),
                "-li",
                source_lang,
                "-lo",
                target_lang,
                "-s",
                f"ollama:{self.config.model}",
            ]

            logger.debug(f"Executing command: {' '.join(cmd)}")
            logger.debug(f"Working directory: {work_dir}")
            logger.debug(f"Expected output: {expected_mono}")

            # Execute pdf2zh CLI in the input file's directory
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False,
                cwd=str(work_dir),
                env={**os.environ, "OLLAMA_HOST": self.config.host},
            )

            # Check for errors
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout

                # Check for Ollama connection errors
                if "connection" in error_msg.lower() or "refused" in error_msg.lower():
                    raise OllamaConnectionError(
                        f"Cannot connect to Ollama at {self.config.host}. "
                        f"Please ensure Ollama is running. Error: {error_msg}"
                    )

                raise TranslationError(f"pdf2zh failed: {error_msg}")

            # Check which output file was created based on preference
            source_file = None

            # Prefer the configured output mode, but fallback to any available
            if self.config.output_mode == "dual":
                # Prefer dual, fallback to mono
                if expected_dual.exists():
                    source_file = expected_dual
                    logger.debug("Using bilingual output (-dual.pdf)")
                elif expected_mono.exists():
                    source_file = expected_mono
                    logger.debug("Using monolingual output (-mono.pdf) as fallback")
            else:
                # Prefer mono, fallback to dual
                if expected_mono.exists():
                    source_file = expected_mono
                    logger.debug("Using monolingual output (-mono.pdf)")
                elif expected_dual.exists():
                    source_file = expected_dual
                    logger.debug("Using bilingual output (-dual.pdf) as fallback")

            if not source_file:
                # List files in directory to help debug
                available_files = list(work_dir.glob(f"{input_stem}*.pdf"))
                raise TranslationError(
                    f"Translation completed but output file not found. "
                    f"Expected: {expected_mono} or {expected_dual}. "
                    f"Available files: {available_files}"
                )

            # Move the generated file to the desired output path
            import shutil

            shutil.move(str(source_file), str(output_path))

            # Clean up the other output file if it exists
            for cleanup_file in [expected_mono, expected_dual]:
                if cleanup_file.exists() and cleanup_file != source_file:
                    try:
                        cleanup_file.unlink()
                        logger.debug(f"Cleaned up: {cleanup_file}")
                    except Exception as e:
                        logger.warning(f"Failed to cleanup {cleanup_file}: {e}")

            logger.info(f"Translation successful: {output_path}")

            # Log pdf2zh output if available
            if result.stdout:
                logger.debug(f"pdf2zh output: {result.stdout}")

        except FileNotFoundError as e:
            logger.error("pdf2zh command not found")
            raise TranslationError(
                "pdf2zh command not found. Please ensure pdf2zh is installed."
            ) from e

        except subprocess.SubprocessError as e:
            logger.error(f"Subprocess error: {e}")
            raise TranslationError(f"Failed to execute pdf2zh: {e}") from e

        except Exception as e:
            if isinstance(e, (TranslationError, OllamaConnectionError)):
                raise
            logger.error(f"Unexpected error during translation: {e}")
            raise TranslationError(f"Translation failed: {e}") from e

    def translate_batch(
        self,
        input_dir: Path,
        output_dir: Path,
        source_lang: str,
        target_lang: str,
    ) -> tuple[list[Path], list[tuple[Path, Exception]]]:
        """
        Translate all PDF files in a directory.

        Args:
            input_dir: Directory containing input PDF files
            output_dir: Directory for output PDF files
            source_lang: Source language code
            target_lang: Target language code

        Returns:
            Tuple of (successful_files, failed_files_with_errors)
        """
        pdf_files = list(input_dir.glob("*.pdf"))

        if not pdf_files:
            logger.warning(f"No PDF files found in {input_dir}")
            return [], []

        logger.info(f"Found {len(pdf_files)} PDF file(s) to translate")

        successful = []
        failed = []

        for pdf_file in pdf_files:
            output_file = output_dir / f"{pdf_file.stem}_{target_lang}.pdf"

            try:
                self.translate(pdf_file, output_file, source_lang, target_lang)
                successful.append(output_file)
            except Exception as e:
                logger.error(f"Failed to translate {pdf_file.name}: {e}")
                failed.append((pdf_file, e))

        logger.info(
            f"Batch translation complete: {len(successful)} succeeded, {len(failed)} failed"
        )

        return successful, failed
