// Chat functionality for MindBridge AI Chatbot

// Chat functionality for MindBridge AI Chatbot

// API_URL and userToken are already declared in dashboard.js
// so we do not re-declare them here to avoid SyntaxError collisions.

// Chat elements
const chatForm = document.getElementById('chatForm');
const chatInput = document.getElementById('chatInput');
const chatMessages = document.getElementById('chatMessages');

// Chat form submission
if (chatForm) {
    chatForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        const message = chatInput.value.trim();
        if (!message) return;

        // Add user message to UI
        addMessageToUI('user', message);
        chatInput.value = '';

        try {
            const response = await fetch(`${API_URL}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${userToken}`
                },
                body: JSON.stringify({ message })
            });

            if (response.ok) {
                const data = await response.json();
                addMessageToUI('bot', data.response);

                if (data.safetyWarning) {
                    addMessageToUI('bot', data.safetyWarning.message, true);
                }
            } else {
                addMessageToUI('bot', "I'm having trouble connecting right now. Please try again later.");
            }
        } catch (error) {
            console.error('Chat error:', error);
            addMessageToUI('bot', "I'm sorry, I'm experiencing some technical difficulties. Please try again.");
        }
    });
}

function addMessageToUI(sender, content, isWarning = false) {
    if (!chatMessages) return;

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message ${isWarning ? 'warning-message' : ''}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = sender === 'bot' ? 'AI' : 'Me';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = `<p>${content.replace(/\n/g, '<br>')}</p>`;

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function loadChatHistory() {
    try {
        const response = await fetch(`${API_URL}/chat/history`, {
            headers: {
                'Authorization': `Bearer ${userToken}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            if (data.messages && data.messages.length > 0) {
                chatMessages.innerHTML = '';
                data.messages.forEach(msg => {
                    addMessageToUI(msg.sender === 'user' ? 'user' : 'bot', msg.content);
                });
            }
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Initialize chat
document.addEventListener('DOMContentLoaded', function () {
    if (chatMessages) {
        loadChatHistory();
    }
});
