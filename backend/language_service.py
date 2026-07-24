"""
language_service.py

Language detection service for the Voice application.
Supports English, Hindi, and Tamil.
"""

from langdetect import detect, DetectorFactory, LangDetectException

from logger import get_logger

# Make language detection deterministic
DetectorFactory.seed = 0

logger = get_logger(__name__)

# ---------------------------------------------------------
# Language Mapping
# ---------------------------------------------------------

LANGUAGE_MAP = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
}

# ---------------------------------------------------------
# Detect Language
# ---------------------------------------------------------

def detect_language(text: str) -> str:
    """
    Detects the language of the input text.

    Parameters
    ----------
    text : str
        User input text.

    Returns
    -------
    str
        English | Hindi | Tamil
    """

    if not text or not text.strip():
        logger.warning("Empty text received for language detection.")
        return "English"

    try:

        lang = detect(text)

        language = LANGUAGE_MAP.get(lang, "English")

        logger.info(f"Detected language: {language}")

        return language

    except LangDetectException:

        logger.warning("Language detection failed. Defaulting to English.")

        return "English"

    except Exception as e:

        logger.exception(f"Language detection error: {e}")

        return "English"


# ---------------------------------------------------------
# Supported Languages
# ---------------------------------------------------------

def get_supported_languages() -> list:
    """
    Returns all supported languages.
    """

    return list(LANGUAGE_MAP.values())


# ---------------------------------------------------------
# Check Supported Language
# ---------------------------------------------------------

def is_supported(language: str) -> bool:
    """
    Checks whether the language is supported.
    """

    return language in LANGUAGE_MAP.values()


# ---------------------------------------------------------
# Convert Display Name -> Language Code
# ---------------------------------------------------------

def get_language_code(language: str) -> str:
    """
    Converts language name to language code.

    Example:
        English -> en
        Tamil -> ta
        Hindi -> hi
    """

    reverse = {
        "English": "en",
        "Tamil": "ta",
        "Hindi": "hi",
    }

    return reverse.get(language, "en")


# ---------------------------------------------------------
# Convert Code -> Display Name
# ---------------------------------------------------------

def get_language_name(code: str) -> str:
    """
    Converts language code to language name.
    """

    return LANGUAGE_MAP.get(code, "English")