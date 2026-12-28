class AdminPanel {
    constructor() {
        this.init();
    }
    
    async init() {
        await this.checkAdmin();
        this.loadUsers();
        this.loadTraces();
        this.loadStats();
        this.initEvents();
    }
    
    async checkAdmin() {
        try {
            const response = await fetch('/api/menu');
            const menu = await response.json();
            const hasAdmin = menu.some(item => item.title === 'Administración');
            if (!hasAdmin) {
                window.location.href = '/dashboard';
            }
        } catch (error) {
            window.location.href = '/dashboard';
        }
    }
    
    async loadUsers() {
        try {
            const response = await fetch('/api/admin/users');
            if (!response.ok) throw new Error();
            const users = await response.json();
            this.renderUsers(users);
        } catch (error) {
            notify.error('Error al cargar usuarios');
        }
    }
    
    renderUsers(users) {
        const container = document.getElementById('users-table');
        if (!container) return;
        
        container.innerHTML = users.map(user => `
            <tr>
                <td>${this.escapeHtml(user.fullname)}</td>
                <td><span style="color: #00ff41;">${this.escapeHtml(user.username)}</span></td>
                <td>${this.escapeHtml(user.email)}</td>
                <td><span class="${user.role === 'admin' ? 'badge-admin' : 'badge-user'}">${user.role === 'admin' ? 'ADMIN' : 'USER'}</span></td>
                <td>
                    <input type="checkbox" class="permission-checkbox" 
                        data-username="${user.username}"
                        data-permission="programas"
                        ${user.permissions?.programas ? 'checked' : ''}
                        ${user.role === 'admin' ? 'disabled' : ''}>
                </td>
                <td>
                    <input type="checkbox" class="permission-checkbox" 
                        data-username="${user.username}"
                        data-permission="documentos"
                        ${user.permissions?.documentos ? 'checked' : ''}
                        ${user.role === 'admin' ? 'disabled' : ''}>
                </td>
                <td>
                    ${user.role !== 'admin' ? `
                        <button class="delete-user" data-username="${user.username}">
                            <i class="fas fa-trash-alt"></i>
                        </button>
                    ` : '-'}
                </td>
            </tr>
        `).join('');
        
        // Eventos de permisos
        document.querySelectorAll('.permission-checkbox').forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                this.updatePermission(
                    checkbox.dataset.username,
                    checkbox.dataset.permission,
                    checkbox.checked
                );
            });
        });
        
        // Eventos de eliminar
        document.querySelectorAll('.delete-user').forEach(btn => {
            btn.addEventListener('click', () => {
                this.deleteUser(btn.dataset.username);
            });
        });
    }
    
    async updatePermission(username, permission, value) {
        try {
            const response = await fetch(`/api/admin/users/${username}/permissions`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ [permission]: value })
            });
            
            if (response.ok) {
                notify.success(`Permiso de ${permission} actualizado`);
            } else {
                const data = await response.json();
                notify.error(data.error || 'Error al actualizar');
            }
        } catch (error) {
            notify.error('Error de conexión');
        }
    }
    
    async deleteUser(username) {
        if (!confirm(`¿Eliminar usuario ${username}?`)) return;
        
        try {
            const response = await fetch(`/api/admin/users/${username}`, {
                method: 'DELETE'
            });
            
            if (response.ok) {
                notify.success('Usuario eliminado');
                this.loadUsers();
            } else {
                const data = await response.json();
                notify.error(data.error || 'Error al eliminar');
            }
        } catch (error) {
            notify.error('Error de conexión');
        }
    }
    
    async loadTraces() {
        try {
            const response = await fetch('/api/admin/traces');
            if (!response.ok) throw new Error();
            const traces = await response.json();
            this.renderTraces(traces);
        } catch (error) {
            console.error('Error loading traces');
        }
    }
    
    renderTraces(traces) {
        const container = document.getElementById('traces-table');
        if (!container) return;
        
        container.innerHTML = traces.map(trace => `
            <tr>
                <td>${new Date(trace.timestamp).toLocaleString()}</td>
                <td><span style="color: #00ff41;">${this.escapeHtml(trace.username)}</span></td>
                <td>${this.escapeHtml(trace.action)}</td>
                <td>${this.escapeHtml(trace.page)}</td>
                <td>${this.escapeHtml(trace.details || '-')}</td>
            </tr>
        `).join('');
    }
    
    async loadStats() {
        try {
            const response = await fetch('/api/admin/stats');
            if (!response.ok) throw new Error();
            const stats = await response.json();
            this.renderStats(stats);
        } catch (error) {
            console.error('Error loading stats');
        }
    }
    
    renderStats(stats) {
        const container = document.getElementById('stats-content');
        if (!container) return;
        
        const today = new Date().toISOString().split('T')[0];
        const dailyCount = stats.daily?.[today] || 0;
        
        container.innerHTML = `
            <div class="stats-grid">
                <div class="stat-card">
                    <i class="fas fa-eye"></i>
                    <h3>${stats.total || 0}</h3>
                    <p>VISITAS TOTALES</p>
                </div>
                <div class="stat-card">
                    <i class="fas fa-calendar-day"></i>
                    <h3>${dailyCount}</h3>
                    <p>VISITAS HOY</p>
                </div>
                <div class="stat-card">
                    <i class="fas fa-chart-line"></i>
                    <h3>${Object.keys(stats.pages || {}).length}</h3>
                    <p>PÁGINAS VISTAS</p>
                </div>
            </div>
            <div class="stats-detail">
                <h4><i class="fas fa-chart-simple"></i> PÁGINAS MÁS VISITADAS</h4>
                <ul>
                    ${Object.entries(stats.pages || {})
                        .sort((a, b) => b[1] - a[1])
                        .slice(0, 10)
                        .map(([page, count]) => `<li><span class="page-name">${this.escapeHtml(page)}</span> <span class="page-count">${count} visitas</span></li>`)
                        .join('')}
                </ul>
            </div>
        `;
    }
    
    initEvents() {
        const refreshUsers = document.getElementById('refresh-users');
        if (refreshUsers) refreshUsers.addEventListener('click', () => this.loadUsers());
        
        const refreshTraces = document.getElementById('refresh-traces');
        if (refreshTraces) refreshTraces.addEventListener('click', () => this.loadTraces());
        
        const refreshStats = document.getElementById('refresh-stats');
        if (refreshStats) refreshStats.addEventListener('click', () => this.loadStats());
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Inicializar admin
document.addEventListener('DOMContentLoaded', () => {
    if (window.location.pathname.includes('/admin')) {
        new AdminPanel();
    }
});