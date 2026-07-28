"""
app.py

Main FastAPI Application
"""

import os

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException,
    Depends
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
    get_history_service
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
async def voice_chat(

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
    history_service=Depends(get_history_service)

):

    try:

        # ---------------------------------------
        # Save uploaded audio
        # ---------------------------------------

        audio_path = audio_service.save_uploaded_audio(audio)

        # ---------------------------------------
        # Audio Processing
        # ---------------------------------------

        audio_data = audio_service.preprocess(audio_path)

        audio_data = vad_service.process(audio_data)

        audio_data = noise_service.process(audio_data)

        # ---------------------------------------
        # Speech To Text
        # ---------------------------------------

        whisper_result = whisper_service.transcribe(audio_data)

        if not whisper_result["success"]:
            raise HTTPException(
                status_code=400,
                detail=whisper_result["message"]
            )

        user_text = whisper_result["text"]

        detected_code = whisper_result["language"]

        detected_language = language_service.get_language_name(
            detected_code
        )

        # ---------------------------------------
        # Translation (Input)
        # ---------------------------------------

        prompt = user_text

        if detected_language != language:

            result = translation_service.translate_by_name(
                user_text,
                detected_language,
                language
            )

            prompt = result["translated_text"]

        # ---------------------------------------
        # LLM Generation
        # ---------------------------------------

        llm_result = llm_service.voice_assistant(prompt)

        if llm_result.get("success"):
            response = llm_result.get("response", "")
        else:
            response = llm_result.get("message", "I'm sorry, the language model is unavailable.")

        # ---------------------------------------
        # Clean Response
        # ---------------------------------------

        response = postprocess_service.process(response)

        # ---------------------------------------
        # TTS
        # ---------------------------------------

        tts_result = tts_service.text_to_speech(
            response,
            language,
            voice
        )

        # ---------------------------------------
        # Save History
        # ---------------------------------------

        history_service.add_conversation(
            user_text,
            response,
            language,
            voice
        )

        if tts_result.get("success"):
            audio_file = tts_result.get("file_name")
            audio_url = f"/audio/{audio_file}"
        else:
            audio_file = None
            audio_url = None

        logger.info("Returning API response...")

        return {

            "success": True,

            "user_text": user_text,

            "assistant_text": response,

            "detected_language": detected_language,

            "language": language,

            "voice": voice,

            "audio_file": audio_file,

            "audio_url": audio_url

        }

    except Exception as e:

        logger.exception(e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ==========================================================
# Text Chat
# ==========================================================

@app.post("/text-chat")
async def text_chat(

    request: TextChatRequest,

    llm_service=Depends(get_llm_service),
    postprocess_service=Depends(get_postprocess_service),
    tts_service=Depends(get_tts_service),
    history_service=Depends(get_history_service)

):

    try:

        llm = llm_service.voice_assistant(
            request.text
        )

        if llm.get("success"):
            response = llm.get("response", "")
        else:
            response = llm.get("message", "I'm sorry, the language model is unavailable.")

        response = postprocess_service.process(
            response
        )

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

        logger.info("Returning API response...")

        return {

            "success": True,

            "assistant_text": response,

            "audio_file": audio_file,

            "audio_url": audio_url

        }

    except Exception as e:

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