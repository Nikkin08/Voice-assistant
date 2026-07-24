"""
Voice Backend
--------------

Main Flask Application
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from pathlib import Path
import traceback

from config import (
    HOST,
    PORT,
    DEBUG,
    GENERATED_AUDIO_DIR,
    CORS_ORIGINS,
)

from logger import get_logger

from language_service import detect_language
from translation_service import translate_text
from tts_service import generate_speech
from history_service import (
    save_history,
    get_history,
    clear_history,
)
print("app.py started")
logger = get_logger(__name__)

# ==========================================================
# Flask
# ==========================================================

app = Flask(__name__)

CORS(
    app,
    resources={r"/*": {"origins": CORS_ORIGINS}},
)

logger.info("Voice Backend Started")

# ==========================================================
# Home
# ==========================================================


@app.route("/")
def home():
    return jsonify(
        {
            "application": "Voice",
            "status": "Running",
            "version": "1.0.0",
        }
    )


# ==========================================================
# Health Check
# ==========================================================


@app.route("/health")
def health():

    return jsonify(
        {
            "status": "healthy"
        }
    )


# ==========================================================
# Text To Speech
# ==========================================================


@app.route("/api/tts", methods=["POST"])
def tts():

    try:

        data = request.get_json()

        if not data:
            return jsonify(
                {
                    "success": False,
                    "message": "No JSON received."
                }
            ), 400

        text = data.get("text", "").strip()

        target_language = data.get(
            "language",
            "English"
        )

        voice = data.get("voice")

        speed = float(
            data.get("speed", 1.0)
        )

        if not text:

            return jsonify(
                {
                    "success": False,
                    "message": "Text cannot be empty."
                }
            ), 400

        # -------------------------------------

        detected_language = detect_language(text)

        logger.info(
            f"Detected Language : {detected_language}"
        )

        translated_text = translate_text(
            text=text,
            source_language=detected_language,
            target_language=target_language,
        )

        audio_filename = generate_speech(
            text=translated_text,
            language=target_language,
            voice=voice,
            speed=speed,
        )

        save_history(
            original_text=text,
            translated_text=translated_text,
            detected_language=detected_language,
            output_language=target_language,
            voice=voice,
            audio_file=audio_filename,
        )

        return jsonify(
            {
                "success": True,
                "audio": f"/audio/{audio_filename}",
                "original_text": text,
                "translated_text": translated_text,
                "detected_language": detected_language,
                "output_language": target_language,
            }
        )

    except Exception as e:

        logger.exception(e)

        return jsonify(
            {
                "success": False,
                "message": str(e),
            }
        ), 500


# ==========================================================
# History
# ==========================================================


@app.route("/api/history", methods=["GET"])
def history():

    return jsonify(
        get_history()
    )


# ==========================================================
# Clear History
# ==========================================================


@app.route("/api/history/clear", methods=["DELETE"])
def delete_history():

    clear_history()

    return jsonify(
        {
            "success": True,
            "message": "History cleared."
        }
    )


# ==========================================================
# Audio
# ==========================================================


@app.route("/audio/<filename>")
def audio(filename):

    return send_from_directory(
        GENERATED_AUDIO_DIR,
        filename,
        as_attachment=False,
    )


# ==========================================================
# Global Error
# ==========================================================


@app.errorhandler(Exception)
def handle_exception(error):

    logger.error(traceback.format_exc())

    return jsonify(
        {
            "success": False,
            "message": str(error),
        }
    ), 500


# ==========================================================
# Main
# ==========================================================


if __name__ == "__main__":

    logger.info(
        f"Starting Flask Server : http://{HOST}:{PORT}"
    )

    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG,
    )