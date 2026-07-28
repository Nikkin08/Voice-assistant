"""
history_service.py

Conversation History Service.
"""

import json
import os
from datetime import datetime

from config import HISTORY_DIR, MAX_HISTORY
from logger import get_logger

logger = get_logger()


class HistoryService:
    """
    Handles conversation history.
    """

    def __init__(self):

        self.history_file = os.path.join(
            HISTORY_DIR,
            "history.json"
        )

        if not os.path.exists(self.history_file):

            with open(self.history_file, "w", encoding="utf-8") as file:
                json.dump([], file, indent=4)

        logger.info("History Service initialized.")

    # ======================================================
    # Load History
    # ======================================================

    def load_history(self):

        try:

            with open(
                self.history_file,
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

        except Exception as e:

            logger.exception(e)

            return []

    # ======================================================
    # Save History
    # ======================================================

    def save_history(self, history):

        try:

            with open(
                self.history_file,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    history,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

        except Exception as e:

            logger.exception(e)

    # ======================================================
    # Add Conversation
    # ======================================================

    def add_conversation(
        self,
        user_message,
        assistant_message,
        language,
        voice
    ):

        history = self.load_history()

        history.append({

            "timestamp": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "user": user_message,

            "assistant": assistant_message,

            "language": language,

            "voice": voice

        })

        # Keep only latest conversations

        history = history[-MAX_HISTORY:]

        self.save_history(history)

        logger.info("Conversation saved.")

    # ======================================================
    # Get History
    # ======================================================

    def get_history(self):

        return self.load_history()

    # ======================================================
    # Clear History
    # ======================================================

    def clear_history(self):

        self.save_history([])

        logger.info("Conversation history cleared.")

        return True

    # ======================================================
    # Delete One Conversation
    # ======================================================

    def delete_conversation(self, index):

        history = self.load_history()

        if 0 <= index < len(history):

            history.pop(index)

            self.save_history(history)

            logger.info(
                f"Deleted conversation #{index}"
            )

            return True

        return False