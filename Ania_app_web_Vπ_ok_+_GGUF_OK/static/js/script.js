// static/js/script.js

$(document).ready(function() {
    // Variables globales
    let currentMood = 'amigable';
    let messageCount = 0;
    
    // Inicializar
    updateSystemStatus();
    setInterval(updateUptime, 1000);
    
    // Enviar mensaje al presionar Enter
    $('#user-input').keypress(function(e) {
        if (e.which === 13) { // Enter key
            sendMessage();
        }
    });
    
    // Enviar mensaje al hacer clic en el botón
    $('#send-button').click(sendMessage);
    
    // Limpiar chat
    $('#clear-chat').click(function() {
        if (confirm('¿Estás seguro de que quieres limpiar el historial del chat?')) {
            $('#messages-container').empty();
            // Agregar mensaje de bienvenida
            $('#messages-container').html(`
                <div class="welcome-message">
                    <div class="message bot-message">
                        <div class="message-avatar">
                            <img src="/static/images/ania_avatar_friendly.png" alt="Ania">
                        </div>
                        <div class="message-content">
                            <div class="message-text">
                                ¡Hola! Soy <strong>Ania</strong>, tu asistente virtual. 😊<br>
                                El chat ha sido limpiado. ¿En qué puedo ayudarte ahora?
                            </div>
                            <div class="message-time">Ahora</div>
                        </div>
                    </div>
                    <div class="system-notice">
                        <i class="fas fa-lightbulb"></i> Prueba comandos como <code>/ayuda</code>, <code>/chiste</code> o <code>/modo divertido</code>
                    </div>
                </div>
            `);
            scrollToBottom();
        }
    });
    
    // Cambiar modo
    $('.mode-btn').click(function() {
        const mode = $(this).data('mode');
        changeMode(mode);
    });
    
    // Botones de comandos rápidos
    $('.cmd-btn').click(function() {
        const command = $(this).data('cmd');
        $('#user-input').val(command);
        sendMessage();
    });
    
    // Cambiar tema (claro/oscuro)
    $('#toggle-theme').click(function() {
        $('body').toggleClass('dark-theme');
        const icon = $(this).find('i');
        if ($('body').hasClass('dark-theme')) {
            icon.removeClass('fa-moon').addClass('fa-sun');
            $(this).attr('title', 'Cambiar a tema claro');
        } else {
            icon.removeClass('fa-sun').addClass('fa-moon');
            $(this).attr('title', 'Cambiar a tema oscuro');
        }
    });
    
    // Función para enviar mensaje
    function sendMessage() {
        const userInput = $('#user-input').val().trim();
        if (!userInput) return;
        
        // Mostrar mensaje del usuario
        addMessage(userInput, 'user');
        $('#user-input').val('');
        
        // Enviar al servidor
        $.ajax({
            url: '/chat',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({ message: userInput }),
            success: function(response) {
                // Actualizar avatar y modo según respuesta
                if (response.avatar) {
                    updateAvatar(response.avatar);
                }
                if (response.mood) {
                    updateMood(response.mood);
                }
                
                // Mostrar respuesta del bot
                addMessage(response.response, 'bot');
                
                // Actualizar contador
                messageCount += 2;
                $('#messages-count').text(messageCount);
            },
            error: function() {
                addMessage('Lo siento, hubo un error al procesar tu mensaje. 😕', 'bot');
            }
        });
    }
    
    // Añadir mensaje al chat
    function addMessage(text, sender) {
        const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const messageClass = sender === 'user' ? 'user-message' : 'bot-message';
        const avatarSrc = sender === 'bot' ? 
            `/static/images/${$('#profile-avatar').attr('src').split('/').pop()}` : 
            'https://ui-avatars.com/api/?name=Usuario&background=4a6de5&color=fff&size=40';
        
        const messageHtml = `
            <div class="message ${messageClass}">
                <div class="message-avatar">
                    <img src="${avatarSrc}" alt="${sender === 'bot' ? 'Ania' : 'Usuario'}">
                </div>
                <div class="message-content">
                    <div class="message-text">${formatMessage(text)}</div>
                    <div class="message-time">${time}</div>
                </div>
            </div>
        `;
        
        $('#messages-container').append(messageHtml);
        scrollToBottom();
    }
    
    // Formatear mensaje (detección de enlaces, comandos, etc.)
    function formatMessage(text) {
        // Convertir saltos de línea
        text = text.replace(/\n/g, '<br>');
        
        // Resaltar comandos
        text = text.replace(/\/([a-záéíóúñ]+)/gi, '<code>/$1</code>');
        
        // Detectar URLs simples
        text = text.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank">$1</a>');
        
        return text;
    }
    
    // Cambiar modo del bot
    function changeMode(mode) {
        // Actualizar botones
        $('.mode-btn').removeClass('active');
        $(`.mode-btn[data-mode="${mode}"]`).addClass('active');
        
        // Enviar comando
        $('#user-input').val(`/modo ${mode}`);
        sendMessage();
        
        // Actualizar interfaz
        currentMood = mode;
        updateMood(mode);
    }
    
    // Actualizar estado del ánimo
    function updateMood(mood) {
        currentMood = mood;
        
        // Actualizar texto
        let moodText = '😊 Amigable';
        if (mood === 'profesional') moodText = '💼 Profesional';
        if (mood === 'divertido') moodText = '🎉 Divertido';
        
        $('#mood-indicator').text(moodText);
        $('#current-mode').text(mood.charAt(0).toUpperCase() + mood.slice(1));
        
        // Cambiar clase CSS del body
        $('body')
            .removeClass('modo-amigable modo-profesional modo-divertido')
            .addClass(`modo-${mood}`);
    }
    
    // Actualizar avatar
    function updateAvatar(avatarFile) {
        const avatarPath = `/static/images/${avatarFile}`;
        $('#header-avatar, #profile-avatar').attr('src', avatarPath);
    }
    
    // Actualizar estado del sistema
    function updateSystemStatus() {
        $.get('/api/status', function(data) {
            $('#intents-count').text(data.intents_loaded);
            $('#bot-name').text(data.name);
            updateMood(data.mood);
            updateAvatar(data.avatar);
            
            // Configurar fondo
            $('.main-chat-area').css('background', 
                `linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%), 
                 url(/static/images/${data.background || 'chat_background_dark.png'})`
            );
        });
    }
    
    // Actualizar tiempo activo
    function updateUptime() {
        $.get('/api/status', function(data) {
            const seconds = data.uptime;
            const hours = Math.floor(seconds / 3600);
            const minutes = Math.floor((seconds % 3600) / 60);
            const secs = seconds % 60;
            
            let uptimeText = 'Tiempo activo: ';
            if (hours > 0) uptimeText += `${hours}h `;
            if (minutes > 0) uptimeText += `${minutes}m `;
            uptimeText += `${secs}s`;
            
            $('#uptime').text(uptimeText);
        });
    }
    
    // Desplazar al final del chat
    function scrollToBottom() {
        const container = $('#messages-container');
        container.scrollTop(container[0].scrollHeight);
    }
    
    // Inicializar con un mensaje de bienvenida
    setTimeout(() => {
        updateSystemStatus();
    }, 500);
});