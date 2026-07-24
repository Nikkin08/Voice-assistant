"""
sidebar.py

Sidebar UI for the Voice application.
"""

import streamlit as st


# ==========================================================
# Available Voices
# ==========================================================

VOICE_MAP = {

    "English": [
        "en-US-JennyNeural",
        "en-US-GuyNeural"
    ],

    "Tamil": [
        "ta-IN-PallaviNeural",
        "ta-IN-ValluvarNeural"
    ],

    "Hindi": [
        "hi-IN-SwaraNeural",
        "hi-IN-MadhurNeural"
    ]
}


# ==========================================================
# Sidebar
# ==========================================================

def render_sidebar():
    """
    Render the application sidebar.

    Returns
    -------
    tuple
        language, voice, speed
    """

    with st.sidebar:

        st.title("🎙️ Voice")

        st.markdown("---")

        st.subheader("Language")

        language = st.selectbox(
            "Output Language",
            [
                "English",
                "Tamil",
                "Hindi"
            ]
        )

        st.subheader("Voice")

        voice = st.selectbox(
            "Choose Voice",
            VOICE_MAP[language]
        )

        st.subheader("Speech Speed")

        speed = st.slider(
            "Speed",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.1
        )

        st.markdown("---")

        st.subheader("Supported Languages")

        st.success("🇺🇸 English")
        st.success("🇮🇳 Hindi")
        st.success("🇮🇳 Tamil")

        st.markdown("---")

        st.caption("Voice v1.0")

    return language, voice, speed