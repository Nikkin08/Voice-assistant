// ==========================================
// Elements
// ==========================================

const settingsBtn = document.getElementById("settingsBtn");
const settingsPopup = document.getElementById("settingsPopup");

const sendButton = document.getElementById("sendButton");
const messageInput = document.getElementById("messageInput");

const chatContainer = document.getElementById("chatContainer");
const welcomeScreen = document.getElementById("welcomeScreen");

const recordButton = document.getElementById("recordButton");
const composerMic = document.getElementById("composerMic");

const audioUpload = document.getElementById("audioUpload");
const uploadLabel = document.querySelector('label[for="audioUpload"]');

const voiceSelect = document.getElementById("voiceSelect");
const languageSelect = document.getElementById("languageSelect");

// ==========================================
// State
// ==========================================
const API = "";
let isProcessing = false;
let mediaRecorder = null;
let audioChunks = [];
let statusInterval = null;

// ==========================================
// Settings Popup
// ==========================================
settingsBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    settingsPopup.classList.toggle("show");
});

document.addEventListener("click", (e) => {
    if (!settingsPopup.contains(e.target)) {
        settingsPopup.classList.remove("show");
    }
});

// ==========================================
// UI Helpers
// ==========================================
function removeWelcomeScreen() {
    if (welcomeScreen && welcomeScreen.parentNode) {
        welcomeScreen.remove();
    }
}

function setUIState(processing) {
    isProcessing = processing;
    messageInput.disabled = processing;
    sendButton.disabled = processing;
    audioUpload.disabled = processing;
    
    if (processing) {
        uploadLabel.classList.add("disabled");
        composerMic.classList.add("disabled");
        sendButton.innerHTML = '<span class="loading-spinner"></span>';
    } else {
        uploadLabel.classList.remove("disabled");
        composerMic.classList.remove("disabled");
        sendButton.innerHTML = "➜";
    }
}

// ==========================================
// Message Bubbles
// ==========================================
function addMessage(text, sender) {
    if (!text) return null;
    removeWelcomeScreen();
    removeTyping();

    const wrapper = document.createElement("div");
    wrapper.className = sender === "user" ? "message-row user" : "message-row assistant";

    const bubble = document.createElement("div");
    bubble.className = sender === "user" ? "message user-message" : "message assistant-message";
    bubble.innerText = text;

    wrapper.appendChild(bubble);
    chatContainer.appendChild(wrapper);
    chatContainer.scrollTop = chatContainer.scrollHeight;

    return bubble;
}

function displayError(msg) {
    addMessage(msg, "assistant");
}

// ==========================================
// Typing & Status Indicator
// ==========================================
function showTyping(initialStatus = "Thinking...") {
    removeWelcomeScreen();
    removeTyping();

    const wrapper = document.createElement("div");
    wrapper.className = "message-row assistant";
    wrapper.id = "typing";

    const bubble = document.createElement("div");
    bubble.className = "message assistant-message";
    
    bubble.innerHTML = `
        <div class="typing-indicator">
            <span></span><span></span><span></span>
        </div>
        <div id="typingStatus" class="status-message" style="margin-top: 8px;">${initialStatus}</div>
    `;

    wrapper.appendChild(bubble);
    chatContainer.appendChild(wrapper);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function updateTypingStatus(status) {
    const statusEl = document.getElementById("typingStatus");
    if (statusEl) {
        statusEl.innerText = status;
    }
}

function removeTyping() {
    const typing = document.getElementById("typing");
    if (typing) {
        typing.remove();
    }
    if (statusInterval) {
        clearInterval(statusInterval);
        statusInterval = null;
    }
}

function startStatusCycle(statuses, intervalMs = 2000) {
    let index = 0;
    statusInterval = setInterval(() => {
        index = Math.min(index + 1, statuses.length - 1);
        updateTypingStatus(statuses[index]);
    }, intervalMs);
}

// ==========================================
// Chat Logic
// ==========================================
async function sendMessage() {
    if (isProcessing) return;
    const text = messageInput.value.trim();
    if (text === "") return;

    addMessage(text, "user");
    messageInput.value = "";
    
    setUIState(true);
    showTyping("Generating response...");
    
    startStatusCycle(["Generating response...", "Generating speech..."], 2500);

    try {
        const response = await fetch(`${API}/text-chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text: text,
                voice: voiceSelect.value,
                language: languageSelect.value
            })
        });

        const data = await response.json();
        removeTyping();

        if (!response.ok) {
            throw new Error(data.detail || "Server error");
        }

        if (data.assistant_text) {
            addMessage(data.assistant_text, "assistant");
        }
        if (data.audio_url) {
            const audio = new Audio(API + data.audio_url);
            audio.play();
        }
    } catch (err) {
        removeTyping();
        displayError(err.message || "Unable to connect to the backend.");
        console.error(err);
    } finally {
        setUIState(false);
    }
}

// ==========================================
// Events
// ==========================================
sendButton.addEventListener("click", sendMessage);

messageInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// ==========================================
// Upload Logic
// ==========================================
async function handleAudioUpload(file, userBubble) {
    if (isProcessing) return;
    setUIState(true);
    showTyping("Uploading audio...");
    
    const statuses = [
        "Processing audio...", 
        "Removing noise...", 
        "Transcribing speech...", 
        "Generating response...", 
        "Generating speech..."
    ];
    startStatusCycle(statuses, 2000);

    const formData = new FormData();
    formData.append("audio", file);
    formData.append("voice", voiceSelect.value);
    formData.append("language", languageSelect.value);

    try {
        const response = await fetch(`${API}/voice-chat`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();
        removeTyping();

        if (!response.ok) {
            throw new Error(data.detail || "Server error");
        }

        if (data.user_text && userBubble) {
            userBubble.innerText = data.user_text;
        } else if (data.user_text) {
            addMessage(data.user_text, "user");
        }

        if (data.assistant_text) {
            addMessage(data.assistant_text, "assistant");
        }
        if (data.audio_url) {
            const audio = new Audio(API + data.audio_url);
            audio.play();
        }
    } catch (err) {
        removeTyping();
        displayError(err.message || "Could not understand the audio.");
        console.error(err);
    } finally {
        setUIState(false);
    }
}

audioUpload.addEventListener("change", () => {
    if (audioUpload.files.length > 0) {
        const bubble = addMessage("🎤 Uploaded audio", "user");
        handleAudioUpload(audioUpload.files[0], bubble);
        audioUpload.value = ""; // Reset
    }
});

// ==========================================
// Microphone Recording
// ==========================================
async function toggleRecording(button) {
    if (isProcessing) return;

    if (mediaRecorder && mediaRecorder.state === "recording") {
        mediaRecorder.stop();
        button.classList.remove("recording");
        return;
    }

    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = event => {
            if (event.data.size > 0) {
                audioChunks.push(event.data);
            }
        };

        mediaRecorder.onstop = () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            stream.getTracks().forEach(track => track.stop());
            
            const bubble = addMessage("🎤 Voice message", "user");
            handleAudioUpload(audioBlob, bubble);
        };

        mediaRecorder.start();
        button.classList.add("recording");
    } catch (err) {
        console.error("Microphone access denied:", err);
        displayError("Microphone access denied or not available.");
    }
}

if (recordButton) recordButton.addEventListener("click", () => toggleRecording(recordButton));
if (composerMic) composerMic.addEventListener("click", () => toggleRecording(composerMic));