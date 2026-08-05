// ==========================================
// Settings Module
// ==========================================

const STORAGE_KEYS = {
    voice: 'va_voice',
    language: 'va_language',
    theme: 'va_theme'
};

const DEFAULTS = {
    voice: 'Female',
    language: 'English',
    theme: 'dark'
};

let settingsModal = null;
let settingsOverlay = null;

/**
 * Load settings from localStorage
 */
export function loadSettings() {
    return {
        voice: localStorage.getItem(STORAGE_KEYS.voice) || DEFAULTS.voice,
        language: localStorage.getItem(STORAGE_KEYS.language) || DEFAULTS.language,
        theme: localStorage.getItem(STORAGE_KEYS.theme) || DEFAULTS.theme
    };
}

/**
 * Save a single setting
 */
export function saveSetting(key, value) {
    if (STORAGE_KEYS[key]) {
        localStorage.setItem(STORAGE_KEYS[key], value);
    }
}

/**
 * Get current voice
 */
export function getVoice() {
    return localStorage.getItem(STORAGE_KEYS.voice) || DEFAULTS.voice;
}

/**
 * Get current language
 */
export function getLanguage() {
    return localStorage.getItem(STORAGE_KEYS.language) || DEFAULTS.language;
}

/**
 * Initialize settings UI
 */
export function initSettings() {
    settingsModal = document.getElementById('settingsModal');
    settingsOverlay = document.getElementById('settingsOverlay');

    const voiceSelect = document.getElementById('voiceSelect');
    const languageSelect = document.getElementById('languageSelect');
    const settingsBtn = document.getElementById('settingsBtn');
    const closeSettingsBtn = document.getElementById('closeSettingsBtn');

    // Load saved settings into UI
    const saved = loadSettings();
    if (voiceSelect) voiceSelect.value = saved.voice;
    if (languageSelect) languageSelect.value = saved.language;

    // Save on change
    if (voiceSelect) {
        voiceSelect.addEventListener('change', () => {
            saveSetting('voice', voiceSelect.value);
        });
    }

    if (languageSelect) {
        languageSelect.addEventListener('change', () => {
            saveSetting('language', languageSelect.value);
        });
    }

    // Open/close modal
    if (settingsBtn) {
        settingsBtn.addEventListener('click', openSettings);
    }

    if (closeSettingsBtn) {
        closeSettingsBtn.addEventListener('click', closeSettings);
    }

    if (settingsOverlay) {
        settingsOverlay.addEventListener('click', closeSettings);
    }

    // Escape key closes settings
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && settingsModal && settingsModal.classList.contains('settings--open')) {
            closeSettings();
        }
    });
}

function openSettings() {
    if (settingsModal) settingsModal.classList.add('settings--open');
    if (settingsOverlay) settingsOverlay.classList.add('settings-overlay--visible');
}

function closeSettings() {
    if (settingsModal) settingsModal.classList.remove('settings--open');
    if (settingsOverlay) settingsOverlay.classList.remove('settings-overlay--visible');
}
