// ==========================================
// API Module
// ==========================================

const API_BASE = '';

/**
 * Send text chat to /text-chat
 */
export async function sendTextChat(text, voice, language) {
    const response = await fetch(`${API_BASE}/text-chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, voice, language })
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Server error');
    }

    return data;
}

/**
 * Send audio to /voice-chat (full pipeline: transcribe → LLM → TTS)
 */
export async function sendVoiceChat(audioBlob, voice, language) {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'recording.webm');
    formData.append('voice', voice);
    formData.append('language', language);

    const response = await fetch(`${API_BASE}/voice-chat`, {
        method: 'POST',
        body: formData
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Voice chat failed');
    }

    return data;
}

/**
 * Send audio to /transcribe (transcription only, no LLM)
 */
export async function transcribeAudio(audioBlob, language) {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'upload.webm');
    if (language) formData.append('language', language);

    const response = await fetch(`${API_BASE}/transcribe`, {
        method: 'POST',
        body: formData
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Transcription failed');
    }

    return data;
}

/**
 * Get audio URL
 */
export function getAudioUrl(audioUrl) {
    return `${API_BASE}${audioUrl}`;
}

/**
 * Fetch conversation history
 */
export async function fetchHistory() {
    const response = await fetch(`${API_BASE}/history`);
    if (!response.ok) throw new Error('Failed to fetch history');
    return response.json();
}

/**
 * Clear conversation history
 */
export async function clearHistory() {
    const response = await fetch(`${API_BASE}/history`, { method: 'DELETE' });
    if (!response.ok) throw new Error('Failed to clear history');
    return response.json();
}
