"""
audio_service.py

Handles audio loading, saving, conversion,
validation, and preprocessing for FastAPI.
"""

import os
import tempfile
import shutil

import librosa
import numpy as np
import soundfile as sf

from fastapi import UploadFile

from config import VAD_SAMPLE_RATE
from logger import get_logger

logger = get_logger()


class AudioService:
    """
    Audio preprocessing service.
    """

    def __init__(self):
        self.sample_rate = VAD_SAMPLE_RATE

    # ======================================================
    # Save Uploaded Audio
    # ======================================================

    def save_uploaded_audio(self, file: UploadFile) -> str:
        """
        Save uploaded audio to a temporary file.

        Parameters
        ----------
        file : UploadFile
            FastAPI uploaded audio.

        Returns
        -------
        str
            Saved file path.
        """

        suffix = os.path.splitext(file.filename)[1]

        if suffix == "":
            suffix = ".wav"

        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        )

        try:

            with open(temp_file.name, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            size = os.path.getsize(temp_file.name)
            logger.info(
                f"Uploaded audio saved successfully: {temp_file.name} (Size: {size} bytes)"
            )

            return temp_file.name

        except Exception as e:

            logger.exception("Failed to save uploaded audio.")

            raise RuntimeError(str(e))

        finally:

            file.file.close()

    # ======================================================
    # Load Audio
    # ======================================================

    def load_audio(self, audio_path):
        """
        Load audio as mono at 16kHz.

        Returns
        -------
        tuple
            (audio, sample_rate)
        """

        try:

            audio, sr = librosa.load(
                audio_path,
                sr=self.sample_rate,
                mono=True
            )

            duration_s = len(audio) / sr
            logger.info(
                f"Audio loaded successfully: {len(audio)} samples, {duration_s:.2f}s, SR: {sr}Hz (Mono)"
            )

            return audio, sr

        except Exception as e:

            logger.exception("Unable to load audio.")

            raise RuntimeError(str(e))

    # ======================================================
    # Normalize Audio
    # ======================================================

    def normalize_audio(self, audio):
        """
        Normalize audio between -1 and 1.
        """

        peak = np.max(np.abs(audio))

        if peak > 0:
            audio = audio / peak

        return audio.astype(np.float32)

    # ======================================================
    # Save Audio
    # ======================================================

    def save_audio(self, audio, output_path):
        """
        Save processed audio.
        """

        try:

            sf.write(
                output_path,
                audio,
                self.sample_rate
            )

            logger.info(
                f"Processed audio saved: {output_path}"
            )

        except Exception as e:

            logger.exception("Failed to save audio.")

            raise RuntimeError(str(e))

    # ======================================================
    # Audio Duration
    # ======================================================

    def get_duration(self, audio):
        """
        Duration in seconds.
        """

        return len(audio) / self.sample_rate

    # ======================================================
    # Validate Audio
    # ======================================================

    def validate_audio(self, audio):
        """
        Validate uploaded audio.
        """

        if audio is None:

            raise ValueError("Audio is None.")

        if len(audio) == 0:

            raise ValueError("Empty audio received.")

        duration = self.get_duration(audio)

        if duration < 0.3:

            raise ValueError(
                "Audio is too short (minimum 0.3 seconds)."
            )

        return True

    # ======================================================
    # Delete Temporary Audio
    # ======================================================

    def delete_audio(self, audio_path):
        """
        Delete temporary audio file.
        """

        try:

            if os.path.exists(audio_path):

                os.remove(audio_path)

                logger.info(
                    f"Temporary audio deleted: {audio_path}"
                )

        except Exception:

            logger.warning(
                f"Unable to delete temporary file: {audio_path}"
            )

    # ======================================================
    # Complete Preprocessing
    # ======================================================

    def preprocess(self, audio_path):
        """
        Complete preprocessing pipeline.

        Returns
        -------
        numpy.ndarray
            Normalized mono audio.
        """

        audio, _ = self.load_audio(audio_path)

        self.validate_audio(audio)

        audio = self.normalize_audio(audio)

        logger.info("Audio preprocessing completed.")

        return audio