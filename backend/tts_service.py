"""
tts_service.py

Edge TTS Service
Generates speech from text.
"""

import asyncio
import uuid
from pathlib import Path

import edge_tts

from config import (
    GENERATED_AUDIO_DIR,
    DEFAULT_SPEED,
    DEFAULT_VOICE,
    VOICE_MAP,
)

from logger import get_logger

logger = get_logger(__name__)


# ==========================================================
# Helpers
# ==========================================================

def _validate_voice(language: str, voice: str | None) -> str:
    """
    Returns a valid voice for the selected language.
    """

    available = VOICE_MAP.get(language, [])

    if voice in available:
        return voice

    return DEFAULT_VOICE.get(language, "en-US-JennyNeural")


def _speed_to_rate(speed: float) -> str:
    """
    Convert speed multiplier into Edge-TTS rate.

    1.0 -> +0%
    1.2 -> +20%
    0.8 -> -20%
    """

    speed = max(0.5, min(speed, 2.0))

    percent = int((speed - 1.0) * 100)

    if percent >= 0:
        return f"+{percent}%"

    return f"{percent}%"


# ==========================================================
# Generate Speech
# ==========================================================

async def _generate_async(
    text: str,
    voice: str,
    rate: str,
    output_path: Path,
):

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
    )

    await communicate.save(str(output_path))


def generate_speech(
    text: str,
    language: str,
    voice: str | None = None,
    speed: float = DEFAULT_SPEED,
) -> str:
    """
    Generate speech and return filename.
    """

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    selected_voice = _validate_voice(
        language,
        voice,
    )

    rate = _speed_to_rate(speed)

    filename = f"{uuid.uuid4().hex}.mp3"

    output_path = GENERATED_AUDIO_DIR / filename

    logger.info(
        f"Generating speech | "
        f"Language={language} | "
        f"Voice={selected_voice}"
    )

    asyncio.run(
        _generate_async(
            text=text,
            voice=selected_voice,
            rate=rate,
            output_path=output_path,
        )
    )

    logger.info(
        f"Audio saved -> {output_path}"
    )

    return filename


# ==========================================================
# Voices
# ==========================================================

def get_available_voices(language: str):
    """
    Returns available voices.
    """

    return VOICE_MAP.get(language, [])


# ==========================================================
# Default Voice
# ==========================================================

def get_default_voice(language: str):
    """
    Returns default voice.
    """

    return DEFAULT_VOICE.get(
        language,
        "en-US-JennyNeural",
    )