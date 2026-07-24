"""
translation_service.py

Handles multilingual translation using deep-translator.

Supported Languages:
- English
- Tamil
- Hindi
"""

from deep_translator import GoogleTranslator

from logger import get_logger

logger = get_logger(__name__)

# ==========================================================
# Language Mapping
# ==========================================================

LANGUAGE_CODES = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi",
}


# ==========================================================
# Translate Text
# ==========================================================

def translate_text(
    text: str,
    source_language: str,
    target_language: str,
) -> str:
    """
    Translate text from source language to target language.

    Parameters
    ----------
    text : str
    source_language : str
        English / Tamil / Hindi
    target_language : str
        English / Tamil / Hindi

    Returns
    -------
    str
        Translated text
    """

    if not text:
        return ""

    try:

        source_code = LANGUAGE_CODES.get(source_language, "en")
        target_code = LANGUAGE_CODES.get(target_language, "en")

        # No translation required
        if source_code == target_code:
            logger.info(
                "Translation skipped (same language)."
            )
            return text

        translated = GoogleTranslator(
            source=source_code,
            target=target_code,
        ).translate(text)

        logger.info(
            f"Translated {source_language} -> {target_language}"
        )

        return translated

    except Exception as e:

        logger.exception(
            f"Translation failed: {e}"
        )

        # Return original text if translation fails
        return text


# ==========================================================
# Get Supported Languages
# ==========================================================

def get_supported_languages():
    """
    Returns supported language names.
    """

    return list(LANGUAGE_CODES.keys())


# ==========================================================
# Get Language Code
# ==========================================================

def get_language_code(language: str):
    """
    Returns ISO language code.
    """

    return LANGUAGE_CODES.get(language, "en")


# ==========================================================
# Validate Language
# ==========================================================

def is_supported(language: str):
    """
    Check whether a language is supported.
    """

    return language in LANGUAGE_CODES