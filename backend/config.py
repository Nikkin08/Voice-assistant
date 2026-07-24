"""
config.py

Central configuration for the Voice application.
"""

from pathlib import Path
import os

# ==========================================================
# Project Directories
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

GENERATED_AUDIO_DIR = BASE_DIR / "generated_audio"
HISTORY_DIR = BASE_DIR / "history"
LOG_DIR = BASE_DIR / "logs"

HISTORY_FILE = HISTORY_DIR / "history.json"

# ==========================================================
# Create folders automatically
# ==========================================================

GENERATED_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
HISTORY_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

if not HISTORY_FILE.exists():
    HISTORY_FILE.write_text("[]", encoding="utf-8")

# ==========================================================
# Flask Configuration
# ==========================================================

HOST = "0.0.0.0"
PORT = 5000
DEBUG = True

# ==========================================================
# Edge TTS Configuration
# ==========================================================

DEFAULT_SPEED = 1.0

SUPPORTED_LANGUAGES = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi"
}

VOICE_MAP = {
    "English": [
        "en-US-JennyNeural",
        "en-US-GuyNeural"
    ],

    "Tamil": [
        "ta-IN-PallaviNeural",
        "ta-IN-ValluvarNeural"
    ],

    "Hindi": [
        "hi-IN-SwaraNeural",
        "hi-IN-MadhurNeural"
    ]
}

DEFAULT_VOICE = {
    "English": "en-US-JennyNeural",
    "Tamil": "ta-IN-PallaviNeural",
    "Hindi": "hi-IN-SwaraNeural"
}

# ==========================================================
# Audio Configuration
# ==========================================================

AUDIO_EXTENSION = ".mp3"

MAX_TEXT_LENGTH = 5000

# ==========================================================
# Translation
# ==========================================================

ENABLE_TRANSLATION = True

# ==========================================================
# Logging
# ==========================================================

LOG_FILE = LOG_DIR / "voice.log"

LOG_LEVEL = "INFO"

# ==========================================================
# API
# ==========================================================

API_PREFIX = "/api"

# ==========================================================
# Allowed Origins
# ==========================================================

CORS_ORIGINS = [
    "http://localhost:8501",
    "http://127.0.0.1:8501",
    "http://localhost:5000",
    "http://127.0.0.1:5000"
]

# ==========================================================
# Helper
# ==========================================================

def get_default_voice(language: str) -> str:
    """
    Returns the default Edge TTS voice for a language.
    """
    return DEFAULT_VOICE.get(language, "en-US-JennyNeural")