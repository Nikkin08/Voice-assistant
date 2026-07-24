import streamlit as st
import requests
from pathlib import Path

from sidebar import render_sidebar

st.set_page_config(
    page_title="Voice",
    page_icon="🎙️",
    layout="wide"
)

# ---------- Load CSS ----------
css_file = Path(__file__).parent / "style.css"

if css_file.exists():
    with open(css_file, "r", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

# ---------- Sidebar ----------
language, voice, speed = render_sidebar()

# ---------- Main UI ----------
st.title("🎙️ Multilingual Voice Generator")

text = st.text_area(
    "Enter Text",
    height=180,
    placeholder="Type something here..."
)

if st.button("Generate Speech", use_container_width=True):

    if not text.strip():
        st.warning("Please enter some text.")
    else:

        with st.spinner("Generating Speech..."):

            try:

                response = requests.post(
                    "http://127.0.0.1:5000/api/tts",
                    json={
                        "text": text,
                        "language": language,
                        "voice": voice,
                        "speed": speed
                    },
                    timeout=120
                )

                data = response.json()

                if data["success"]:

                    st.success("Speech generated successfully!")

                    st.write("Detected Language:",
                             data["detected_language"])

                    st.write("Translated Text:")

                    st.info(data["translated_text"])

                    audio_url = (
                        "http://127.0.0.1:5000"
                        + data["audio"]
                    )

                    st.audio(audio_url)

                else:

                    st.error(data["message"])

            except Exception as e:

                st.error(str(e))