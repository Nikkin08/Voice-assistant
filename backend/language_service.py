"""
language_service.py

Language Detection and Management Service.
"""

from config import SUPPORTED_LANGUAGES
from logger import get_logger

logger = get_logger()


class LanguageService:
    """
    Handles language detection and validation.
    """

    def __init__(self):

        # Reverse mapping:
        # en -> English
        self.code_to_language = {
            code: language
            for language, code in SUPPORTED_LANGUAGES.items()
        }

        logger.info("Language Service initialized.")

    # ======================================================
    # Get Language Name
    # ======================================================

    def get_language_name(self, language_code):
        """
        Convert language code to readable name.
        """

        return self.code_to_language.get(
            language_code,
            "Unknown"
        )

    # ======================================================
    # Get Language Code
    # ======================================================

    def get_language_code(self, language_name):
        """
        Convert language name to language code.
        """

        return SUPPORTED_LANGUAGES.get(
            language_name,
            None
        )

    # ======================================================
    # Supported Language Check
    # ======================================================

    def is_supported(self, language_code):
        """
        Check if Whisper detected a supported language.
        """

        return language_code in self.code_to_language

    # ======================================================
    # Translation Required?
    # ======================================================

    def needs_translation(
        self,
        detected_language,
        target_language
    ):
        """
        Determine whether translation is required.
        """

        target_code = self.get_language_code(
            target_language
        )

        return detected_language != target_code

    # ======================================================
    # Language Information
    # ======================================================

    def get_language_info(self, language_code):
        """
        Return language information.
        """

        return {

            "code": language_code,

            "name": self.get_language_name(
                language_code
            ),

            "supported": self.is_supported(
                language_code
            )

        }