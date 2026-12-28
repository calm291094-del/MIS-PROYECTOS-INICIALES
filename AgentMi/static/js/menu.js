class MenuSystem {
    constructor() {
        this.isOpen = false;
        this.init();
    }
    
    async init() {
        await this.loadMenu();
        this.initEvents();
    }
    
    async loadMenu() {
        try {
            const response = await fetch('/api/menu');
            if (!response.ok) return;
            
            const menu = await response.json();
            this.renderMenu(menu);
        } catch (error) {
            console.error('Error loading menu:', error);
        }
    }
    
    renderMenu(menu) {
        const container = document.getElementById('sidebar-menu');
        if (!container) return;
        
        container.innerHTML = menu.map(item => {
            if (item.submenu) {
                return `
                    <div class="menu-item has-submenu" data-menu="${item.title}">
                        <div>
                            <i class="fas fa-${item.icon}"></i>
                            <span>${item.title}</span>
                        </div>
                        <i class="fas fa-chevron-down submenu-icon"></i>
                    </div>
                    <div class="submenu" data-submenu="${item.title}">
                        ${item.submenu.map(sub => `
                            <div class="submenu-item" data-link="${sub.link}">
                                <i class="fas fa-${sub.icon || 'file'}"></i>
                                <span>${sub.title}</span>
                            </div>
                        `).join('')}
                    </div>
                `;
            } else {
                return `
                    <div class="menu-item" data-link="${item.link}">
                        <div>
                            <i class="fas fa-${item.icon}"></i>
                            <span>${item.title}</span>
                        </div>
                    </div>
                `;
            }
        }).join('');
        
        // Eventos de submenú
        document.querySelectorAll('.menu-item.has-submenu').forEach(item => {
            item.addEventListener('click', (e) => {
                e.stopPropagation();
                const menuTitle = item.dataset.menu;
                const submenu = document.querySelector(`.submenu[data-submenu="${menuTitle}"]`);
                submenu.classList.toggle('open');
                const icon = item.querySelector('.submenu-icon');
                if (icon) {
                    icon.style.transform = submenu.classList.contains('open') ? 'rotate(180deg)' : '';
                }
            });
        });
        
        // Eventos de navegación
        document.querySelectorAll('.menu-item[data-link]').forEach(item => {
            item.addEventListener('click', () => {
                this.navigateTo(item.dataset.link);
                this.closeSidebar();
            });
        });
        
        document.querySelectorAll('.submenu-item').forEach(item => {
            item.addEventListener('click', () => {
                this.navigateTo(item.dataset.link);
                this.closeSidebar();
            });
        });
    }
    
    navigateTo(link) {
        showLoading(true);
        setTimeout(() => {
            window.location.href = link;
        }, 300);
    }
    
    closeSidebar() {
        const sidebar = document.getElementById('sidebar');
        if (sidebar) {
            sidebar.classList.remove('open');
        }
    }
}

// Inicializar menú
document.addEventListener('DOMContentLoaded', () => {
    if (!window.location.pathname.includes('login') && 
        !window.location.pathname.includes('register') && 
        window.location.pathname !== '/') {
        new MenuSystem();
    }
});