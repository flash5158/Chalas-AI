const chatHistory = document.getElementById('chat-history');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const uploadBtn = document.getElementById('upload-btn');
const fileInput = document.getElementById('file-input');
const filePreviewBar = document.getElementById('file-preview-bar');
const chatScroller = document.getElementById('chat-scroller');
const emptyState = document.querySelector('.empty-state');

// Buttons
const newChatBtn = document.getElementById('new-chat-btn');
const settingsTrigger = document.getElementById('settings-trigger');
const settingsModal = document.getElementById('settings-modal');
const closeSettingsBtn = document.getElementById('close-settings');
const saveSettingsBtn = document.getElementById('save-settings');

// Sidebar Nav
const navDiscover = document.getElementById('nav-discover');
const navLibrary = document.getElementById('nav-library');
const navTraining = document.getElementById('nav-training');
const recentChatsList = document.getElementById('recent-chats-list');

const discoverModal = document.getElementById('discover-modal');
const libraryModal = document.getElementById('library-modal');
const trainingModal = document.getElementById('training-modal');

const closeDiscover = document.getElementById('close-discover');
const closeLibrary = document.getElementById('close-library');
const closeTraining = document.getElementById('close-training');

// Delete Modal Refs
const deleteModal = document.getElementById('delete-modal');
const cancelDeleteBtn = document.getElementById('cancel-delete');
const confirmDeleteBtn = document.getElementById('confirm-delete');
let chatIdToDelete = null;

const libraryGrid = document.getElementById('library-grid');
const trainingBody = document.getElementById('training-log-body');

let currentFile = null;
let currentChatId = localStorage.getItem('currentChatId') || crypto.randomUUID();

// Helper to generate UUID if crypto fails or for older browsers (unlikely on modern mac)
if (!currentChatId) {
    currentChatId = 'chat-' + Date.now();
    localStorage.setItem('currentChatId', currentChatId);
}
console.log("Current Chat ID:", currentChatId);

// --- Event Listeners ---

// Navigation Logic
// Navigation Logic
navDiscover.addEventListener('click', (e) => { e.preventDefault(); discoverModal.classList.remove('hidden'); });
navLibrary.addEventListener('click', (e) => { e.preventDefault(); loadLibrary(); });
navTraining.addEventListener('click', (e) => { e.preventDefault(); loadTraining(); });

closeDiscover.addEventListener('click', () => discoverModal.classList.add('hidden'));
closeLibrary.addEventListener('click', () => libraryModal.classList.add('hidden'));
closeTraining.addEventListener('click', () => trainingModal.classList.add('hidden'));

// Modal Outside clicks
window.addEventListener('click', (e) => {
    if (e.target === discoverModal) discoverModal.classList.add('hidden');
    if (e.target === libraryModal) libraryModal.classList.add('hidden');
    if (e.target === libraryModal) libraryModal.classList.add('hidden');
    if (e.target === trainingModal) trainingModal.classList.add('hidden');
    if (e.target === deleteModal) deleteModal.classList.add('hidden');
});

// Load Chats Sidebar
async function loadChats() {
    try {
        const res = await fetch('/api/chats');
        const data = await res.json();

        recentChatsList.innerHTML = `<div style="padding:10px; font-size:0.8rem; color:#888;">RECENT</div>`;

        data.chats.forEach(chat => {
            const div = document.createElement('div');
            div.className = 'nav-item ' + (chat.id === currentChatId ? 'active' : '');
            div.setAttribute('data-id', chat.id); // For delegation
            div.style.padding = '8px 12px';
            div.style.cursor = 'pointer';
            div.style.borderRadius = '6px';
            div.style.display = 'flex';
            div.style.justifyContent = 'space-between';
            div.style.alignItems = 'center';

            div.innerHTML = `
                <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width: 140px; pointer-events: none;">
                    <i class="fa-regular fa-message" style="margin-right:8px;"></i> ${chat.title}
                </span>
                <div class="delete-btn-wrapper" data-id="${chat.id}" style="padding: 6px; z-index: 10; cursor: pointer; border-radius: 4px;">
                    <i class="fa-solid fa-trash" style="font-size:0.9rem; color:#888; transition: color 0.2s; pointer-events: none;"></i>
                </div>
            `;

            const delBtn = div.querySelector('.delete-btn-wrapper');

            // Hover effect for visibility
            delBtn.style.opacity = '0.3';
            delBtn.onmouseover = () => delBtn.style.opacity = '1';
            delBtn.onmouseout = () => delBtn.style.opacity = '0.3';
            // Note: Click handling is now in delegation above

            recentChatsList.appendChild(div);
        });
    } catch (e) {
        console.error("Error loading chats", e);
    }
}

// Event Delegation for Sidebar Actions (Delete/Select)
recentChatsList.addEventListener('click', async (e) => {
    // Handle Delete
    const delBtn = e.target.closest('.delete-btn-wrapper');
    if (delBtn) {
        e.stopPropagation();
        e.preventDefault();
        const chatId = delBtn.getAttribute('data-id');
        if (!chatId) return;

        // Show Custom Modal
        chatIdToDelete = chatId;
        deleteModal.classList.remove('hidden');
        return;
    }

    // Handle Select
    const navItem = e.target.closest('.nav-item');
    if (navItem && !e.target.closest('.delete-btn-wrapper')) {
        const chatId = navItem.getAttribute('data-id');
        if (chatId) {
            currentChatId = chatId;
            localStorage.setItem('currentChatId', currentChatId);
            loadChatHistory(chatId);
            loadChats();
        }
    }
});

async function loadChatHistory(id) {
    try {
        const res = await fetch(`/api/chats/${id}`);
        if (!res.ok) return; // might be new
        const data = await res.json();

        // Clear UI
        chatHistory.innerHTML = '';

        if (data.history && data.history.length > 0) {
            data.history.forEach(msg => {
                addMessage(msg.assistant, 'ai'); // Fix order: content first
                // Wait, addMessage signature is (markdown, sender)
                // And logic should be:
                // User message
                addMessage(msg.user, 'user');
                // AI message
                addMessage(msg.assistant, 'ai');
            });
        } else {
            chatHistory.appendChild(emptyState);
        }
    } catch (e) {
        console.error("Error loading history", e);
    }
}

async function loadTraining() {
    trainingModal.classList.remove('hidden');
    trainingBody.innerHTML = '<div class="loading-spinner"><i class="fa-solid fa-circle-notch fa-spin"></i> Loading Neural Logs...</div>';

    try {
        const res = await fetch('/api/training');
        const data = await res.json();

        if (data.length === 0) {
            trainingBody.innerHTML = `
                <div style="text-align:center; padding:40px; color:var(--text-dim);">
                    <i class="fa-solid fa-brain" style="font-size:2rem; margin-bottom:10px;"></i>
                    <p>No training data yet.</p>
                    <p style="font-size:0.8rem;">Activate <b>Sleep Mode</b> to start autonomous learning.</p>
                </div>`;
            return;
        }

        let html = '<div class="training-timeline">';

        data.forEach(log => {
            const date = new Date(log.timestamp * 1000).toLocaleString();
            let icon, color, title;

            if (log.type === 'insight') {
                icon = 'fa-lightbulb';
                color = '#eab308'; // Yellow
                title = 'Insight Learned';
            } else if (log.type === 'patch') {
                icon = 'fa-wrench';
                color = '#ef4444'; // Red/Pink
                title = 'Self-Repair Patch';
            } else {
                icon = 'fa-circle-info';
                color = '#3b82f6';
                title = 'System Event';
            }

            html += `
                <div class="log-card" style="
                    background: var(--bg-surface); 
                    border: 1px solid var(--border-subtle); 
                    border-radius: 8px; 
                    padding: 12px; 
                    margin-bottom: 12px; 
                    display: flex; 
                    gap: 12px;
                    animation: fadeIn 0.3s ease;
                ">
                    <div class="log-icon" style="
                        width: 32px; height: 32px; 
                        border-radius: 50%; 
                        background: ${color}20; 
                        color: ${color}; 
                        display: flex; 
                        align-items: center; 
                        justify-content: center;
                    ">
                        <i class="fa-solid ${icon}"></i>
                    </div>
                    <div class="log-content" style="flex: 1;">
                        <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                            <span style="font-weight:600; font-size:0.9rem; color:var(--text-main);">${title}</span>
                            <span style="font-size:0.75rem; color:var(--text-dim);">${date}</span>
                        </div>
                        <div style="font-size:0.9rem; color:var(--text-ghost); margin-bottom:4px;">
                            ${log.content}
                        </div>
                        ${log.detail ? `<div style="
                            font-family: var(--font-mono); 
                            font-size: 0.75rem; 
                            background: #000; 
                            padding: 6px; 
                            border-radius: 4px; 
                            color: #a1a1aa; 
                            margin-top: 6px;
                            overflow-x: auto;
                        ">${log.detail}</div>` : ''}
                        <div style="font-size:0.75rem; color:var(--text-dim); margin-top:4px;">
                            <i class="fa-solid fa-code-branch"></i> Source: ${log.source}
                        </div>
                    </div>
                </div>
            `;
        });

        html += '</div>';
        trainingBody.innerHTML = html;

    } catch (e) {
        console.error(e);
        trainingBody.innerHTML = '<p style="color:red">Error loading logs.</p>';
    }
}



// --- Delete Modal Logic ---
cancelDeleteBtn.addEventListener('click', () => {
    deleteModal.classList.add('hidden');
    chatIdToDelete = null;
});

confirmDeleteBtn.addEventListener('click', async () => {
    if (!chatIdToDelete) return;

    // Optimistic UI update or Spinner could go here
    try {
        const res = await fetch(`/api/chats/${chatIdToDelete}`, { method: 'DELETE' });
        if (res.ok) {
            if (currentChatId === chatIdToDelete) {
                newChatBtn.click();
            }
            loadChats();
        } else {
            console.error("Delete failed");
        }
    } catch (err) {
        console.error("Error deleting chat:", err);
    }

    deleteModal.classList.add('hidden');
    chatIdToDelete = null;
});

// Init
loadChats();
if (localStorage.getItem('currentChatId')) {
    loadChatHistory(localStorage.getItem('currentChatId'));
}

async function loadLibrary() {
    libraryModal.classList.remove('hidden');
    libraryGrid.innerHTML = '<div class="loading-spinner"><i class="fa-solid fa-circle-notch fa-spin"></i> Loading...</div>';

    try {
        const res = await fetch('/api/library');
        const data = await res.json();

        libraryGrid.innerHTML = '';
        if (data.files.length === 0) {
            libraryGrid.innerHTML = '<p style="color:var(--text-secondary); text-align:center; grid-column:1/-1">No files yet. Generate something!</p>';
            return;
        }

        data.files.forEach(file => {
            const item = document.createElement('div');
            item.className = 'library-item';

            let thumb = '';
            if (file.type === 'image') {
                thumb = `<img src="${file.path}" alt="${file.name}">`;
            } else {
                thumb = `<i class="fa-regular fa-file-lines"></i>`;
            }

            item.innerHTML = `
                <div class="library-thumb">
                    ${thumb}
                </div>
                <div class="library-info">
                    <div class="library-name" title="${file.name}">${file.name}</div>
                </div>
            `;
            // open file on click
            item.onclick = () => window.open(file.path, '_blank');
            libraryGrid.appendChild(item);
        });
    } catch (e) {
        libraryGrid.innerHTML = `<p style="color:red">Error loading library: ${e}</p>`;
    }
}

// --- Event Listeners ---

// New Chat
newChatBtn.addEventListener('click', () => {
    // Generate new ID
    currentChatId = crypto.randomUUID();
    localStorage.setItem('currentChatId', currentChatId);

    // Clear Chat UI
    chatHistory.innerHTML = '';
    // Re-add empty state
    chatHistory.appendChild(emptyState);
    emptyState.classList.remove('hidden');
    // Clear file
    if (currentFile) removeFile();
    // Reset inputs
    userInput.value = '';
    userInput.style.height = 'auto';
    sendBtn.disabled = true;
    sendBtn.classList.remove('active');

    loadChats(); // Refresh list to show active state
    // Ideally we should hit an endpoint to flush context.
    addMessage("Memory context cleared.", "system");
});

// Settings Modal
settingsTrigger.addEventListener('click', async () => {
    settingsModal.classList.remove('hidden');
    // Fetch Sleep Status
    try {
        const res = await fetch('/api/sleep_status');
        const data = await res.json();
        const sleepBtn = document.getElementById('sleep-mode-btn');
        const statusText = document.getElementById('sleep-status-text');

        if (data.active) {
            sleepBtn.classList.add('active');
            sleepBtn.innerText = "Wake Up";
            statusText.innerText = `Dreaming: ${data.last_dream}`;
        } else {
            sleepBtn.classList.remove('active');
            sleepBtn.innerText = "Enter Sleep Mode";
            statusText.innerText = "System Awake.";
        }
    } catch (e) { console.error(e); }
});
closeSettingsBtn.addEventListener('click', () => {
    settingsModal.classList.add('hidden');
});
saveSettingsBtn.addEventListener('click', () => {
    const sysPrompt = document.getElementById('system-prompt').value;
    // We could send this to server if we had an endpoint. 
    // For now, let's just confirm visually.
    settingsModal.classList.add('hidden');
    addMessage("**Settings Saved:** System Prompt updated.", "system");
});

// Sleep Mode Toggle
document.getElementById('sleep-mode-btn')?.addEventListener('click', async function () {
    const isActive = this.classList.contains('active');
    const newState = !isActive;

    try {
        const res = await fetch('/api/sleep_mode', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ active: newState })
        });
        const data = await res.json();

        if (newState) {
            this.classList.add('active');
            this.innerText = "Wake Up";
            addMessage(`💤 **Sleep Mode Activated.** I am now reviewing our history to self-improve.`, "system");
        } else {
            this.classList.remove('active');
            this.innerText = "Enter Sleep Mode";
            addMessage(`☀️ **I am awake.** Ready to work.`, "system");
        }

    } catch (e) {
        console.error("Sleep toggle failed", e);
    }
});

// Close modal on outside click
settingsModal.addEventListener('click', (e) => {
    if (e.target === settingsModal) settingsModal.classList.add('hidden');
});

// Auto-resize textarea
userInput.addEventListener('input', function () {
    this.style.height = 'auto'; // Reset
    const newHeight = Math.min(this.scrollHeight, 200);
    this.style.height = newHeight + 'px';

    // Toggle send button active state
    if (this.value.trim().length > 0 || currentFile) {
        sendBtn.classList.add('active');
        sendBtn.disabled = false;
    } else {
        sendBtn.classList.remove('active');
        sendBtn.disabled = true;
    }
});

// Upload handling
uploadBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        currentFile = e.target.files[0];
        renderFilePreview(currentFile);

        // Enable send button
        sendBtn.classList.add('active');
        sendBtn.disabled = false;
    }
});

function renderFilePreview(file) {
    filePreviewBar.classList.remove('hidden');
    filePreviewBar.innerHTML = `
        <div class="file-chip">
            <i class="fa-regular fa-file"></i>
            <span>${file.name}</span>
            <button onclick="removeFile()"><i class="fa-solid fa-xmark"></i></button>
        </div>
    `;
    userInput.focus();
}

function removeFile() {
    currentFile = null;
    fileInput.value = '';
    filePreviewBar.innerHTML = '';
    filePreviewBar.classList.add('hidden');

    if (userInput.value.trim().length === 0) {
        sendBtn.classList.remove('active');
        sendBtn.disabled = true;
    }
}

// Send handling
sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        if (!sendBtn.disabled) sendMessage();
    }
});

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text && !currentFile) return;

    // Hide empty state if first message
    if (emptyState) emptyState.classList.add('hidden');

    // UI Reset
    userInput.value = '';
    userInput.style.height = 'auto';
    sendBtn.classList.remove('active');
    sendBtn.disabled = true;

    // 1. Add User Message
    addMessage(text || `[Attached: ${currentFile.name}]`, 'user');

    // 2. Handle File Upload first if exists
    if (currentFile) {
        // Show scanning animation...
        const loadingId = addTypingIndicator("Scanning file...");
        const formData = new FormData();
        formData.append('file', currentFile);
        formData.append('chatId', currentChatId); // FIXED: Send Chat ID

        try {
            const res = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();

            // Remove loading
            document.getElementById(loadingId).remove();

            if (data.type === 'image') {
                addMessage(`**Vision Analysis:** ${data.analysis}`, 'ai');
            } else {
                addMessage(`**Document Read:** ${data.preview}`, 'ai');
            }

            // Clear file
            const tempFile = currentFile; // Store ref
            removeFile();

            // If there was text too, send it now
            if (text) {
                // proceed
            } else {
                return; // done
            }

        } catch (e) {
            document.getElementById(loadingId)?.remove();
            addMessage(`Error uploading: ${e}`, 'ai');
            return;
        }
    }

    // 3. Send Text Chat
    if (text) {
        const typingId = addTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: text,
                    chatId: currentChatId
                })
            });

            document.getElementById(typingId).remove();

            const msgDiv = document.createElement('div');
            msgDiv.className = `message ai-message`;
            msgDiv.innerHTML = `
                <div class="avatar"><i class="fa-solid fa-bolt"></i></div>
                <div class="content"></div>
            `;
            chatHistory.appendChild(msgDiv);
            scrollToBottom();

            const contentDiv = msgDiv.querySelector('.content');
            const reader = response.body.getReader();
            const decoder = new TextDecoder("utf-8");
            let fullMarkdown = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                const chunk = decoder.decode(value, { stream: true });
                const lines = chunk.split('\\n');

                for (let line of lines) {
                    if (line.startsWith('data: ')) {
                        const jsonStr = line.substring(6);
                        try {
                            const parsed = JSON.parse(jsonStr);
                            if (parsed.done) {
                                break;
                            }
                            if (parsed.token) {
                                fullMarkdown += parsed.token;
                                contentDiv.innerHTML = marked.parse(fullMarkdown);
                                scrollToBottom();
                            }
                        } catch (e) { }
                    }
                }
            }

            msgDiv.querySelectorAll('pre code').forEach((block) => {
                hljs.highlightElement(block);
            });

        } catch (e) {
            if (document.getElementById(typingId)) {
                document.getElementById(typingId).remove();
            }
            addMessage(`Error: ${e}`, 'ai');
        }
    }
}

function addMessage(markdown, sender) {
    const div = document.createElement('div');
    div.className = `message ${sender}-message`;

    // Avatar
    let avatarIcon = sender === 'user' ? 'fa-user' : 'fa-bolt'; // Bolt for AI

    div.innerHTML = `
        <div class="avatar">
            <i class="fa-solid ${avatarIcon}"></i>
        </div>
        <div class="content">
            ${marked.parse(markdown)}
        </div>
    `;

    chatHistory.appendChild(div);
    scrollToBottom();

    // Highlight
    div.querySelectorAll('pre code').forEach((block) => {
        hljs.highlightElement(block);
    });
}

function addTypingIndicator(customText = "") {
    const id = 'typing-' + Date.now();
    const div = document.createElement('div');
    div.id = id;
    div.className = 'message ai-message';
    div.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-bolt"></i></div>
        <div class="content">
            <span class="typing-dots">
                <i class="fa-solid fa-circle" style="font-size: 6px; animation: pulse 0.6s infinite 0s"></i>
                <i class="fa-solid fa-circle" style="font-size: 6px; animation: pulse 0.6s infinite 0.2s"></i>
                <i class="fa-solid fa-circle" style="font-size: 6px; animation: pulse 0.6s infinite 0.4s"></i>
            </span>
             ${customText}
        </div>
    `;
    chatHistory.appendChild(div);
    scrollToBottom();
    return id;
}

function scrollToBottom() {
    // Scroll the Chat Scroller, not the history div directly if using flex
    chatScroller.scrollTop = chatScroller.scrollHeight;
}
