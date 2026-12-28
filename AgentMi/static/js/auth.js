// Funciones globales
window.showNotification = function(message, type = 'success') {
    const container = document.getElementById('notification-container');
    if (!container) return;
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <i class="fas ${type === 'success' ? 'fa-check-circle' : type === 'error' ? 'fa-exclamation-circle' : 'fa-exclamation-triangle'}"></i>
        <span>${escapeHtml(message)}</span>
        <button class="notification-close">&times;</button>
    `;
    
    container.appendChild(notification);
    
    const closeBtn = notification.querySelector('.notification-close');
    closeBtn.addEventListener('click', () => notification.remove());
    
    setTimeout(() => {
        if (notification.parentNode) notification.remove();
    }, 5000);
};

window.showLoading = function(show) {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        if (show) {
            overlay.classList.add('active');
            // Animar barra de progreso
            const progressBar = document.querySelector('.progress-bar');
            if (progressBar) {
                let width = 0;
                const interval = setInterval(() => {
                    if (width >= 100) clearInterval(interval);
                    else {
                        width += 10;
                        progressBar.style.width = width + '%';
                    }
                }, 100);
            }
        } else {
            overlay.classList.remove('active');
        }
    }
};

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Verificar sesión al cargar
document.addEventListener('DOMContentLoaded', async () => {
    const currentPage = window.location.pathname;
    
    if (!currentPage.includes('login') && !currentPage.includes('register') && currentPage !== '/') {
        try {
            const response = await fetch('/api/check-session');
            if (!response.ok) {
                window.location.href = '/login';
            }
        } catch (error) {
            window.location.href = '/login';
        }
    }
});

// Logout
document.addEventListener('DOMContentLoaded', () => {
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', async () => {
            showLoading(true);
            try {
                await fetch('/api/logout', { method: 'POST' });
                window.location.href = '/';
            } catch (error) {
                showNotification('Error al cerrar sesión', 'error');
            } finally {
                showLoading(false);
            }
        });
    }
});

// Toggle menu (hamburguesa)
document.addEventListener('DOMContentLoaded', () => {
    const menuToggle = document.getElementById('menu-toggle');
    const sidebar = document.getElementById('sidebar');
    
    if (menuToggle && sidebar) {
        menuToggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
    }
});