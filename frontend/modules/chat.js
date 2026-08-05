// ==========================================
// Chat Module
// ==========================================

let chatContainer = null;
let welcomeScreen = null;

// We'll use the global marked library loaded via CDN
function renderMarkdown(text) {
    if (typeof marked !== 'undefined') {
        try {
            marked.setOptions({
                breaks: true,
                gfm: true
            });
            return marked.parse(text);
        } catch (e) {
            console.warn('Markdown parse failed, using plain text:', e);
        }
    }
    // Fallback: escape HTML and convert newlines
    return escapeHtml(text).replace(/\n/g, '<br>');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Initialize chat module
 */
export function initChat() {
    chatContainer = document.getElementById('chatContainer');
    welcomeScreen = document.getElementById('welcomeScreen');
}

/**
 * Remove welcome screen
 */
export function removeWelcomeScreen() {
    if (welcomeScreen && welcomeScreen.parentNode) {
        welcomeScreen.style.opacity = '0';
        setTimeout(() => {
            if (welcomeScreen && welcomeScreen.parentNode) {
                welcomeScreen.remove();
            }
        }, 200);
    }
}

/**
 * Add a message to the chat
 */
export function addMessage(text, sender) {
    if (!text || !chatContainer) return null;
    removeWelcomeScreen();
    removeTypingIndicator();

    const row = document.createElement('div');
    row.className = `msg msg--${sender}`;

    if (sender === 'user') {
        // User messages: avatar + plain text
        row.innerHTML = `
            <div class="msg__avatar msg__avatar--user">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            </div>
            <div class="msg__content">
                <div class="msg__sender">You</div>
                <div class="msg__text">${escapeHtml(text)}</div>
            </div>
        `;
    } else {
        // Assistant messages: avatar + markdown rendered
        row.innerHTML = `
            <div class="msg__avatar msg__avatar--assistant">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a2 2 0 0 1 2 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 0 1 7 7h1a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1h-1.27a7 7 0 0 1-12.46 0H6a1 1 0 0 1-1-1v-3a1 1 0 0 1 1-1h1a7 7 0 0 1 7-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 0 1 2-2z"/><circle cx="9" cy="15" r="1" fill="currentColor"/><circle cx="15" cy="15" r="1" fill="currentColor"/></svg>
            </div>
            <div class="msg__content">
                <div class="msg__sender">Assistant</div>
                <div class="msg__text msg__text--markdown">${renderMarkdown(text)}</div>
            </div>
        `;
    }

    chatContainer.appendChild(row);
    scrollToBottom();
    return row;
}

/**
 * Show typing/status indicator
 */
export function showTypingIndicator(status = 'Thinking') {
    removeWelcomeScreen();
    removeTypingIndicator();

    const row = document.createElement('div');
    row.className = 'msg msg--assistant';
    row.id = 'typingIndicator';

    row.innerHTML = `
        <div class="msg__avatar msg__avatar--assistant">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a2 2 0 0 1 2 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 0 1 7 7h1a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1h-1.27a7 7 0 0 1-12.46 0H6a1 1 0 0 1-1-1v-3a1 1 0 0 1 1-1h1a7 7 0 0 1 7-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 0 1 2-2z"/><circle cx="9" cy="15" r="1" fill="currentColor"/><circle cx="15" cy="15" r="1" fill="currentColor"/></svg>
        </div>
        <div class="msg__content">
            <div class="msg__sender">Assistant</div>
            <div class="typing">
                <div class="typing__dots">
                    <span></span><span></span><span></span>
                </div>
                <div class="typing__status" id="typingStatus">${status}</div>
            </div>
        </div>
    `;

    chatContainer.appendChild(row);
    scrollToBottom();
}

/**
 * Update typing status text
 */
export function updateStatus(status) {
    const el = document.getElementById('typingStatus');
    if (el) el.textContent = status;
}

/**
 * Remove typing indicator
 */
export function removeTypingIndicator() {
    const el = document.getElementById('typingIndicator');
    if (el) el.remove();
}

/**
 * Scroll chat to bottom
 */
export function scrollToBottom() {
    if (chatContainer) {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
}

/**
 * Clear all messages
 */
export function clearChat() {
    if (!chatContainer) return;
    chatContainer.innerHTML = '';
}
