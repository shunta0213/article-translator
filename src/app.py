#!/usr/bin/env python3
"""
Web interface for PDF translation service.
"""

import logging
from pathlib import Path
from typing import Optional

from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage

from .config import AppConfig, SUPPORTED_LANGUAGES
from .logging_config import setup_logging
from .translator import PDFTranslator, TranslationError, OllamaConnectionError
from .validators import (
    validate_file_extension,
    validate_language_pair,
    ValidationError,
)


# Initialize configuration
config = AppConfig.from_env()

# Setup logging
setup_logging(level="DEBUG" if config.flask.debug else "INFO")
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = config.flask.secret_key
app.config["MAX_CONTENT_LENGTH"] = config.flask.max_content_length

# Initialize translator
translator = PDFTranslator(config.ollama)


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error."""
    max_size_mb = config.flask.max_content_length / (1024 * 1024)
    flash(f"File too large. Maximum size is {max_size_mb:.0f}MB", "error")
    return redirect(url_for("index")), 413


@app.errorhandler(500)
def internal_error(error):
    """Handle internal server error."""
    logger.error(f"Internal server error: {error}")
    flash("An internal error occurred. Please try again.", "error")
    return redirect(url_for("index")), 500


@app.route("/")
def index():
    """Render the main page."""
    return render_template(
        "index.html",
        languages=SUPPORTED_LANGUAGES,
        default_source=config.translation.source_lang,
        default_target=config.translation.target_lang,
    )


@app.route("/translate", methods=["POST"])
def translate():
    """Handle PDF translation request."""
    input_path: Optional[Path] = None

    try:
        # Validate file upload
        if "file" not in request.files:
            flash("No file uploaded", "error")
            return redirect(url_for("index"))

        file: FileStorage = request.files["file"]

        if not file or file.filename == "":
            flash("No file selected", "error")
            return redirect(url_for("index"))

        if not validate_file_extension(file.filename):
            flash("Invalid file type. Please upload a PDF file.", "error")
            return redirect(url_for("index"))

        # Get and validate language selection
        source_lang = request.form.get("source_lang", config.translation.source_lang)
        target_lang = request.form.get("target_lang", config.translation.target_lang)

        try:
            validate_language_pair(source_lang, target_lang)
        except ValidationError as e:
            flash(str(e), "error")
            return redirect(url_for("index"))

        # Save uploaded file
        filename = secure_filename(file.filename)
        input_path = config.paths.input_dir / filename
        file.save(str(input_path))

        logger.info(f"File uploaded: {filename}")

        # Generate output filename
        output_filename = f"{Path(filename).stem}_{target_lang}.pdf"
        output_path = config.paths.output_dir / output_filename

        # Translate the PDF
        translator.translate(input_path, output_path, source_lang, target_lang)

        logger.info(f"Translation successful: {output_filename}")

        # Send translated file to user
        return send_file(
            str(output_path),
            as_attachment=True,
            download_name=output_filename,
            mimetype="application/pdf",
        )

    except OllamaConnectionError as e:
        logger.error(f"Ollama connection error: {e}")
        flash(
            f"Cannot connect to Ollama service. Please ensure Ollama is running at {config.ollama.host}",
            "error",
        )
        return redirect(url_for("index"))

    except TranslationError as e:
        logger.error(f"Translation error: {e}")
        flash(f"Translation failed: {str(e)}", "error")
        return redirect(url_for("index"))

    except Exception as e:
        logger.exception(f"Unexpected error during translation: {e}")
        flash("An unexpected error occurred. Please try again.", "error")
        return redirect(url_for("index"))

    finally:
        # Cleanup input file
        if input_path and input_path.exists():
            try:
                input_path.unlink()
                logger.debug(f"Cleaned up input file: {input_path}")
            except Exception as e:
                logger.warning(f"Failed to cleanup input file {input_path}: {e}")


@app.route("/health")
def health():
    """Health check endpoint."""
    try:
        # TODO: Add Ollama connection check
        return {"status": "ok", "model": config.ollama.model}, 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "error", "message": str(e)}, 503


@app.route("/models")
def models():
    """List available Ollama models."""
    # TODO: Implement Ollama model listing
    return {
        "current_model": config.ollama.model,
        "supported_languages": list(SUPPORTED_LANGUAGES.keys()),
    }


def main() -> None:
    """Main entry point for the Flask application."""
    logger.info(f"Starting PDF Translator Web Service")
    logger.info(f"Ollama: {config.ollama.host} (model: {config.ollama.model})")
    logger.info(f"Listening on {config.flask.host}:{config.flask.port}")

    app.run(
        host=config.flask.host,
        port=config.flask.port,
        debug=config.flask.debug,
    )


if __name__ == "__main__":
    main()
