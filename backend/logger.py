"""
logger.py

Central logging configuration for the Voice application.
"""

from pathlib import Path
import logging
from logging.handlers import RotatingFileHandler

from config import LOG_DIR, LOG_FILE, LOG_LEVEL

# ==========================================================
# Ensure log directory exists
# ==========================================================

LOG_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================================
# Logger
# ==========================================================

LOGGER_NAME = "voice"

logger = logging.getLogger(LOGGER_NAME)

if not logger.handlers:

    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # ---------------- Console ---------------- #

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # ---------------- File ---------------- #

    file_handler = RotatingFileHandler(
        filename=LOG_FILE,
        maxBytes=5 * 1024 * 1024,   # 5 MB
        backupCount=5,
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    logger.propagate = False

logger.info("Voice Logger initialized.")


# ==========================================================
# Helper Functions
# ==========================================================

def get_logger(name: str = LOGGER_NAME):
    """
    Returns a child logger.

    Example:
        logger = get_logger(__name__)
    """
    return logger.getChild(name)