"""
translation_service.py

Translation Service
Handles translation between supported languages.
"""

from deep_translator import GoogleTranslator

from config import SUPPORTED_LANGUAGES
from logger import get_logger

logger = get_logger()


class TranslationService:
    """
    Translation Service.
    """

    def __init__(self):
        logger.info("Translation Service initialized.")

    # ======================================================
    # Translate Text
    # ======================================================

    def translate(
        self,
        text,
        source_language,
        target_language
    ):
        """
        Translate text from source language to target language.

        Parameters
        ----------
        text : str
        source_language : str
            Language code (en, ta, hi)
        target_language : str
            Language code (en, ta, hi)

        Returns
        -------
        dict
        """

        try:

            if not text.strip():

                return {
                    "success": False,
                    "translated_text": "",
                    "message": "Empty text."
                }

            if source_language == target_language:

                return {
                    "success": True,
                    "translated_text": text,
                    "message": "Translation not required."
                }

            translated_text = GoogleTranslator(
                source=source_language,
                target=target_language
            ).translate(text)

            logger.info(
                f"Translated {source_language} → {target_language}"
            )

            return {

                "success": True,

                "translated_text": translated_text,

                "message": "Translation successful."

            }

        except Exception as e:

            logger.exception("Translation failed.")

            return {

                "success": False,

                "translated_text": text,

                "message": str(e)

            }

    # ======================================================
    # Language Name → Code
    # ======================================================

    def get_language_code(
        self,
        language_name
    ):
        """
        Convert language name to language code.
        """

        return SUPPORTED_LANGUAGES.get(language_name)

    # ======================================================
    # Translate Using Language Names
    # ======================================================

    def translate_by_name(
        self,
        text,
        source_name,
        target_name
    ):
        """
        Translate using language names.

        Example:
            English -> Tamil
        """

        source = self.get_language_code(source_name)

        target = self.get_language_code(target_name)

        if source is None or target is None:

            return {

                "success": False,

                "translated_text": text,

                "message": "Unsupported language."

            }

        return self.translate(
            text,
            source,
            target
        )