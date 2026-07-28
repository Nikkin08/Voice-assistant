"""
noise_reduction_service.py

Noise Reduction Service
Reduces background noise before speech recognition.
"""

import numpy as np
import noisereduce as nr

from logger import get_logger

logger = get_logger()


class NoiseReductionService:
    """
    Background Noise Reduction Service.
    """

    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate

        logger.info("Noise Reduction Service initialized.")

    # ======================================================
    # Reduce Noise
    # ======================================================

    def reduce_noise(self, audio):
        """
        Remove background noise.

        Parameters
        ----------
        audio : numpy.ndarray

        Returns
        -------
        numpy.ndarray
            Noise reduced audio.
        """

        try:

            if len(audio) == 0:
                logger.warning("Empty audio received.")
                return audio

            cleaned_audio = nr.reduce_noise(
                y=audio,
                sr=self.sample_rate,
                stationary=False,
                prop_decrease=1.0,
            )

            logger.info("Noise reduction completed successfully.")

            return cleaned_audio.astype(np.float32)

        except Exception as e:

            logger.exception(f"Noise reduction failed: {e}")

            return audio

    # ======================================================
    # Normalize
    # ======================================================

    def normalize(self, audio):
        """
        Normalize audio amplitude.
        """

        peak = np.max(np.abs(audio))

        if peak > 0:
            audio = audio / peak

        return audio.astype(np.float32)

    # ======================================================
    # Complete Pipeline
    # ======================================================

    def process(self, audio):
        """
        Complete noise reduction pipeline.
        """

        logger.info("Starting noise reduction...")

        audio = self.reduce_noise(audio)

        audio = self.normalize(audio)

        logger.info("Noise reduction finished.")

        return audio