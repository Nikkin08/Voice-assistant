"""
tts_service.py

Text-to-Speech Service using Microsoft Edge TTS.
"""

import asyncio
import os
import uuid

import edge_tts

from config import (
    GENERATED_AUDIO_DIR,
    AUDIO_FORMAT,
    DEFAULT_SPEED,
    DEFAULT_VOLUME,
    DEFAULT_PITCH,
    VOICE_MAP,
)

from logger import get_logger

logger = get_logger()


class TTSService:
    """
    Edge TTS Service.
    """

    def __init__(self):

        logger.info("Edge TTS Service initialized.")

    # ======================================================
    # Get Edge Voice
    # ======================================================

    def get_voice(self, language, voice):
        
        # We now rely heavily on `language` which is detected from Whisper
        if not language or language == "string" or language == "Auto":
            language = "English"
        if not voice or voice == "string":
            voice = "Female"

        try:
            # Check the predefined VOICE_MAP
            return VOICE_MAP[voice][language]
        except KeyError:
            logger.warning(f"Unsupported language ({language}) or voice ({voice}). Using fallback.")
            
            # Map detected languages to appropriate edge-tts voices
            language_lower = language.lower()
            if "tamil" in language_lower:
                return "ta-IN-PallaviNeural" if voice == "Female" else "ta-IN-ValluvarNeural"
            elif "hindi" in language_lower:
                return "hi-IN-SwaraNeural" if voice == "Female" else "hi-IN-MadhurNeural"
            elif "arabic" in language_lower:
                return "ar-SA-ZariyahNeural" if voice == "Female" else "ar-SA-HamedNeural"
            else:
                return "en-US-JennyNeural" if voice == "Female" else "en-US-GuyNeural"

    # ======================================================
    # Generate Speech
    # ======================================================

    async def _generate_audio(
        self,
        text,
        voice,
        output_file,
        rate=DEFAULT_SPEED,
        volume=DEFAULT_VOLUME,
        pitch=DEFAULT_PITCH
    ):

        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate=rate,
            volume=volume,
            pitch=pitch
        )

        await communicate.save(output_file)

    # ======================================================
    # Text To Speech
    # ======================================================

    def text_to_speech(
        self,
        text,
        language,
        voice
    ):
        """
        Generate speech from text.

        Parameters
        ----------
        text : str
        language : English/Tamil/Hindi
        voice : Female/Male

        Returns
        -------
        dict
        """

        try:

            if not text.strip():

                return {

                    "success": False,

                    "audio_path": None,

                    "message": "Text is empty."

                }

            edge_voice = self.get_voice(
                language,
                voice
            )

            filename = f"{uuid.uuid4()}.{AUDIO_FORMAT}"

            output_path = os.path.join(
                GENERATED_AUDIO_DIR,
                filename
            )

            logger.info("Generating speech...")

            asyncio.run(
                self._generate_audio(
                    text=text,
                    voice=edge_voice,
                    output_file=output_path
                )
            )

            logger.info(
                f"Speech generated successfully: {filename}"
            )

            return {

                "success": True,

                "audio_path": output_path,

                "file_name": filename,

                "voice": edge_voice,

                "message": "Speech generated successfully."

            }

        except Exception as e:

            logger.exception("TTS generation failed.")

            return {

                "success": False,

                "audio_path": None,

                "message": str(e)

            }

    # ======================================================
    # Delete Audio
    # ======================================================

    def delete_audio(self, audio_path):

        try:

            if os.path.exists(audio_path):

                os.remove(audio_path)

                logger.info(
                    f"Deleted audio: {audio_path}"
                )

        except Exception as e:

            logger.exception(e)