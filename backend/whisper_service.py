"""
whisper_service.py

Speech-to-Text Service using Faster-Whisper.
"""

import tempfile

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

from config import WHISPER_MODEL, VAD_SAMPLE_RATE
from logger import get_logger

logger = get_logger()


class WhisperService:
    """
    Faster Whisper Speech-to-Text Service.
    """

    def __init__(self):

        logger.info("Loading Faster Whisper model...")

        self.model = WhisperModel(
            WHISPER_MODEL,
            device="cpu",      # Change to "cuda" if GPU is available
            compute_type="int8"
        )

        self.sample_rate = VAD_SAMPLE_RATE

        logger.info(
            f"Faster Whisper ({WHISPER_MODEL}) loaded successfully."
        )

    # ======================================================
    # Save Audio Temporarily
    # ======================================================

    def _save_temp_audio(self, audio):
        """
        Save numpy audio to a temporary WAV file.
        """

        temp_file = tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        )

        sf.write(
            temp_file.name,
            audio,
            self.sample_rate
        )

        return temp_file.name

    # ======================================================
    # Speech to Text
    # ======================================================

    def transcribe(self, audio):
        """
        Convert speech to text.

        Parameters
        ----------
        audio : numpy.ndarray

        Returns
        -------
        dict
        """

        try:

            if len(audio) == 0:

                return {
                    "success": False,
                    "text": "",
                    "language": None,
                    "confidence": 0.0,
                    "message": "No speech detected."
                }

            audio_path = self._save_temp_audio(audio)

            segments, info = self.model.transcribe(
                audio_path,
                beam_size=5
            )

            text = " ".join(
                segment.text.strip()
                for segment in segments
            )

            logger.info(
                f"Detected language: {info.language}"
            )

            logger.info(
                f"Transcription: {text}"
            )

            return {

                "success": True,

                "text": text,

                "language": info.language,

                "confidence": round(
                    info.language_probability,
                    3
                )

            }

        except Exception as e:

            logger.exception("Speech recognition failed.")

            return {

                "success": False,

                "text": "",

                "language": None,

                "confidence": 0.0,

                "message": str(e)

            }

    # ======================================================
    # Speech Only
    # ======================================================

    def speech_to_text(self, audio):
        """
        Returns only the transcription.
        """

        result = self.transcribe(audio)

        return result["text"]

    # ======================================================
    # Language Only
    # ======================================================

    def detect_language(self, audio):
        """
        Returns detected language.
        """

        result = self.transcribe(audio)

        return result["language"]