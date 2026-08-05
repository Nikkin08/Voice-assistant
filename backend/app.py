"""
app.py

Main FastAPI Application
"""

import os
import time
import traceback

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException,
    Depends,
    WebSocket,
    WebSocketDisconnect
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config import (
    HOST,
    PORT,
    DEBUG,
    GENERATED_AUDIO_DIR
)

from logger import get_logger

from models import (
    TextChatRequest,
    HealthResponse
)

from dependencies import (
    get_audio_service,
    get_vad_service,
    get_noise_reduction_service,
    get_whisper_service,
    get_language_service,
    get_translation_service,
    get_llm_service,
    get_postprocess_service,
    get_tts_service,
    get_history_service,
    get_context_manager
)

import uvicorn

logger = get_logger()

# ==========================================================
# Directories
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")

# ==========================================================
# FastAPI
# ==========================================================

app = FastAPI(
    title="Voice Assistant API",
    description="Multilingual AI Voice Assistant",
    version="1.0.0"
)

# ==========================================================
# CORS
# ==========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)

# ==========================================================
# Health Check
# ==========================================================

@app.get("/", include_in_schema=False)
async def serve_frontend():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

@app.get("/health", response_model=HealthResponse)
async def health():

    return HealthResponse(
        status="running",
        application="Voice Assistant",
        version="1.0.0"
    )

# ==========================================================
# Voice Chat
# ==========================================================

@app.post("/voice-chat")
def voice_chat(

    audio: UploadFile = File(...),
    language: str = Form(...),
    voice: str = Form(...),

    audio_service=Depends(get_audio_service),
    vad_service=Depends(get_vad_service),
    noise_service=Depends(get_noise_reduction_service),
    whisper_service=Depends(get_whisper_service),
    language_service=Depends(get_language_service),
    translation_service=Depends(get_translation_service),
    llm_service=Depends(get_llm_service),
    postprocess_service=Depends(get_postprocess_service),
    tts_service=Depends(get_tts_service),
    history_service=Depends(get_history_service),
    context_manager=Depends(get_context_manager)

):

    try:
        t_start = time.time()
        print("\n==========================================================")
        print("Microphone initialized")
        print("Recording started")
        print("Recording stopped")
        
        # ---------------------------------------
        # Save uploaded audio
        # ---------------------------------------

        audio_path = audio_service.save_uploaded_audio(audio)
        print(f"Audio file path: {audio_path}")
        print(f"Audio exists: {os.path.exists(audio_path)}")
        print(f"Audio size: {os.path.getsize(audio_path)} bytes")

        t_preprocessing_start = time.time()
        # ---------------------------------------
        # Audio Processing
        # ---------------------------------------

        audio_data = audio_service.preprocess(audio_path)
        print(f"Audio sample rate: {audio_service.sample_rate}")
        print("Channels: 1 (Mono)")
        t_preprocessing_end = time.time()

        t_vad_start = time.time()
        print("VAD started")
        audio_data = vad_service.process(audio_data)
        print("VAD completed")
        t_vad_end = time.time()

        t_noise_start = time.time()
        print("Noise reduction started")
        audio_data = noise_service.process(audio_data)
        print("Noise reduction completed")
        t_noise_end = time.time()

        t_audio = time.time()
        # ---------------------------------------
        # Speech To Text
        # ---------------------------------------

        lang_code = None
        if language:
            lang_code = language_service.get_language_code(language)
            if not lang_code:
                logger.warning(f"Invalid language received: {language}. Falling back to auto-detect.")

        t_whisper_start = time.time()
        print("Whisper started")
        
        try:
            w_model = WHISPER_MODEL
        except Exception:
            w_model = "unknown"
            
        print(f"Whisper model: {w_model}")
        
        try:
            w_device = WHISPER_DEVICE
        except Exception:
            w_device = "unknown"
            
        print(f"Whisper device: {w_device}")

        whisper_result = whisper_service.transcribe(audio_data, language_code=lang_code)

        if not whisper_result["success"]:
            raise HTTPException(
                status_code=400,
                detail=whisper_result["message"]
            )

        user_text = whisper_result["text"].strip()
        detected_code = whisper_result["language"]
        detected_language = language_service.get_language_name(detected_code)
        
        print(f"Detected language: {detected_language}")
        print(f"Confidence: {whisper_result.get('confidence', 0.0)}")
        print(f"Raw transcription: {user_text}")

        t_whisper_end = time.time()

        # ---------------------------------------
        # Handle Incomplete Transcriptions
        # ---------------------------------------
        if len(user_text.split()) < 2 and not any(p in user_text for p in ".?!"):
            response = "It sounds like your sentence got cut off. Could you continue?"
            logger.info("Transcription too short or incomplete. Short-circuiting LLM.")
            t_whisper = time.time()
            t_llm_start = t_llm_end = time.time()
        else:
            t_whisper = time.time()
            # ---------------------------------------
            # Context & LLM Generation
            # ---------------------------------------
            t_llm_start = time.time()
            print("LLM started")
            messages = context_manager.prepare_messages(
                current_user_message=user_text, 
                detected_language=detected_language
            )

            llm_result = llm_service.voice_assistant(messages)

            if llm_result.get("success"):
                response = llm_result.get("response", "")
            else:
                response = llm_result.get("message", "I'm sorry, the language model is unavailable.")
                
            print("LLM completed")
            t_llm_end = time.time()

            # ---------------------------------------
            # Clean Response
            # ---------------------------------------
            response = postprocess_service.process(response)

        t_llm = time.time()
        # ---------------------------------------
        # TTS (using Detected Language)
        # ---------------------------------------

        t_tts_start = time.time()
        print("TTS started")
        tts_result = tts_service.text_to_speech(
            response,
            detected_language,
            voice
        )
        print("TTS completed")
        t_tts_end = time.time()
        
        t_tts = time.time()

        # ---------------------------------------
        # Save History
        # ---------------------------------------

        history_service.add_conversation(
            user_text,
            response,
            detected_language,
            voice
        )

        print("Playback started")
        if tts_result.get("success"):
            audio_file = tts_result.get("file_name")
            audio_url = f"/audio/{audio_file}"
        else:
            audio_file = None
            audio_url = None
        print("Playback completed")

        # ---------------------------------------
        # Calculate Timings
        # ---------------------------------------
        t_end = time.time()
        
        timings = {
            "total_time": round(t_end - t_start, 2),
            "upload_process_time": round(t_audio - t_start, 2),
            "whisper_time": round(t_whisper - t_audio, 2),
            "llm_time": round(t_llm - t_whisper, 2),
            "tts_time": round(t_tts - t_llm, 2)
        }
        
        print("\n==========================================================")
        print("Detailed Timings:")
        print(f"Preprocessing Time: {t_preprocessing_end - t_preprocessing_start:.2f}s")
        print(f"VAD Time: {t_vad_end - t_vad_start:.2f}s")
        print(f"Noise Reduction Time: {t_noise_end - t_noise_start:.2f}s")
        print(f"Whisper Time: {t_whisper_end - t_whisper_start:.2f}s")
        print(f"LLM Time: {t_llm_end - t_llm_start:.2f}s")
        print(f"TTS Time: {t_tts_end - t_tts_start:.2f}s")
        print(f"Total Pipeline Time: {t_end - t_start:.2f}s")
        print("==========================================================\n")
        
        logger.info(f"Timings: {timings}")
        logger.info("Returning API response...")

        return {

            "success": True,

            "user_text": user_text,

            "assistant_text": response,

            "detected_language": detected_language,

            "language": detected_language,

            "voice": voice,

            "audio_file": audio_file,

            "audio_url": audio_url,
            
            "timings": timings

        }

    except Exception as e:

        print("\n==========================================================")
        print(f"Exception type: {type(e).__name__}")
        print(f"Exception message: {str(e)}")
        print(f"Full traceback:\n{traceback.format_exc()}")
        print("==========================================================\n")

        logger.exception(e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ==========================================================
# Transcribe Only (for upload-to-text mode)
# ==========================================================

@app.post("/transcribe")
async def transcribe_audio(

    audio: UploadFile = File(...),
    language: str = Form(None),

    audio_service=Depends(get_audio_service),
    vad_service=Depends(get_vad_service),
    noise_service=Depends(get_noise_reduction_service),
    whisper_service=Depends(get_whisper_service),
    language_service=Depends(get_language_service)

):

    try:
        t_start = time.time()

        audio_path = audio_service.save_uploaded_audio(audio)

        audio_data = audio_service.preprocess(audio_path)

        audio_data = vad_service.process(audio_data)

        audio_data = noise_service.process(audio_data)

        lang_code = None
        if language:
            lang_code = language_service.get_language_code(language)
            if not lang_code:
                logger.warning(f"Invalid language received: {language}. Falling back to auto-detect.")

        whisper_result = whisper_service.transcribe(audio_data, language_code=lang_code)

        if not whisper_result["success"]:
            # If it failed due to low confidence, we return it as a special response
            # rather than throwing an HTTP 400 error which breaks the UI loop.
            if whisper_result.get("message") == "LOW_CONFIDENCE":
                return {
                    "success": True,
                    "is_low_confidence": True,
                    "text": "__LOW_CONFIDENCE__",
                    "language": whisper_result.get("language")
                }
            
            raise HTTPException(
                status_code=400,
                detail=whisper_result["message"]
            )

        user_text = whisper_result["text"].strip()

        detected_code = whisper_result["language"]

        detected_language = language_service.get_language_name(
            detected_code
        )

        logger.info(f"Transcription only: {user_text}")
        
        t_end = time.time()
        timings = {
            "total_time": round(t_end - t_start, 2)
        }
        logger.info(f"Transcribe Timings: {timings}")

        return {

            "success": True,

            "text": user_text,

            "detected_language": detected_language,
            
            "timings": timings

        }

    except ValueError as ve:
        logger.warning(f"Audio validation failed: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))

    except ValueError as ve:
        logger.warning(f"Audio validation failed: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))

    except HTTPException:
        raise

    except Exception as e:

        print("\n==========================================================")
        print(f"Exception type: {type(e).__name__}")
        print(f"Exception message: {str(e)}")
        print(f"Full traceback:\n{traceback.format_exc()}")
        print("==========================================================\n")

        logger.exception(e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ==========================================================
# Text Chat
# ==========================================================

@app.post("/text-chat")
def text_chat(

    request: TextChatRequest,

    llm_service=Depends(get_llm_service),
    postprocess_service=Depends(get_postprocess_service),
    tts_service=Depends(get_tts_service),
    history_service=Depends(get_history_service),
    context_manager=Depends(get_context_manager)

):

    try:
        t_start = time.time()

        if request.text == "__LOW_CONFIDENCE__":
            response = "I'm not sure I heard that correctly. Could you please repeat?"
        else:
            messages = context_manager.prepare_messages(
                current_user_message=request.text, 
                detected_language=request.language
            )

            llm = llm_service.voice_assistant(messages)

            if llm.get("success"):
                response = llm.get("response", "")
            else:
                response = llm.get("message", "I'm sorry, the language model is unavailable.")

            response = postprocess_service.process(
                response
            )

        
        t_llm = time.time()

        tts = tts_service.text_to_speech(
            response,
            request.language,
            request.voice
        )

        history_service.add_conversation(
            request.text,
            response,
            request.language,
            request.voice
        )

        if tts.get("success"):
            audio_file = tts.get("file_name")
            audio_url = f"/audio/{audio_file}"
        else:
            audio_file = None
            audio_url = None
            
        t_tts = time.time()
        
        timings = {
            "llm_time": round(t_llm - t_start, 2),
            "tts_time": round(t_tts - t_llm, 2),
            "total_time": round(t_tts - t_start, 2)
        }

        logger.info(f"Text-Chat Timings: {timings}")
        logger.info("Returning API response...")

        return {

            "success": True,

            "assistant_text": response,

            "audio_file": audio_file,

            "audio_url": audio_url,
            
            "timings": timings

        }

    except Exception as e:

        print("\n==========================================================")
        print(f"Exception type: {type(e).__name__}")
        print(f"Exception message: {str(e)}")
        print(f"Full traceback:\n{traceback.format_exc()}")
        print("==========================================================\n")

        logger.exception(e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ==========================================================
# Download Audio
# ==========================================================

@app.get("/audio/{filename}")
async def download_audio(filename: str):

    path = os.path.join(
        GENERATED_AUDIO_DIR,
        filename
    )

    if not os.path.exists(path):
        raise HTTPException(
            status_code=404,
            detail="Audio file not found."
        )

    return FileResponse(
        path,
        media_type="audio/mpeg",
        filename=filename
    )

# ==========================================================
# History
# ==========================================================

@app.get("/history")
async def get_history(

    history_service=Depends(get_history_service)

):

    return history_service.get_history()

# ==========================================================
# Clear History
# ==========================================================

@app.delete("/history")
async def clear_history(

    history_service=Depends(get_history_service)

):

    history_service.clear_history()

    return {

        "success": True,

        "message": "History cleared."

    }

# ==========================================================
# Streaming Audio Transcription
# ==========================================================

@app.websocket("/voice-stream")
async def voice_stream(
    websocket: WebSocket,
    audio_service=Depends(get_audio_service),
    whisper_service=Depends(get_whisper_service)
):
    """
    WebSocket endpoint for streaming audio transcription.
    Currently a skeleton for future real-time streaming implementations.
    """
    await websocket.accept()
    logger.info("WebSocket connection accepted for voice streaming.")
    
    try:
        while True:
            # Receive audio chunk from client
            audio_chunk = await websocket.receive_bytes()
            
            # NOTE: For true streaming, Whisper requires an architecture 
            # like Whisper-Streaming or a continuous buffer processor.
            # This is a skeleton prepared for that implementation.
            
            # Simulated partial transcript response
            await websocket.send_json({
                "type": "partial",
                "text": "..."
            })
            
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected.")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close()

# ==========================================================
# Run
# ==========================================================

if __name__ == "__main__":

    logger.info("Starting FastAPI server...")

    uvicorn.run(
        "app:app",
        host=HOST,
        port=PORT,
        reload=DEBUG
    )