"""
config.py

Central configuration for the Voice Assistant.
"""

import os
from dotenv import load_dotenv

# ==========================================================
# Load Environment Variables
# ==========================================================

load_dotenv()

# ==========================================================
# Application
# ==========================================================

APP_NAME = "Voice Assistant"

VERSION = "1.0.0"

DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# ==========================================================
# Flask
# ==========================================================

HOST = os.getenv("FLASK_HOST", "0.0.0.0")

PORT = int(os.getenv("FLASK_PORT", 5000))

# ==========================================================
# Google Gemini
# ==========================================================

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# ==========================================================
# Directories
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GENERATED_AUDIO_DIR = os.path.join(BASE_DIR, "generated_audio")

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

HISTORY_DIR = os.path.join(BASE_DIR, "history")

LOG_DIR = os.path.join(BASE_DIR, "logs")

# Create folders automatically

for directory in (
    GENERATED_AUDIO_DIR,
    UPLOAD_DIR,
    HISTORY_DIR,
    LOG_DIR,
):
    os.makedirs(directory, exist_ok=True)

# ==========================================================
# Whisper
# ==========================================================

# Model settings (These will be automatically tuned by the service if not explicitly set)
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "auto")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "auto")

# Tuning parameters for maximum accuracy
WHISPER_BEAM_SIZE = int(os.getenv("WHISPER_BEAM_SIZE", 5))
WHISPER_BEST_OF = int(os.getenv("WHISPER_BEST_OF", 5))
WHISPER_TEMPERATURES = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
WHISPER_CONDITION_ON_PREV = os.getenv("WHISPER_CONDITION_ON_PREV", "False").lower() == "true"
WHISPER_VAD_FILTER = os.getenv("WHISPER_VAD_FILTER", "True").lower() == "true"

WHISPER_COMPRESSION_RATIO_THRESHOLD = float(os.getenv("WHISPER_COMPRESSION_RATIO_THRESHOLD", 2.4))
WHISPER_NO_SPEECH_THRESHOLD = float(os.getenv("WHISPER_NO_SPEECH_THRESHOLD", 0.6))
WHISPER_LOG_PROB_THRESHOLD = float(os.getenv("WHISPER_LOG_PROB_THRESHOLD", -1.0))

# Prompt to bias towards proper nouns, technical terms, and Indian accents
WHISPER_INITIAL_PROMPT = os.getenv(
    "WHISPER_INITIAL_PROMPT",
    "Hello! Please transcribe this in English, Tamil, Hindi, Tanglish or Hinglish accurately. Include proper nouns, movie titles, technical terms."
)

# ==========================================================
# Voice Activity Detection
# ==========================================================

VAD_SAMPLE_RATE = 16000

# ==========================================================
# Supported Languages
# ==========================================================

SUPPORTED_LANGUAGES = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi"
}

# ==========================================================
# Voice Options (Shown in UI)
# ==========================================================

VOICE_OPTIONS = [
    "Female",
    "Male"
]

# ==========================================================
# Edge TTS Voice Mapping
# Voice -> Language -> Edge TTS Voice
# ==========================================================

VOICE_MAP = {

    "Female": {

        "English": "en-US-JennyNeural",
        "Tamil": "ta-IN-PallaviNeural",
        "Hindi": "hi-IN-SwaraNeural",

    },

    "Male": {

        "English": "en-US-GuyNeural",
        "Tamil": "ta-IN-ValluvarNeural",
        "Hindi": "hi-IN-MadhurNeural",

    }

}

# ==========================================================
# Audio Settings
# ==========================================================

AUDIO_FORMAT = "mp3"

DEFAULT_SPEED = "+0%"

DEFAULT_VOLUME = "+0%"

DEFAULT_PITCH = "+0Hz"

# ==========================================================
# CORS
# ==========================================================

CORS_ORIGINS = [
    "*"
]

# ==========================================================
# History
# ==========================================================

MAX_HISTORY = 100

# ==========================================================
# Logging
# ==========================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

LOG_FILE = os.path.join(
    LOG_DIR,
    "voice.log"
)