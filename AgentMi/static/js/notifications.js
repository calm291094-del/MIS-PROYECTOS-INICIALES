// Sistema de notificaciones mejorado
class NotificationManager {
    static success(message, duration = 5000) {
        this.show(message, 'success', duration);
    }
    
    static error(message, duration = 5000) {
        this.show(message, 'error', duration);
    }
    
    static warning(message, duration = 5000) {
        this.show(message, 'warning', duration);
    }
    
    static info(message, duration = 5000) {
        this.show(message, 'info', duration);
    }
    
    static show(message, type, duration) {
        const container = document.getElementById('notification-container');
        if (!container) return;
        
        const id = Date.now();
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.setAttribute('data-id', id);
        
        const icons = {
            success: 'fa-check-circle',
            error: 'fa-exclamation-circle',
            warning: 'fa-exclamation-triangle',
            info: 'fa-info-circle'
        };
        
        notification.innerHTML = `
            <i class="fas ${icons[type]}"></i>
            <span>${this.escapeHtml(message)}</span>
            <button class="notification-close">&times;</button>
        `;
        
        container.appendChild(notification);
        
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.addEventListener('click', () => notification.remove());
        
        setTimeout(() => {
            if (notification.parentNode) notification.remove();
        }, duration);
    }
    
    static escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Exponer globalmente
window.notify = NotificationManager;