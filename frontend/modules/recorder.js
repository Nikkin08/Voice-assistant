// ==========================================
// Recorder Module (Voice-First VAD)
// ==========================================

let mediaRecorder = null;
let audioChunks = [];
let audioStream = null;
let audioContext = null;
let analyser = null;

let isSpeaking = false;
let lastSpeechTime = 0;
let animationFrame = null;
let vadResolve = null;

const VOLUME_THRESHOLD = 0.05; 
const SILENCE_TIMEOUT = 2500; // 2.5 seconds of silence triggers stop

/**
 * Check if currently recording
 */
export function isRecording() {
    return mediaRecorder && mediaRecorder.state === 'recording';
}

/**
 * Initialize Audio Devices Once
 */
export async function initAudio() {
    console.log("Initializing audio devices...");
    if (!audioStream) {
        audioStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    }
    
    if (!audioContext) {
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
    }
    if (audioContext.state === 'suspended') {
        await audioContext.resume();
    }

    if (!analyser) {
        const source = audioContext.createMediaStreamSource(audioStream);
        analyser = audioContext.createAnalyser();
        analyser.fftSize = 256;
        source.connect(analyser);
    }

    if (!mediaRecorder || mediaRecorder.state === 'inactive') {
        mediaRecorder = new MediaRecorder(audioStream);
    }

    console.log("Audio devices ready.");
}

/**
 * Start recording and auto-stop when silence is detected.
 * Returns a Promise that resolves with the Audio Blob.
 */
export async function startRecording(onSpeechDetected) {
    if (isRecording()) return Promise.resolve(null);
    
    return new Promise((resolve, reject) => {
        vadResolve = resolve;
        isSpeaking = false;
        audioChunks = [];
        let recordStartTime = 0;
        
        try {
            mediaRecorder.ondataavailable = (e) => {
                if (e.data.size > 0) audioChunks.push(e.data);
            };

            mediaRecorder.onstop = () => {
                cleanupAnimation();
                const blob = new Blob(audioChunks, { type: 'audio/webm' });
                const duration = (Date.now() - recordStartTime) / 1000; // in seconds
                console.info(`Recording stopped. Duration: ${duration.toFixed(2)}s, Size: ${blob.size} bytes`);
                if (vadResolve) {
                    vadResolve({ blob, duration, size: blob.size });
                    vadResolve = null;
                }
            };

            recordStartTime = Date.now();
            console.info("Recording started.");
            mediaRecorder.start();
            analyzeAudio(onSpeechDetected);
        } catch (err) {
            console.error("Start recording failed", err);
            reject(err);
        }
    });
}

/**
 * Force stop recording early (resolves the promise immediately)
 */
export function stopRecording() {
    if (isRecording()) {
        mediaRecorder.stop();
    }
}

/**
 * Cancel recording (resolves with null)
 */
export function cancelRecording() {
    if (isRecording()) {
        mediaRecorder.onstop = null;
        mediaRecorder.stop();
    }
    cleanupAnimation();
    if (vadResolve) {
        vadResolve(null);
        vadResolve = null;
    }
}

/**
 * Cleanup animation frame
 */
function cleanupAnimation() {
    if (animationFrame) {
        cancelAnimationFrame(animationFrame);
        animationFrame = null;
    }
    const canvas = document.getElementById('waveformCanvas');
    if (canvas) {
        const ctx = canvas.getContext('2d');
        if (ctx) ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
}

/**
 * VAD Analysis Loop
 */
function analyzeAudio(onSpeechDetected) {
    if (!analyser) return;

    const bufferLength = analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);
    
    const canvas = document.getElementById('waveformCanvas');
    let ctx = null, rect = null, dpr = 1;
    
    if (canvas) {
        ctx = canvas.getContext('2d');
        dpr = window.devicePixelRatio || 1;
        rect = canvas.getBoundingClientRect();
        canvas.width = rect.width * dpr;
        canvas.height = rect.height * dpr;
        ctx.scale(dpr, dpr);
    }

    function loop() {
        if (!isRecording()) return;
        animationFrame = requestAnimationFrame(loop);

        analyser.getByteFrequencyData(dataArray);

        let sum = 0;
        for (let i = 0; i < bufferLength; i++) sum += dataArray[i];
        const volume = (sum / bufferLength) / 255;

        // VAD Logic
        if (volume > VOLUME_THRESHOLD) {
            if (!isSpeaking) {
                isSpeaking = true;
                if (onSpeechDetected) onSpeechDetected();
            }
            lastSpeechTime = Date.now();
        } else {
            if (isSpeaking) {
                if (Date.now() - lastSpeechTime > SILENCE_TIMEOUT) {
                    isSpeaking = false;
                    console.log("Silence detected. Auto-stopping recording.");
                    stopRecording();
                    return;
                }
            }
        }

        // Draw Waveform
        if (ctx && rect) {
            ctx.clearRect(0, 0, rect.width, rect.height);
            const barCount = 40;
            const barWidth = rect.width / barCount - 2;
            const step = Math.floor(bufferLength / barCount);

            for (let i = 0; i < barCount; i++) {
                const val = dataArray[i * step] / 255;
                const barHeight = Math.max(3, val * rect.height * 0.8);

                const x = i * (barWidth + 2) + 1;
                const y = (rect.height - barHeight) / 2;

                ctx.fillStyle = `rgba(16, 163, 127, ${0.4 + val * 0.6})`;
                ctx.beginPath();
                ctx.roundRect(x, y, barWidth, barHeight, 2);
                ctx.fill();
            }
        }
    }
    loop();
}
