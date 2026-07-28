# 🎙️ Multilingual AI Voice Assistant

A modern multilingual AI Voice Assistant built with **FastAPI**, **Streamlit**, **Google Gemini**, **Faster-Whisper**, and **Edge TTS**.

The assistant supports both **voice** and **text** conversations in multiple Indian languages.

---

## Features

- 🎤 Speech-to-Text using Faster-Whisper
- 🤖 AI responses using Google Gemini
- 🌍 Supports English, Tamil, and Hindi
- 🔄 Automatic language detection
- 🌐 Language translation
- 🗣️ Natural voice synthesis using Edge TTS
- 🔇 Voice Activity Detection (Silero VAD)
- 🔉 Noise Reduction
- 💬 Text Chat
- 🎙️ Voice Chat
- 📜 Conversation History
- 🎨 Modern Streamlit Interface

---

# Architecture

```
                User

                  │
                  ▼

        Streamlit Frontend

                  │
          HTTP REST API

                  │

            FastAPI Backend

                  │

      ┌──────── Audio Pipeline ────────┐

      Upload Audio
            │
            ▼

     Voice Activity Detection

            │
            ▼

      Noise Reduction

            │
            ▼

      Faster Whisper STT

            │
            ▼

     Language Detection

            │
            ▼

       Translation

            │
            ▼

      Google Gemini

            │
            ▼

     Response Cleaning

            │
            ▼

        Edge TTS

            │
            ▼

        Audio Response
```

---

# Project Structure

```
Voice-Assistant/

│

├── backend/

│   ├── app.py

│   ├── config.py

│   ├── logger.py

│   ├── models.py

│   ├── dependencies.py

│   ├── audio_service.py

│   ├── vad_service.py

│   ├── noise_reduction_service.py

│   ├── whisper_service.py

│   ├── language_service.py

│   ├── translation_service.py

│   ├── llm_service.py

│   ├── postprocess_service.py

│   ├── tts_service.py

│   ├── history_service.py

│

├── frontend/

│   ├── app.py

│   ├── api.py

│   ├── sidebar.py

│   └── style.css

│

├── requirements.txt

├── .env

└── README.md
```

---

# Technologies

- Python 3.11
- FastAPI
- Streamlit
- Google Gemini
- Faster Whisper
- Edge TTS
- Deep Translator
- Silero VAD
- Noisereduce
- Librosa
- NumPy
- Requests

---

# Installation

Clone the repository

```bash
git clone <repository-url>

cd Voice-Assistant
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file.

```env
GOOGLE_API_KEY=YOUR_API_KEY

HOST=0.0.0.0

PORT=8000

DEBUG=True
```

---

# Run Backend

```bash
cd backend

python app.py
```

---

# Run Frontend

```bash
cd frontend

streamlit run app.py
```

---

# API Endpoints

| Method | Endpoint | Description |
|----------|----------------|------------------------|
| GET | / | Health Check |
| POST | /text-chat | Text Chat |
| POST | /voice-chat | Voice Chat |
| GET | /history | Conversation History |
| DELETE | /history | Clear History |
| GET | /audio/{filename} | Download Audio |

---

# Supported Languages

- English
- Tamil
- Hindi

---

# Future Improvements

- Streaming responses
- Live microphone recording
- Authentication
- User profiles
- Docker support
- Redis caching
- Database support
- Conversation memory
- Voice cloning

---

# License

MIT License

---

# Author

Your Name

GitHub:

LinkedIn:
