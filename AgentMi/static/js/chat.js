class ChatSystem {
    constructor() {
        this.isOpen = false;
        this.messages = [];
        this.knowledgeBase = [];
        this.init();
        this.loadKnowledgeBase();
    }
    
    init() {
        this.initElements();
        this.initEvents();
        this.loadMessages();
    }
    
    initElements() {
        this.chatButton = document.getElementById('chat-button');
        this.chatWindow = document.getElementById('chat-window');
        this.chatInput = document.querySelector('.chat-input');
        this.chatSend = document.querySelector('.chat-send');
        this.chatClose = document.querySelector('.chat-close');
        this.messagesContainer = document.getElementById('chat-messages');
    }
    
    initEvents() {
        if (this.chatButton) {
            this.chatButton.addEventListener('click', () => this.toggleChat());
        }
        if (this.chatClose) {
            this.chatClose.addEventListener('click', () => this.toggleChat());
        }
        if (this.chatSend) {
            this.chatSend.addEventListener('click', () => this.sendMessage());
        }
        if (this.chatInput) {
            this.chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') this.sendMessage();
            });
        }
    }
    
    async loadKnowledgeBase() {
        try {
            // Cargar conocimiento desde la API
            const response = await fetch('/api/chat/knowledge');
            const data = await response.json();
            if (data.knowledge) {
                this.knowledgeBase = data.knowledge;
            }
        } catch (error) {
            console.error('Error loading knowledge base:', error);
            // Conocimiento por defecto
            this.knowledgeBase = [
                { keywords: ['hola', 'buenas', 'saludo'], response: '¡Hola! Soy el asistente de seguridad. ¿En qué puedo ayudarte?' },
                { keywords: ['plan seguridad', 'plan de seguridad', 'plan si'], response: 'El Plan de Seguridad Informática es el documento básico que establece los procedimientos y medidas para proteger la información. Debe incluir: alcance, caracterización del sistema, análisis de riesgos, políticas, responsabilidades, medidas y procedimientos, y anexos.' },
                { keywords: ['decreto 360', 'decreto ley 360', 'ley 360'], response: 'El Decreto Ley 360/2019 regula la Seguridad de las Tecnologías de la Información y la Comunicación y la defensa del ciberespacio nacional en Cuba.' },
                { keywords: ['resolucion 128', 'resolución 128', 'res 128'], response: 'La Resolución 128/2019 del MINCOM establece el Reglamento de Seguridad de las Tecnologías de la Información y la Comunicación, definiendo funciones de Director, RSI, Administrador de Red y usuarios.' },
                { keywords: ['administrador red', 'admin red', 'administrador de red'], response: 'El Administrador de Red garantiza la aplicación de mecanismos de seguridad, informa a los usuarios, y activa mecanismos de respuesta ante incidentes (Art.6 Res.128/2019).' },
                { keywords: ['responsable si', 'rsi', 'responsable seguridad'], response: 'El Responsable de Seguridad Informática identifica requerimientos, participa en el diseño del sistema de seguridad, aplica medidas y controla su cumplimiento (Art.7 Res.128/2019).' },
                { keywords: ['virus', 'malware', 'antivirus'], response: 'Para protegerte de virus: mantén el antivirus actualizado, no abras archivos sospechosos, y reporta cualquier anomalía al administrador de red.' },
                { keywords: ['respaldo', 'salvas', 'backup', 'copia seguridad'], response: 'Las salvas de información deben realizarse diariamente en el servidor, verificarse su integridad, y almacenarse en ubicación diferente a los equipos originales.' },
                { keywords: ['incidente', 'reporte incidente'], response: 'Ante un incidente de seguridad, infórmalo inmediatamente al RSI y al administrador de red, y completa el Reporte de Incidentes disponible en Modelos de Documentos.' },
                { keywords: ['contraseña', 'password', 'clave'], response: 'Las contraseñas deben tener mínimo 8 caracteres alfanuméricos, combinar mayúsculas, minúsculas y símbolos, y cambiarse cada 30-60 días (Art.30 Res.128/2019).' },
                { keywords: ['auditoria', 'inspección', 'control'], response: 'Las inspecciones de seguridad se realizan con o sin aviso previo para identificar violaciones y vulnerabilidades (Art.53 Res.128/2019).' }
            ];
        }
    }
    
    toggleChat() {
        this.isOpen = !this.isOpen;
        if (this.isOpen) {
            this.chatWindow.classList.add('open');
            this.chatInput.focus();
        } else {
            this.chatWindow.classList.remove('open');
        }
    }
    
    async sendMessage() {
        const message = this.chatInput.value.trim();
        if (!message) return;
        
        this.addMessage(message, 'user');
        this.chatInput.value = '';
        
        this.showTyping();
        
        try {
            // Buscar en conocimiento local primero
            let response = this.searchKnowledgeBase(message);
            
            if (!response) {
                // Si no hay respuesta local, consultar API
                const apiResponse = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message })
                });
                const data = await apiResponse.json();
                response = data.response;
            }
            
            this.hideTyping();
            this.addMessage(response, 'bot');
        } catch (error) {
            this.hideTyping();
            this.addMessage('Error de conexión. Intenta más tarde.', 'bot');
        }
    }
    
    searchKnowledgeBase(message) {
        const messageLower = message.toLowerCase();
        let bestMatch = null;
        let bestScore = 0;
        
        for (const item of this.knowledgeBase) {
            let score = 0;
            const keywords = Array.isArray(item.keywords) ? item.keywords : [item.keywords];
            
            for (const keyword of keywords) {
                if (messageLower.includes(keyword.toLowerCase())) {
                    score += keyword.length;
                }
            }
            
            if (score > bestScore && score > 0) {
                bestScore = score;
                bestMatch = item;
            }
        }
        
        if (bestMatch) {
            return bestMatch.response;
        }
        return null;
    }
    
    addMessage(text, sender) {
        const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        if (sender === 'bot') {
            messageDiv.innerHTML = `
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-bubble">
                    <div class="message-header">
                        <span class="sender">SECURITY_AI</span>
                        <span class="time">${time}</span>
                    </div>
                    <div class="message-text">${this.formatMessage(text)}</div>
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="message-bubble">
                    <div class="message-header">
                        <span class="sender">${this.escapeHtml(window.currentUsername || 'TÚ')}</span>
                        <span class="time">${time}</span>
                    </div>
                    <div class="message-text">${this.escapeHtml(text)}</div>
                </div>
            `;
        }
        
        this.messagesContainer.appendChild(messageDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        this.saveMessages();
    }
    
    formatMessage(text) {
        let formatted = this.escapeHtml(text);
        formatted = formatted.replace(/\n/g, '<br>');
        const keywords = ['decreto', 'ley', 'resolución', 'plan', 'seguridad', 'virus', 'contraseña', 'incidente', 'respaldo', 'auditoria'];
        keywords.forEach(keyword => {
            const regex = new RegExp(`(${keyword})`, 'gi');
            formatted = formatted.replace(regex, '<span style="color: #00ff41; font-weight: bold;">$1</span>');
        });
        return formatted;
    }
    
    showTyping() {
        const typingDiv = document.createElement('div');
        typingDiv.id = 'typing-indicator';
        typingDiv.className = 'message bot';
        typingDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-robot"></i>
            </div>
            <div class="message-bubble">
                <div class="message-text">
                    <span class="typing-dots">● ● ●</span>
                </div>
            </div>
        `;
        this.messagesContainer.appendChild(typingDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }
    
    hideTyping() {
        const typing = document.getElementById('typing-indicator');
        if (typing) typing.remove();
    }
    
    saveMessages() {
        const messages = [];
        document.querySelectorAll('.message').forEach(msg => {
            const sender = msg.classList.contains('user') ? 'user' : 'bot';
            const text = msg.querySelector('.message-text')?.innerText || '';
            messages.push({ sender, text, timestamp: Date.now() });
        });
        localStorage.setItem('chat_messages', JSON.stringify(messages.slice(-50)));
    }
    
    loadMessages() {
        const saved = localStorage.getItem('chat_messages');
        if (saved) {
            try {
                const messages = JSON.parse(saved);
                // Limpiar mensajes de bienvenida si hay guardados
                if (messages.length > 0 && this.messagesContainer.children.length > 0) {
                    this.messagesContainer.innerHTML = '';
                }
                messages.forEach(msg => {
                    if (msg.sender === 'user') {
                        this.addMessage(msg.text, 'user');
                    } else {
                        this.addMessage(msg.text, 'bot');
                    }
                });
            } catch(e) {}
        }
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Inicializar chat
document.addEventListener('DOMContentLoaded', () => {
    if (!window.location.pathname.includes('login') && 
        !window.location.pathname.includes('register') && 
        window.location.pathname !== '/') {
        fetch('/api/check-session')
            .then(res => res.json())
            .then(data => {
                if (data.authenticated) {
                    window.currentUsername = data.user?.fullname?.split(' ')[0] || 'Usuario';
                    window.chatSystem = new ChatSystem();
                }
            })
            .catch(() => {});
    }
});