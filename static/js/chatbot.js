let chatHistory = [];

document.addEventListener('DOMContentLoaded', function() {
    initializeChatbot();
});

function initializeChatbot() {
    const sendButton = document.getElementById('send-button');
    const userInput = document.getElementById('user-input');
    
    if (!sendButton || !userInput) return;
    
    sendButton.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            sendMessage();
        }
    });
    
    addBotMessage('Sveiki! Es esmu e-veikala asistents. Kā varu palīdzēt?');
}

async function sendMessage() {
    const userInput = document.getElementById('user-input');
    const message = userInput.value.trim();
    
    if (!message) return;
    
    addUserMessage(message);
    userInput.value = '';
    showTypingIndicator();
    
    chatHistory.push({role: 'user', content: message});
    
    try {
        const response = await fetch('/chatbot', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message: message, history: chatHistory})
        });
        
        hideTypingIndicator();
        
        if (!response.ok) throw new Error('HTTP kļūda');
        
        const data = await response.json();
        
        if (data.response) {
            addBotMessage(data.response);
            chatHistory.push({role: 'assistant', content: data.response});
            if (chatHistory.length > 20) chatHistory = chatHistory.slice(-20);
        } else {
            addBotMessage('Kļūda: ' + (data.error || 'Nav atbildes'));
        }
    } catch (error) {
        hideTypingIndicator();
        addBotMessage('Savienojuma kļūda ar serveri.');
    }
}

function addUserMessage(message) {
    const chatMessages = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.className = 'message user-message';
    div.innerHTML = '<div class="message-content">' + message + '</div>';
    chatMessages.appendChild(div);
    scrollToBottom();
}

function addBotMessage(message) {
    const chatMessages = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.className = 'message bot-message';
    div.innerHTML = '<div class="message-content">' + message + '</div>';
    chatMessages.appendChild(div);
    scrollToBottom();
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.id = 'typing-indicator';
    div.className = 'message bot-message typing-indicator';
    div.innerHTML = '<div class="message-content"><span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span></div>';
    chatMessages.appendChild(div);
    scrollToBottom();
}

function hideTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) indicator.remove();
}

function scrollToBottom() {
    const chatMessages = document.getElementById('chat-messages');
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function clearChat() {
    document.getElementById('chat-messages').innerHTML = '';
    chatHistory = [];
    addBotMessage('Čata vēsture notīrīta.');
}

function toggleChat() {
    const container = document.getElementById('chat-container');
    if (container) {
        container.classList.toggle('hidden');
        container.classList.toggle('visible');
    }
}

window.sendMessage = sendMessage;
window.clearChat = clearChat;
window.toggleChat = toggleChat;
