const socket = io();
const chatBox = document.getElementById('chat-box');
const messageInput = document.getElementById('message');
const chatStatus = document.getElementById('chat-status');
const endChatBtn = document.getElementById('end-chat-btn');

socket.emit('join', {
    chat_id: chatId,
    role: role,
    sender_label: senderLabel
});

function sendMessage() {
    const message = messageInput.value.trim();
    if (message !== '') {
        socket.emit('message', {
            chat_id: chatId,
            message: message,
            sender_label: senderLabel
        });
        messageInput.value = '';
    }
}

socket.on('message', function(data) {
    const p = document.createElement('p');
    if (typeof data === 'string') {
        p.innerText = data;
    } else {
        p.innerHTML = '<strong>' + escapeHtml(data.sender_label) + ':</strong> ' + escapeHtml(data.message);
    }
    chatBox.appendChild(p);
    chatBox.scrollTop = chatBox.scrollHeight;
});

socket.on('end_chat', function(data) {
    const p = document.createElement('p');
    p.className = 'system-msg';
    p.innerText = data.message;
    chatBox.appendChild(p);
    messageInput.disabled = true;
    messageInput.placeholder = 'Chat has ended';
    if (endChatBtn) endChatBtn.disabled = true;
    chatStatus.innerText = 'Chat ended by admin.';
});

messageInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') sendMessage();
});

function endChat() {
    socket.emit('end_chat', { chat_id: chatId });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
}
