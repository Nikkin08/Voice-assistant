"""
whisper_service.py

Speech-to-Text Service using Faster-Whisper.
"""

import os
import sys

# ==============================================================================
# Inject CTranslate2 CUDA 12 Runtime Paths
# ==============================================================================
try:
    _cuda_paths = []
    for _site_pkg in sys.path:
        _cublas_bin = os.path.join(_site_pkg, "nvidia", "cublas", "bin")
        _cudnn_bin = os.path.join(_site_pkg, "nvidia", "cudnn", "bin")
        if os.path.exists(_cublas_bin):
            _cuda_paths.append(_cublas_bin)
        if os.path.exists(_cudnn_bin):
            _cuda_paths.append(_cudnn_bin)

    for _path in set(_cuda_paths):
        if _path not in os.environ.get("PATH", ""):
            os.environ["PATH"] = _path + os.pathsep + os.environ["PATH"]
        if hasattr(os, "add_dll_directory"):
            try:
                os.add_dll_directory(_path)
            except Exception:
                pass
except Exception:
    pass
# ==============================================================================

import tempfile
import shutil
from datetime import datetime

import soundfile as sf
from faster_whisper import WhisperModel

from config import (
    WHISPER_MODEL, 
    WHISPER_DEVICE, 
    VAD_SAMPLE_RATE,
    WHISPER_BEAM_SIZE,
    WHISPER_BEST_OF,
    WHISPER_TEMPERATURES,
    WHISPER_CONDITION_ON_PREV,
    WHISPER_VAD_FILTER,
    WHISPER_COMPRESSION_RATIO_THRESHOLD,
    WHISPER_NO_SPEECH_THRESHOLD,
    WHISPER_LOG_PROB_THRESHOLD,
    WHISPER_INITIAL_PROMPT
)
from logger import get_logger

logger = get_logger()


class WhisperService:
    """
    Faster Whisper Speech-to-Text Service.
    """

    def __init__(self):
        import time
        start_time = time.time()
        
        logger.info("Initializing Faster Whisper model...")

        import torch
        import multiprocessing
        
        device = WHISPER_DEVICE
        model_size = WHISPER_MODEL
        compute_type = "float16"
        fallback_reason = None
        cuda_version = None
        gpu_name = None

        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
            if device == "cpu":
                fallback_reason = "CUDA not available (torch.cuda.is_available() is False)"

        if device == "cuda":
            try:
                cuda_version = torch.version.cuda
                gpu_name = torch.cuda.get_device_name(0)
                vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                logger.info(f"Detected CUDA GPU: {gpu_name} with {vram_gb:.2f} GB VRAM. CUDA Version: {cuda_version}")

                if model_size == "auto":
                    if vram_gb >= 7.5:
                        model_size = "large-v3"
                    elif vram_gb >= 4.5:
                        model_size = "medium"
                    elif vram_gb >= 2.5:
                        model_size = "small"
                    else:
                        model_size = "base"
                
                if vram_gb >= 6.0:
                    compute_type = "float16"
                else:
                    compute_type = "int8_float16" # fallback that saves memory
            except Exception as e:
                logger.warning(f"Error detecting GPU properties: {e}")
                if model_size == "auto":
                    model_size = "medium"
                compute_type = "int8"
        else:
            if model_size == "auto":
                model_size = "small"
            compute_type = "int8"
            
        logger.info(f"Attempting to load Whisper model: {model_size}, device: {device}, compute_type: {compute_type}")
        
        num_threads = max(1, multiprocessing.cpu_count() // 2)

        try:
            self.model = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type,
                cpu_threads=num_threads
            )
        except Exception as e:
            if device == "cuda":
                fallback_reason = "CTranslate2 CUDA runtime is missing. GPU inference cannot start. Switching to CPU."
                logger.warning(fallback_reason)
                logger.warning(f"Original CUDA exception: {e}")
                
                device = "cpu"
                compute_type = "int8"
                if model_size in ["large-v3", "large-v2", "large", "medium"] and WHISPER_MODEL == "auto":
                    model_size = "small"
                
                logger.info(f"Falling back to Whisper model: {model_size}, device: {device}, compute_type: {compute_type}")
                
                self.model = WhisperModel(
                    model_size,
                    device=device,
                    compute_type=compute_type,
                    cpu_threads=num_threads
                )
            else:
                logger.error(f"Failed to load model {model_size} on CPU with {compute_type}: {e}")
                raise

        self.sample_rate = VAD_SAMPLE_RATE

        try:
            import ctranslate2
            ct2_version = ctranslate2.__version__
        except Exception:
            ct2_version = "Unknown"

        cuda_runtime_status = "Available" if device == "cuda" else "Missing/Failed"

        init_time = time.time() - start_time
        logger.info(
            f"Faster Whisper ({model_size}) loaded successfully in {init_time:.2f} seconds.\n"
            f"  -> Selected Device: {device}\n"
            f"  -> Compute Type: {compute_type}\n"
            f"  -> CTranslate2 Version: {ct2_version}\n"
            f"  -> CUDA Runtime Status: {cuda_runtime_status}\n"
            f"  -> CUDA Version: {cuda_version}\n"
            f"  -> GPU: {gpu_name}\n"
            f"  -> Fallback Reason: {fallback_reason}"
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
        temp_file.close()

        sf.write(
            temp_file.name,
            audio,
            self.sample_rate
        )

        return temp_file.name

    def _save_debug_audio(self, audio_path):
        try:
            debug_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_audio")
            os.makedirs(debug_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            debug_path = os.path.join(debug_dir, f"whisper_fail_{timestamp}.wav")
            shutil.copy2(audio_path, debug_path)
            print(f"\n[DEBUG] Saved debug audio to: {debug_path}\n")
        except Exception as e:
            logger.warning(f"Failed to save debug audio: {e}")

    # ======================================================
    # Speech to Text
    # ======================================================

    def transcribe(self, audio, language_code=None):
        """
        Convert speech to text.

        Parameters
        ----------
        audio : numpy.ndarray
        language_code: str (optional) - The two letter language code hint.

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
            
            logger.debug(f"Transcribing audio with hint language: {language_code}")

            text = ""
            segments = []
            info = None
            
            try:
                # Retry loop if first attempt yields empty text
                for attempt in range(2):
                    logger.debug(f"Whisper Transcription Attempt {attempt + 1}")
                    
                    # On retry, lower the beam size and increase temperature to force different decoding
                    current_beam = WHISPER_BEAM_SIZE if attempt == 0 else 1
                    current_temp = WHISPER_TEMPERATURES if attempt == 0 else [0.4, 0.6, 0.8]
                    current_best_of = WHISPER_BEST_OF if attempt == 0 else 1

                    segments_gen, info = self.model.transcribe(
                        audio_path,
                        language=language_code,
                        beam_size=current_beam,
                        best_of=current_best_of,
                        temperature=current_temp,
                        condition_on_previous_text=WHISPER_CONDITION_ON_PREV,
                        vad_filter=WHISPER_VAD_FILTER,
                        initial_prompt=WHISPER_INITIAL_PROMPT
                    )
                    
                    segments = list(segments_gen)
                    
                    text = " ".join(
                        segment.text.strip()
                        for segment in segments
                    )
                    
                    text = self._clean_transcript(text)
                    
                    if text.strip():
                        break # Success!
                        
                # Confidence Validation
                lang_prob = getattr(info, "language_probability", 1.0) if info else 1.0
                avg_no_speech = 0.0
                
                if len(segments) > 0:
                    avg_no_speech = sum(s.no_speech_prob for s in segments) / len(segments)
                
                logger.debug(f"Whisper Confidence - Lang Prob: {lang_prob:.2f}, No Speech Prob: {avg_no_speech:.2f}")
                
                # If language probability is too low or it's mostly no-speech, reject it
                if lang_prob < 0.4 or avg_no_speech > 0.6 or not text.strip():
                    logger.warning("Transcription rejected due to low confidence.")
                    if not text.strip():
                        print("No transcription produced.")
                        
                    self._save_debug_audio(audio_path)
                    
                    return {
                        "success": False,
                        "text": "",
                        "language": info.language if info else None,
                        "confidence": lang_prob,
                        "message": "LOW_CONFIDENCE"
                    }
                    
            except Exception as e:
                self._save_debug_audio(audio_path)
                import traceback
                print("\n==========================================================")
                print(f"Exception type: {type(e).__name__}")
                print(f"Exception message: {str(e)}")
                print(f"Full traceback:\n{traceback.format_exc()}")
                print("==========================================================\n")
                raise e
            finally:
                if os.path.exists(audio_path):
                    try:
                        os.remove(audio_path)
                    except Exception as e:
                        logger.warning(f"Failed to remove temporary audio file {audio_path}: {e}")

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

            import traceback
            print("\n==========================================================")
            print(f"Exception type: {type(e).__name__}")
            print(f"Exception message: {str(e)}")
            print(f"Full traceback:\n{traceback.format_exc()}")
            print("==========================================================\n")

            logger.exception("Speech recognition failed.")

            return {

                "success": False,

                "text": "",

                "language": None,

                "confidence": 0.0,

                "message": str(e)

            }

    # ======================================================
    # Post Processing
    # ======================================================

    def _clean_transcript(self, text: str) -> str:
        """Lightweight cleanup of Whisper formatting without changing meaning."""
        import re
        # Fix spacing
        text = re.sub(r'\s+', ' ', text).strip()
        # Fix multiple punctuation (e.g. .... -> ...)
        text = re.sub(r'\.{4,}', '...', text)
        # Fix multiple question marks/exclamations
        text = re.sub(r'\?{2,}', '?', text)
        text = re.sub(r'!{2,}', '!', text)
        # Capitalize first letter
        if text:
            text = text[0].upper() + text[1:]
        return text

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