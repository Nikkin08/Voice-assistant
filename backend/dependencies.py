"""
dependencies.py

Initializes and provides shared service instances
for the FastAPI application.
"""

from logger import get_logger

from audio_service import AudioService
from vad_service import VADService
from noise_reduction import NoiseReductionService
from whisper_service import WhisperService
from language_service import LanguageService
from translation_service import TranslationService
from llm_service import LLMService
from postprocess_service import PostProcessService
from tts_service import TTSService
from history_service import HistoryService
from context_manager import ContextManager

logger = get_logger()

logger.info("Initializing backend services...")

# ==========================================================
# Singleton Services
# ==========================================================

audio_service = AudioService()

vad_service = VADService()

noise_reduction_service = NoiseReductionService()

whisper_service = WhisperService()

language_service = LanguageService()

translation_service = TranslationService()

llm_service = LLMService()

postprocess_service = PostProcessService()

tts_service = TTSService()

history_service = HistoryService()

context_manager = ContextManager(history_service)

logger.info("All backend services initialized successfully.")


# ==========================================================
# Dependency Functions
# ==========================================================

def get_audio_service():
    return audio_service


def get_vad_service():
    return vad_service


def get_noise_reduction_service():
    return noise_reduction_service


def get_whisper_service():
    return whisper_service


def get_language_service():
    return language_service


def get_translation_service():
    return translation_service


def get_llm_service():
    return llm_service


def get_postprocess_service():
    return postprocess_service


def get_tts_service():
    return tts_service


def get_history_service():
    return history_service


def get_context_manager():
    return context_manager