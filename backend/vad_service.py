"""
vad_service.py

Voice Activity Detection using Silero VAD.
Removes silence and returns only speech segments.
"""

import numpy as np
import torch

from silero_vad import (
    load_silero_vad,
    get_speech_timestamps,
)

from logger import get_logger
from config import VAD_SAMPLE_RATE

logger = get_logger()


class VADService:
    """
    Voice Activity Detection Service.
    """

    def __init__(self):

        logger.info("Loading Silero VAD model...")

        self.model = load_silero_vad()

        self.sample_rate = VAD_SAMPLE_RATE

        logger.info("Silero VAD loaded successfully.")

    # ======================================================
    # Detect Speech
    # ======================================================

    def detect_speech(self, audio):
        """
        Detect speech timestamps.

        Parameters
        ----------
        audio : numpy.ndarray

        Returns
        -------
        list
        """

        if not isinstance(audio, np.ndarray):
            audio = np.array(audio)

        audio_tensor = torch.from_numpy(audio).float()

        timestamps = get_speech_timestamps(
            audio_tensor,
            self.model,
            sampling_rate=self.sample_rate,
            min_speech_duration_ms=250,
            min_silence_duration_ms=1000,
            speech_pad_ms=400
        )

        logger.info(f"Detected {len(timestamps)} speech segment(s).")

        return timestamps

    # ======================================================
    # Remove Silence
    # ======================================================

    def remove_silence(self, audio):
        """
        Remove silent regions and keep only speech.

        Parameters
        ----------
        audio : numpy.ndarray

        Returns
        -------
        numpy.ndarray
        """

        timestamps = self.detect_speech(audio)

        if not timestamps:

            logger.warning("No speech detected.")

            return np.array([], dtype=np.float32)

        speech = []

        for segment in timestamps:

            start = segment["start"]
            end = segment["end"]

            speech.append(audio[start:end])

        cleaned_audio = np.concatenate(speech)

        logger.info(
            f"Speech duration after VAD: "
            f"{len(cleaned_audio)/self.sample_rate:.2f} seconds"
        )

        return cleaned_audio.astype(np.float32)

    # ======================================================
    # Complete Pipeline
    # ======================================================

    def process(self, audio):
        """
        Perform Voice Activity Detection.

        Parameters
        ----------
        audio : numpy.ndarray

        Returns
        -------
        numpy.ndarray
        """

        logger.info("Running Voice Activity Detection...")

        cleaned_audio = self.remove_silence(audio)

        logger.info("Voice Activity Detection completed.")

        return cleaned_audio