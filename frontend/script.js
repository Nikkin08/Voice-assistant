// ==========================================
// AI Voice Assistant — Main Entry Point
// ==========================================

import { showToast } from './modules/toast.js';
import { transcribeAudio, sendTextChat, getAudioUrl } from './modules/api.js';
import { initSettings, getVoice, getLanguage } from './modules/settings.js';
import { initAudioPlayer, playAudio, interruptAudio } from './modules/audio.js';
import { initAudio, startRecording, stopRecording, cancelRecording, isRecording } from './modules/recorder.js';
import { initChat, addMessage, showTypingIndicator, removeTypingIndicator } from './modules/chat.js';

// DOM References
const mainVoiceBtn = document.getElementById('mainVoiceBtn');
const endConversationBtn = document.getElementById('endConversationBtn');
const muteBtn = document.getElementById('muteBtn');
const voiceStatus = document.getElementById('voiceStatus');

const iconPlay = document.getElementById('iconPlay');
const iconStop = document.getElementById('iconStop');
const iconUnmuted = document.getElementById('iconUnmuted');
const iconMuted = document.getElementById('iconMuted');

const waveformCanvas = document.getElementById('waveformCanvas');
const visualSpinner = document.getElementById('visualSpinner');
const visualTyping = document.getElementById('visualTyping');
const visualAvatar = document.getElementById('visualAvatar');

// State
let isMuted = false;
let currentLoop = false; 

// Debug Mode: append ?debug=true to URL
const urlParams = new URLSearchParams(window.location.search);
const DEBUG_MODE = urlParams.has('debug');

export function init() {
    initChat();
    initSettings();
    initAudioPlayer();
    bindEvents();
    setState('idle');
}

function bindEvents() {
    mainVoiceBtn.addEventListener('click', handleMainAction);
    endConversationBtn.addEventListener('click', endConversation);
    muteBtn.addEventListener('click', toggleMute);
}

function toggleMute() {
    isMuted = !isMuted;
    if (isMuted) {
        iconUnmuted.style.display = 'none';
        iconMuted.style.display = 'block';
        interruptAudio();
    } else {
        iconUnmuted.style.display = 'block';
        iconMuted.style.display = 'none';
    }
}

function setBodyState(state) {
    document.body.setAttribute('data-voice-state', state);
}

function hideAllVisuals() {
    waveformCanvas.style.display = 'none';
    visualSpinner.style.display = 'none';
    visualTyping.style.display = 'none';
    visualAvatar.style.display = 'none';
}

function setState(state) {
    setBodyState(state);
    hideAllVisuals();
    
    switch (state) {
        case 'idle':
            voiceStatus.textContent = "Idle";
            iconPlay.style.display = 'block';
            iconStop.style.display = 'none';
            endConversationBtn.style.display = 'none';
            break;
        case 'ready':
            voiceStatus.textContent = "Ready to Listen";
            iconPlay.style.display = 'block';
            iconStop.style.display = 'none';
            endConversationBtn.style.display = 'none';
            break;
        case 'listening':
            voiceStatus.textContent = "Listening...";
            iconPlay.style.display = 'none';
            iconStop.style.display = 'block';
            endConversationBtn.style.display = 'block';
            waveformCanvas.style.display = 'block';
            break;
        case 'recording':
            voiceStatus.textContent = "Recording...";
            iconPlay.style.display = 'none';
            iconStop.style.display = 'block';
            endConversationBtn.style.display = 'block';
            waveformCanvas.style.display = 'block';
            break;
        case 'uploading':
            voiceStatus.textContent = "Uploading...";
            iconPlay.style.display = 'none';
            iconStop.style.display = 'block';
            endConversationBtn.style.display = 'block';
            visualSpinner.style.display = 'block';
            break;
        case 'transcribing':
            voiceStatus.textContent = "Transcribing...";
            iconPlay.style.display = 'none';
            iconStop.style.display = 'block';
            endConversationBtn.style.display = 'block';
            visualSpinner.style.display = 'block';
            break;
        case 'thinking':
            voiceStatus.textContent = "Thinking...";
            iconPlay.style.display = 'none';
            iconStop.style.display = 'block';
            endConversationBtn.style.display = 'block';
            visualTyping.style.display = 'flex';
            break;
        case 'speaking':
            voiceStatus.textContent = "Speaking";
            iconPlay.style.display = 'none';
            iconStop.style.display = 'block';
            endConversationBtn.style.display = 'block';
            visualAvatar.style.display = 'block';
            break;
    }
}

async function handleMainAction() {
    const state = document.body.getAttribute('data-voice-state');
    
    if (state === 'idle' || state === 'ready') {
        // Start Assistant
        currentLoop = true;
        try {
            await initAudio();
            setState('ready');
            startAssistantLoop();
        } catch (err) {
            console.error(err);
            showToast("Microphone permission denied", "error");
            setState('idle');
        }
    } 
    else if (state === 'listening' || state === 'recording') {
        // Force stop recording early
        stopRecording();
    }
    else if (state === 'speaking') {
        // Interrupt speech and return to listening
        interruptAudio();
    }
}

async function startAssistantLoop() {
    if (!currentLoop) return;
    
    setState('listening');
    
    try {
        const recordResult = await startRecording(() => {
            setState('recording');
        });
        
        if (!recordResult) {
            if (currentLoop) setState('listening');
            return; // Cancelled
        }

        const { blob: audioBlob, duration, size } = recordResult;

        if (duration < 0.5) {
            throw new Error("Recording too short. Please try again.");
        }
        
        if (size === 0) {
            throw new Error("Empty audio received. Please check your microphone.");
        }
        
        setState('uploading');
        
        setState('transcribing');
        const language = getLanguage();
        const transcribeResult = await transcribeAudio(audioBlob, language);
        
        if (transcribeResult.timings) {
            console.log("Transcribe Timings:", transcribeResult.timings);
        }
        
        if (!transcribeResult.success) throw new Error("Transcription failed");
        
        const userText = transcribeResult.text;
        
        if (transcribeResult.is_low_confidence) {
            addMessage("*(Inaudible)*", 'user');
        } else {
            addMessage(userText, 'user');
        }
        
        if (!currentLoop) return;

        // 2. LLM + TTS
        setState('thinking');
        showTypingIndicator();
        
        const voice = getVoice();
        const chatResult = await sendTextChat(userText, voice, language);
        
        if (chatResult.timings) {
            console.log("LLM/TTS Timings:", chatResult.timings);
        }
        
        removeTypingIndicator();
        
        if (!currentLoop) return;

        addMessage(chatResult.assistant_text, 'assistant');
        
        if (DEBUG_MODE) {
            console.table({
                "Recording Duration (s)": duration.toFixed(2),
                "Audio Size (bytes)": size,
                "Detected Language": transcribeResult.language,
                "Whisper Confidence": transcribeResult.confidence?.toFixed(2),
                "Upload & Preprocess (s)": transcribeResult.timings?.upload_process_time,
                "Whisper (s)": transcribeResult.timings?.whisper_time,
                "LLM (s)": chatResult.timings?.llm_time,
                "TTS (s)": chatResult.timings?.tts_time,
                "Total Time (s)": chatResult.timings?.total_time
            });
        }
        
        if (!isMuted && chatResult.audio_url) {
            setState('speaking');
            const finished = await playAudio(getAudioUrl(chatResult.audio_url));
            if (currentLoop) {
                startAssistantLoop(); // Loop back to listening when finished or interrupted
            }
        } else {
            // Muted -> Pause briefly then loop
            setTimeout(() => {
                if (currentLoop) startAssistantLoop();
            }, 2000);
        }
        
    } catch (err) {
        removeTypingIndicator();
        console.error(err);
        showToast(err.message, "error");
        
        // Return to listening after error
        setTimeout(() => {
            if (currentLoop) startAssistantLoop();
        }, 1500);
    }
}

function endConversation() {
    currentLoop = false;
    cancelRecording();
    interruptAudio();
    setState('idle');
}

// Auto-init
document.addEventListener('DOMContentLoaded', () => {
    init();
});