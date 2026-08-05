// ==========================================
// Audio Playback Module (Promise based)
// ==========================================

import { formatTime } from './utils.js';

let currentAudio = null;
let progressInterval = null;
let playerBar = null;
let currentResolve = null;

/**
 * Initialize audio player references
 */
export function initAudioPlayer() {
    playerBar = document.getElementById('audioPlayerBar');
}

/**
 * Play audio from URL with player controls, returns a Promise.
 * Resolves to true if finished naturally, false if interrupted.
 */
export function playAudio(url) {
    stopAudio();

    return new Promise((resolve) => {
        currentResolve = resolve;
        currentAudio = new Audio(url);

        const playPauseBtn = document.getElementById('audioPlayPause');
        const progressEl = document.getElementById('audioProgress');
        const timeEl = document.getElementById('audioTime');

        // Show player bar
        if (playerBar) playerBar.classList.add('audio-player--visible');
        if (playPauseBtn) playPauseBtn.innerHTML = getPauseIcon();

        currentAudio.addEventListener('loadedmetadata', () => {
            startProgressTracking(progressEl, timeEl);
        });

        currentAudio.addEventListener('ended', () => {
            onAudioEnded(playPauseBtn, progressEl, timeEl);
            if (currentResolve) {
                currentResolve(true); // Finished naturally
                currentResolve = null;
            }
        });

        currentAudio.addEventListener('error', (e) => {
            console.error('Audio playback error:', e);
            hidePlayer();
            if (currentResolve) {
                currentResolve(false); // Error -> interrupted
                currentResolve = null;
            }
        });

        currentAudio.play().catch(e => {
            console.error('Audio play failed:', e);
            hidePlayer();
            if (currentResolve) {
                currentResolve(false); // Play blocked -> interrupted
                currentResolve = null;
            }
        });
    });
}

/**
 * Toggle play/pause
 */
export function togglePlayPause() {
    if (!currentAudio) return;

    const playPauseBtn = document.getElementById('audioPlayPause');
    const progressEl = document.getElementById('audioProgress');
    const timeEl = document.getElementById('audioTime');

    if (currentAudio.paused) {
        currentAudio.play();
        if (playPauseBtn) playPauseBtn.innerHTML = getPauseIcon();
        startProgressTracking(progressEl, timeEl);
    } else {
        currentAudio.pause();
        if (playPauseBtn) playPauseBtn.innerHTML = getPlayIcon();
        clearInterval(progressInterval);
    }
}

/**
 * Stop and clean up audio, resolves current promise with false (interrupted)
 */
export function stopAudio() {
    if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0;
        currentAudio = null;
    }
    clearInterval(progressInterval);
    progressInterval = null;
    hidePlayer();
    
    if (currentResolve) {
        currentResolve(false); // Interrupted
        currentResolve = null;
    }
}

/**
 * Interrupt audio (for when user starts new action)
 */
export function interruptAudio() {
    stopAudio();
}

/**
 * Check if audio is currently playing
 */
export function isPlaying() {
    return currentAudio && !currentAudio.paused;
}

// ---- Internal helpers ----

function startProgressTracking(progressEl, timeEl) {
    clearInterval(progressInterval);
    progressInterval = setInterval(() => {
        if (!currentAudio) { clearInterval(progressInterval); return; }
        const pct = (currentAudio.currentTime / currentAudio.duration) * 100 || 0;
        if (progressEl) progressEl.style.width = pct + '%';
        if (timeEl) {
            const remaining = currentAudio.duration - currentAudio.currentTime;
            timeEl.textContent = formatTime(Math.max(0, remaining));
        }
    }, 100);
}

function onAudioEnded(playPauseBtn, progressEl, timeEl) {
    clearInterval(progressInterval);
    if (playPauseBtn) playPauseBtn.innerHTML = getReplayIcon();
    if (progressEl) progressEl.style.width = '100%';
    if (timeEl) timeEl.textContent = '0:00';
}

function hidePlayer() {
    if (playerBar) playerBar.classList.remove('audio-player--visible');
    clearInterval(progressInterval);
}

function getPauseIcon() {
    return `<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg>`;
}

function getPlayIcon() {
    return `<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>`;
}

function getReplayIcon() {
    return `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>`;
}
