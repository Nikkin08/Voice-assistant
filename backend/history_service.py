"""
history_service.py

Stores and manages Voice generation history.
"""

import json
from datetime import datetime
from pathlib import Path

from config import (
    HISTORY_FILE,
    GENERATED_AUDIO_DIR,
)

from logger import get_logger

logger = get_logger(__name__)


# ==========================================================
# Internal Helpers
# ==========================================================

def _load_history():
    """
    Load history from JSON file.
    """

    try:

        if not HISTORY_FILE.exists():
            return []

        with open(
            HISTORY_FILE,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    except Exception as e:

        logger.exception(e)

        return []


def _save_history(history):
    """
    Save history to JSON file.
    """

    with open(
        HISTORY_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            history,
            file,
            indent=4,
            ensure_ascii=False,
        )


# ==========================================================
# Public APIs
# ==========================================================

def save_history(
    original_text,
    translated_text,
    detected_language,
    output_language,
    voice,
    audio_file,
):
    """
    Save a generated speech entry.
    """

    history = _load_history()

    record = {

        "id": len(history) + 1,

        "timestamp": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        "original_text": original_text,

        "translated_text": translated_text,

        "detected_language": detected_language,

        "output_language": output_language,

        "voice": voice,

        "audio_file": audio_file,
    }

    history.insert(0, record)

    _save_history(history)

    logger.info(
        f"History Saved -> {audio_file}"
    )


def get_history():
    """
    Return complete history.
    """

    return _load_history()


def delete_history(history_id):
    """
    Delete one history record.
    """

    history = _load_history()

    new_history = []

    for item in history:

        if item["id"] == history_id:

            try:

                audio = GENERATED_AUDIO_DIR / item["audio_file"]

                if audio.exists():

                    audio.unlink()

            except Exception as e:

                logger.exception(e)

        else:

            new_history.append(item)

    _save_history(new_history)

    logger.info(
        f"Deleted History {history_id}"
    )


def clear_history():
    """
    Delete all history and audio.
    """

    history = _load_history()

    for item in history:

        try:

            audio = GENERATED_AUDIO_DIR / item["audio_file"]

            if audio.exists():

                audio.unlink()

        except Exception as e:

            logger.exception(e)

    _save_history([])

    logger.info("History Cleared")


def total_generations():
    """
    Returns total generated audios.
    """

    return len(_load_history())