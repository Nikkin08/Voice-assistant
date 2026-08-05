"""
postprocess_service.py

Post Processing Service
Prepares LLM output for Text-to-Speech.
"""

import re

from logger import get_logger

logger = get_logger()


class PostProcessService:
    """
    Cleans LLM responses before Text-to-Speech.
    """

    def __init__(self):
        logger.info("Post Process Service initialized.")

    # ======================================================
    # Remove Markdown
    # ======================================================

    def remove_markdown(self, text):
        """
        Remove Markdown formatting.
        """

        # Code blocks
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)

        # Inline code
        text = re.sub(r"`([^`]*)`", r"\1", text)

        # Bold / Italic
        text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
        text = re.sub(r"\*(.*?)\*", r"\1", text)
        text = re.sub(r"__(.*?)__", r"\1", text)
        text = re.sub(r"_(.*?)_", r"\1", text)

        # Headers
        text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)

        # Links
        text = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", text)

        return text

    # ======================================================
    # Remove Emojis
    # ======================================================

    def remove_emojis(self, text):
        """
        Remove emojis from text.
        """

        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"
            "\U0001F300-\U0001F5FF"
            "\U0001F680-\U0001F6FF"
            "\U0001F700-\U0001F77F"
            "\U0001F780-\U0001F7FF"
            "\U0001F800-\U0001F8FF"
            "\U0001F900-\U0001F9FF"
            "\U0001FA00-\U0001FAFF"
            "]+",
            flags=re.UNICODE,
        )

        return emoji_pattern.sub("", text)

    # ======================================================
    # Clean Whitespace
    # ======================================================

    def clean_whitespace(self, text):
        """
        Remove unnecessary spaces and blank lines.
        """

        text = re.sub(r"\s+", " ", text)

        return text.strip()

    # ======================================================
    # Make TTS Friendly
    # ======================================================

    def make_tts_friendly(self, text):
        """
        Replace symbols with spoken equivalents.
        """

        replacements = {

            "&": " and ",

            "@": " at ",

            "%": " percent ",

            "$": " dollars ",

            "₹": " rupees ",

            "#": " number ",

            "*": "",

        }

        for symbol, word in replacements.items():
            text = text.replace(symbol, word)

        return text

    # ======================================================
    # Remove Hallucinations & Special Tokens
    # ======================================================

    def remove_hallucinations(self, text):
        """
        Remove ChatML tokens and hallucinated prefixes.
        """
        # Remove ChatML or special tokens e.g., <|im_start|>, <|assistant|>, <|endoftext|>
        text = re.sub(r"<\|.*?\|>", "", text)
        
        # Remove hallucinated prefixes like "Assistant:", "User:", "System:"
        text = re.sub(r"^(Assistant|System|User|AI):\s*", "", text, flags=re.IGNORECASE|re.MULTILINE)
        
        return text

    # ======================================================
    # Complete Processing
    # ======================================================

    def process(self, text):
        """
        Complete text cleanup pipeline.
        """

        logger.info("Cleaning LLM response...")

        text = self.remove_hallucinations(text)

        text = self.remove_markdown(text)

        text = self.remove_emojis(text)

        text = self.make_tts_friendly(text)

        text = self.clean_whitespace(text)

        logger.info("Post processing completed.")

        return text