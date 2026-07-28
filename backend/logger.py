"""
logger.py

Centralized logging configuration for the Voice Assistant.
"""

import logging
import os

from config import LOG_DIR, LOG_FILE, LOG_LEVEL

# ==========================================================
# Create Log Directory
# ==========================================================

os.makedirs(LOG_DIR, exist_ok=True)

# ==========================================================
# Logger
# ==========================================================

logger = logging.getLogger("VoiceAssistant")

# Prevent duplicate handlers
if not logger.handlers:

    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # ------------------------------------------------------
    # Console Logger
    # ------------------------------------------------------

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # ------------------------------------------------------
    # File Logger
    # ------------------------------------------------------

    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

# ==========================================================
# Export Logger
# ==========================================================

def get_logger():
    return logger