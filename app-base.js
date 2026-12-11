// Configuração da API (usa URL relativa para evitar problemas de CORS)
const API_BASE_URL = '/api';

/**
 * Retorna a data local no formato YYYY-MM-DD (sem converter para UTC).
 * Usar no lugar de new Date().toISOString().split('T')[0]
 */
function dataLocalISO(d) {
    const dt = d || new Date();
    const ano = dt.getFullYear();
    const mes = String(dt.getMonth() + 1).padStart(2, '0');
    const dia = String(dt.getDate()).padStart(2, '0');
    return `${ano}-${mes}-${dia}`;
}

// Utilitários gerais
document.addEventListener('DOMContentLoaded', function() {
    console.log('Sistema TEC.BAG inicializado');
    initializeApp();
});

function initializeApp() {
    // Configurar funcionalidades básicas
    setupMobileMenu();
    setupSidebarToggle();
    setupSidebarExpandButton();
    setupUserMenu();
    setupNotifications();
    setupCurrentDate();
    setupKeyboardShortcuts();
    
    // Funcionalidades avançadas do menu
    setupAdvancedNavigation();
    setupNavSectionToggle();
    setupMenuSearch();
    highlightCurrentPage(); // Marcar página atual como ativa
    
    // Aguardar a sidebar estar completamente carregada antes de setup dos favoritos
    const sidebar = document.querySelector('.sidebar');
    if (sidebar) {
        // Usar MutationObserver ou timeout para garantir que tudo foi renderizado
        requestAnimationFrame(() => {
            setTimeout(() => {
                setupFavorites();
                setupContextMenu();
            }, 200);
        });
    } else {
        console.error('Sidebar não encontrada!');
    }

    function setupNotifications() {
        const button = document.getElementById('notifications-btn');
        const panel = document.getElementById('notifications-panel');
        const list = document.getElementById('notifications-list');
        const count = document.getElementById('notifications-count');
        const readAllButton = document.getElementById('notifications-read-all');
        if (!button || !panel || !list || !count) return;

        const loadNotifications = async () => {
            try {
                const response = await apiRequest('/notifications');
                count.textContent = response.unread_count > 99 ? '99+' : response.unread_count;
                count.hidden = response.unread_count === 0;
                list.replaceChildren();

                if (!response.notifications.length) {
                    const empty = document.createElement('div');
                    empty.className = 'notifications-empty';
                    empty.textContent = 'Nenhuma notificação';
                    list.appendChild(empty);
                    return;
                }

                response.notifications.forEach(notification => {
                    const link = document.createElement('a');
                    link.className = `notification-item${notification.read ? '' : ' unread'}`;
                    link.href = notification.url;

                    const title = document.createElement('strong');
                    title.textContent = notification.title;
                    const message = document.createElement('span');
                    message.textContent = notification.message;
                    const date = document.createElement('small');
                    date.textContent = notification.created_at
                        ? new Date(notification.created_at).toLocaleString('pt-BR')
                        : '';

                    link.append(title, message, date);
                    link.addEventListener('click', async event => {
                        if (notification.read) return;
                        event.preventDefault();
                        try {
                            await apiRequest(`/notifications/${notification.id}/read`, { method: 'PUT' });
                            window.location.assign(notification.url);
                        } catch (error) {
                            console.error('Erro ao marcar notificação como lida:', error);
                        }
                    });
                    list.appendChild(link);
                });
            } catch (error) {
                console.error('Erro ao carregar notificações:', error);
                list.replaceChildren();
                const errorMessage = document.createElement('div');
                errorMessage.className = 'notifications-empty';
                errorMessage.textContent = 'Não foi possível carregar as notificações';
                list.appendChild(errorMessage);
            }
        };

        button.addEventListener('click', () => {
            const isOpen = !panel.hidden;
            panel.hidden = isOpen;
            button.setAttribute('aria-expanded', String(!isOpen));
            if (!isOpen) loadNotifications();
        });

        readAllButton?.addEventListener('click', async () => {
            try {
                await apiRequest('/notifications/read-all', { method: 'PUT' });
                await loadNotifications();
            } catch (error) {
                console.error('Erro ao marcar notificações como lidas:', error);
            }
        });

        document.addEventListener('click', event => {
            if (!panel.hidden && !event.target.closest('.notifications-menu')) {
                panel.hidden = true;
                button.setAttribute('aria-expanded', 'false');
            }
        });

        loadNotifications();
        window.setInterval(loadNotifications, 30000);
    }
    
    setupMenuAnimations();
    setupRealtimeIndicators();
    normalizeSidebarForViewport();
    logTabletDetection();
    
    // Debug: verificar cliques em todos os links
    document.addEventListener('click', function(e) {
        if (e.target.tagName === 'A' || e.target.closest('a')) {
            const link = e.target.tagName === 'A' ? e.target : e.target.closest('a');
            console.log('Clique em link detectado:', link.href);
        }
    });
    
    console.log('Sistema inicializado com sucesso!');
}

function normalizeSidebarForViewport() {
    const sidebar = document.querySelector('.sidebar');
    if (!sidebar) return;

    if (window.innerWidth <= 768) {
        sidebar.classList.remove('collapsed');
        document.body.classList.remove('sidebar-collapsed');
        localStorage.setItem('sidebar-collapsed', 'false');
    }
}

function logTabletDetection() {
    const widthMatch = window.matchMedia('(min-width: 768px) and (max-width: 1024px)').matches;
    const uaMatch = /iPad|Android(?!.*Mobile)|Tablet|Silk|Kindle|PlayBook|Nexus 7|Nexus 10/i.test(navigator.userAgent);
    const isTablet = widthMatch || uaMatch;

    console.log('Deteccao de tablet:', {
        isTablet,
        widthMatch,
        uaMatch,
        width: window.innerWidth,
        height: window.innerHeight,
        userAgent: navigator.userAgent
    });
}

// Mobile menu
function setupMobileMenu() {
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const sidebarOverlay = document.getElementById('sidebar-overlay');
    const sidebar = document.querySelector('.sidebar');
    
    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', function() {
            // No mobile e tablets pequenos: toggle active class
            if (window.innerWidth <= 768) {
                sidebar.classList.remove('collapsed');
                document.body.classList.remove('sidebar-collapsed');
                localStorage.setItem('sidebar-collapsed', 'false');
                sidebar.classList.toggle('active');
                sidebarOverlay.classList.toggle('active');
            }
            // Em tablets médios (768-1024): toggle collapsed
            else if (window.innerWidth <= 1024) {
                sidebar.classList.toggle('collapsed');
                document.body.classList.toggle('sidebar-collapsed');

                // Atualizar ícone do toggle principal se existir
                const sidebarToggle = document.getElementById('sidebar-toggle');
                const icon = sidebarToggle?.querySelector('i');
                if (icon) {
                    if (sidebar.classList.contains('collapsed')) {
                        icon.className = 'fas fa-angle-double-right';
                        if (sidebarToggle) sidebarToggle.title = 'Expandir Menu';
                    } else {
                        icon.className = 'fas fa-angle-double-left';
                        if (sidebarToggle) sidebarToggle.title = 'Recolher Menu';
                    }
                }
                
                // Salvar estado no localStorage
                localStorage.setItem('sidebar-collapsed', sidebar.classList.contains('collapsed'));
            }
            // No desktop: expandir sidebar se estiver collapsed
            else {
                if (sidebar.classList.contains('collapsed')) {
                    sidebar.classList.remove('collapsed');
                    document.body.classList.remove('sidebar-collapsed');
                    
                    // Atualizar ícone do toggle principal se existir
                    const sidebarToggle = document.getElementById('sidebar-toggle');
                    const icon = sidebarToggle?.querySelector('i');
                    if (icon) {
                        icon.className = 'fas fa-angle-double-left';
                        if (sidebarToggle) sidebarToggle.title = 'Recolher Menu';
                    }
                    
                    // Salvar estado no localStorage
                    localStorage.setItem('sidebar-collapsed', 'false');
                }
            }
        });
    }
    
    if (sidebarOverlay) {
        sidebarOverlay.addEventListener('click', function() {
            sidebar.classList.remove('active');
            sidebarOverlay.classList.remove('active');
        });
    }

    window.addEventListener('resize', function() {
        if (window.innerWidth <= 768) {
            normalizeSidebarForViewport();
        }
    });
    
    // Fechar sidebar ao clicar em links no mobile
    if (window.innerWidth <= 768) {
        const navLinks = sidebar.querySelectorAll('.nav-item a');
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                sidebar.classList.remove('active');
                sidebarOverlay.classList.remove('active');
            });
        });
    }
}

// Sidebar toggle
function setupSidebarToggle() {
    const sidebarToggle = document.getElementById('sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    
    console.log('Setup sidebar toggle - Sidebar:', sidebar, 'Toggle:', sidebarToggle);
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            console.log('Toggle clicado - Estado atual:', sidebar.classList.contains('collapsed'));
            
            sidebar.classList.toggle('collapsed');
            
            // Atualizar classe no body para fallback CSS
            if (sidebar.classList.contains('collapsed')) {
                document.body.classList.add('sidebar-collapsed');
            } else {
                document.body.classList.remove('sidebar-collapsed');
            }
            
            // Atualizar ícone do toggle
            const icon = sidebarToggle.querySelector('i');
            if (icon) {
                if (sidebar.classList.contains('collapsed')) {
                    icon.className = 'fas fa-angle-double-right';
                    sidebarToggle.title = 'Expandir Menu';
                    console.log('Sidebar colapsado');
                } else {
                    icon.className = 'fas fa-angle-double-left';
                    sidebarToggle.title = 'Recolher Menu';
                    console.log('Sidebar expandido');
                }
            }
            
            // Salvar estado no localStorage
            localStorage.setItem('sidebar-collapsed', sidebar.classList.contains('collapsed'));
            
            // Trigger resize event para gráficos
            setTimeout(() => window.dispatchEvent(new Event('resize')), 300);
        });
    }
    
    // Restaurar estado do sidebar
    const isCollapsed = localStorage.getItem('sidebar-collapsed');
    console.log('Estado salvo no localStorage:', isCollapsed);
    
    if (isCollapsed === 'true' && sidebar) {
        sidebar.classList.add('collapsed');
        document.body.classList.add('sidebar-collapsed');
        const icon = sidebarToggle?.querySelector('i');
        if (icon) {
            icon.className = 'fas fa-angle-double-right';
            if (sidebarToggle) sidebarToggle.title = 'Expandir Menu';
        }
        console.log('Sidebar restaurado como colapsado');
    } else if (sidebar) {
        // Garantir que não está colapsado
        sidebar.classList.remove('collapsed');
        document.body.classList.remove('sidebar-collapsed');
        const icon = sidebarToggle?.querySelector('i');
        if (icon) {
            icon.className = 'fas fa-angle-double-left';
            if (sidebarToggle) sidebarToggle.title = 'Recolher Menu';
        }
        console.log('Sidebar restaurado como expandido');
    }
    
    // Funções globais para debug
    window.expandSidebar = function() {
        if (sidebar) {
            sidebar.classList.remove('collapsed');
            const icon = sidebarToggle?.querySelector('i');
            if (icon) {
                icon.className = 'fas fa-angle-double-left';
                if (sidebarToggle) sidebarToggle.title = 'Recolher Menu';
            }
            localStorage.setItem('sidebar-collapsed', 'false');
            console.log('Sidebar forçado para expandir');
        }
    };
    
    window.collapseSidebar = function() {
        if (sidebar) {
            sidebar.classList.add('collapsed');
            const icon = sidebarToggle?.querySelector('i');
            if (icon) {
                icon.className = 'fas fa-angle-double-right';
                if (sidebarToggle) sidebarToggle.title = 'Expandir Menu';
            }
            localStorage.setItem('sidebar-collapsed', 'true');
            console.log('Sidebar forçado para colapsar');
        }
    };
}

// Botão flutuante para expandir sidebar
function setupSidebarExpandButton() {
    const expandBtn = document.getElementById('sidebar-expand-btn');
    const sidebar = document.querySelector('.sidebar');
    
    if (expandBtn && sidebar) {
        expandBtn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            // Expandir sidebar
            sidebar.classList.remove('collapsed');
            document.body.classList.remove('sidebar-collapsed');
            
            // Atualizar ícone do toggle principal
            const sidebarToggle = document.getElementById('sidebar-toggle');
            const icon = sidebarToggle?.querySelector('i');
            if (icon) {
                icon.className = 'fas fa-angle-double-left';
                if (sidebarToggle) sidebarToggle.title = 'Recolher Menu';
            }
            
            // Salvar estado no localStorage
            localStorage.setItem('sidebar-collapsed', 'false');
            
            // Trigger resize event para gráficos
            setTimeout(() => window.dispatchEvent(new Event('resize')), 300);
            
            console.log('Sidebar expandido pelo botão flutuante');
        });
    }
}

// User menu dropdown
function setupUserMenu() {
    const userMenuBtn = document.getElementById('user-menu-btn');
    const userDropdown = document.getElementById('user-dropdown');
    
    if (userMenuBtn && userDropdown) {
        userMenuBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            userDropdown.classList.toggle('active');
            userMenuBtn.classList.toggle('active');
        });
        
        // Fechar dropdown ao clicar fora
        document.addEventListener('click', function() {
            userDropdown.classList.remove('active');
            userMenuBtn.classList.remove('active');
        });
        
        // Evitar fechar ao clicar no dropdown
        userDropdown.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }
}

// Keyboard shortcuts
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl+N para nova leitura
        if (e.ctrlKey && e.key === 'n') {
            e.preventDefault();
            if (typeof openLeituraModal === 'function') {
                openLeituraModal();
            } else {
                window.location.href = '/leituras';
            }
        }
        
        // Ctrl+M para nova máquina
        if (e.ctrlKey && e.key === 'm') {
            e.preventDefault();
            if (typeof openMaquinaModal === 'function') {
                openMaquinaModal();
            }
        }
        
        // Ctrl+K para busca no menu
        if (e.ctrlKey && e.key === 'k') {
            e.preventDefault();
            focusMenuSearch();
        }
        
        // Ctrl+B para toggle sidebar
        if (e.ctrlKey && e.key === 'b') {
            e.preventDefault();
            const sidebar = document.querySelector('.sidebar');
            const toggle = document.getElementById('sidebar-toggle');
            if (sidebar && toggle) {
                toggle.click();
            }
        }
        
        // Setas para navegação no menu
        if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
            const activeElement = document.activeElement;
            if (activeElement && activeElement.closest('.sidebar')) {
                e.preventDefault();
                navigateMenu(e.key === 'ArrowUp' ? 'up' : 'down');
            }
        }
        
        // Enter para ativar item do menu
        if (e.key === 'Enter') {
            const activeElement = document.activeElement;
            if (activeElement && activeElement.classList.contains('nav-item-link')) {
                activeElement.click();
            }
        }
        
        // Escape para fechar modais
        if (e.key === 'Escape') {
            // Fechar busca do menu
            const searchInput = document.getElementById('menu-search');
            if (searchInput && document.activeElement === searchInput) {
                searchInput.blur();
                clearMenuSearch();
                return;
            }
            
            // Fechar user dropdown
            const userDropdown = document.getElementById('user-dropdown');
            if (userDropdown && userDropdown.classList.contains('active')) {
                userDropdown.classList.remove('active');
                document.getElementById('user-menu-btn').classList.remove('active');
            }
            
            // Fechar sidebar mobile
            const sidebar = document.querySelector('.sidebar');
            const overlay = document.getElementById('sidebar-overlay');
            if (sidebar && sidebar.classList.contains('active')) {
                sidebar.classList.remove('active');
                overlay.classList.remove('active');
            }
        }
    });
}

// Data atual
function setupCurrentDate() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = dataLocalISO();
    
    dateInputs.forEach(input => {
        if (!input.value) {
            input.value = today;
        }
    });
}

function setCurrentDate() {
    setupCurrentDate();
}

// Função para fullscreen
function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen();
    } else {
        if (document.exitFullscreen) {
            document.exitFullscreen();
        }
    }
}

// Função para exportar dados
function exportData() {
    const currentPage = window.location.pathname.split('/').pop() || 'dashboard';
    
    // Criar um menu de opções de exportação
    const exportOptions = [
        { type: 'excel', label: 'Excel (.xlsx)', icon: 'fas fa-file-excel' },
        { type: 'pdf', label: 'PDF', icon: 'fas fa-file-pdf' },
        { type: 'csv', label: 'CSV', icon: 'fas fa-file-csv' }
    ];
    
    // Simular exportação (implementar conforme necessário)
    console.log(`Exportando dados da página: ${currentPage}`);
    
    // Aqui você pode implementar a lógica de exportação específica
    showNotification('Exportação iniciada!', 'info');
}

// Função para mostrar notificações
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'times-circle' : 'info-circle'}"></i>
            <span>${message}</span>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Animar entrada
    setTimeout(() => notification.classList.add('show'), 10);
    
    // Remover após 3 segundos
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Utilitários de API
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const config = {
        headers: {
            'Content-Type': 'application/json',
        },
        ...options
    };
    
    try {
        const response = await fetch(url, config);
        
        // Se retornar 401, redirecionar para login
        if (response.status === 401) {
            console.warn('Sessão expirada (401). Redirecionando para login...');
            window.location.href = '/login';
            throw new Error('Sessão expirada');
        }
        
        // Se a resposta for 204 (No Content), não há JSON para parsear
        if (response.status === 204) {
            return { success: true };
        }
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Erro na requisição');
        }
        
        return data;
    } catch (error) {
        console.error('Erro na API:', error);
        throw error;
    }
}

// Funções de notificação
function showNotification(message, type = 'success') {
    // Implementar sistema de notificações se necessário
    console.log(`${type.toUpperCase()}: ${message}`);
}

function showError(message) {
    showNotification(message, 'error');
}

function showSuccess(message) {
    showNotification(message, 'success');
}

// ===== FUNCIONALIDADES AVANÇADAS DO MENU =====

// Setup da navegação avançada
function setupAdvancedNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach((item, index) => {
        const link = item.querySelector('a');
        if (link) {
            // Adicionar classe para navegação por teclado
            link.classList.add('nav-item-link');
            link.setAttribute('tabindex', '0');
            
            // Adicionar eventos de hover melhorados
            item.addEventListener('mouseenter', function() {
                if (!item.classList.contains('active')) {
                    item.classList.add('nav-hover');
                }
            });
            
            item.addEventListener('mouseleave', function() {
                item.classList.remove('nav-hover');
            });
            
            // Garantir que o link seja clicável
            link.addEventListener('click', function(e) {
                // Permitir navegação normal dos links
                console.log('Link clicado:', this.href);
                // Forçar navegação se necessário
                if (this.href && this.href !== window.location.href) {
                    window.location.href = this.href;
                }
            });
        }
    });
}

function setupNavSectionToggle() {
    const sectionParents = document.querySelectorAll('.nav-item.nav-section-parent');

    sectionParents.forEach(parent => {
        parent.classList.add('toggleable-section');
        const sectionKey = parent.textContent.trim().toLowerCase().replace(/\s+/g, '-');
        parent.dataset.sectionKey = sectionKey;
        parent.setAttribute('role', 'button');
        parent.setAttribute('tabindex', '0');
        parent.setAttribute('aria-expanded', 'true');
        parent.title = 'Clique para recolher/expandir';

        parent.addEventListener('click', () => toggleNavSection(parent));
        parent.addEventListener('keydown', event => {
            if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault();
                toggleNavSection(parent);
            }
        });

        const storedState = localStorage.getItem(`nav-section-${sectionKey}`);
        if (storedState === 'collapsed') {
            collapseNavSection(parent, false);
        }
    });
}

function toggleNavSection(parent) {
    if (parent.classList.contains('collapsed')) {
        expandNavSection(parent, true);
    } else {
        collapseNavSection(parent, true);
    }
}

function collapseNavSection(parent, saveState = true) {
    parent.classList.add('collapsed');
    parent.setAttribute('aria-expanded', 'false');

    let sibling = parent.nextElementSibling;
    while (sibling && !sibling.classList.contains('nav-section-parent')) {
        sibling.style.display = 'none';
        sibling = sibling.nextElementSibling;
    }

    const sectionKey = parent.dataset.sectionKey;
    if (saveState && sectionKey) {
        localStorage.setItem(`nav-section-${sectionKey}`, 'collapsed');
    }
}

function expandNavSection(parent, saveState = true) {
    parent.classList.remove('collapsed');
    parent.setAttribute('aria-expanded', 'true');

    let sibling = parent.nextElementSibling;
    while (sibling && !sibling.classList.contains('nav-section-parent')) {
        sibling.style.display = '';
        sibling = sibling.nextElementSibling;
    }

    const sectionKey = parent.dataset.sectionKey;
    if (saveState && sectionKey) {
        localStorage.setItem(`nav-section-${sectionKey}`, 'expanded');
    }
}

// Marcar a página atual como ativa
function highlightCurrentPage() {
    const currentPath = window.location.pathname;
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        const link = item.querySelector('a');
        if (link) {
            const href = link.getAttribute('href');
            
            // Verificar se o link corresponde à página atual
            if (href === currentPath || 
                (href && currentPath.startsWith(href + '/') && href !== '/') ||
                (href === '/' && currentPath === '/')) {
                
                // Adicionar classe active ao nav-item
                item.classList.add('active');
                
                // Também adicionar ao link
                link.classList.add('active');
                
                console.log('Página ativa marcada:', href);
            } else {
                // Remover classes se não for a página atual
                item.classList.remove('active');
                link.classList.remove('active');
            }
        }
    });
    
    // Marcar também nos favoritos
    updateFavoriteHighlight();
}

// Atualizar destaque nos favoritos
function updateFavoriteHighlight() {
    const currentPath = window.location.pathname;
    const favoriteItems = document.querySelectorAll('.favorite-item');
    
    favoriteItems.forEach(item => {
        const link = item.querySelector('a');
        if (link) {
            const href = link.getAttribute('href');
            
            if (href === currentPath || 
                (href && currentPath.startsWith(href + '/') && href !== '/')) {
                item.classList.add('active');
            } else {
                item.classList.remove('active');
            }
        }
    });
}

// Setup da busca no menu
function setupMenuSearch() {
    // Criar elemento de busca
    const sidebar = document.querySelector('.sidebar');
    const quickAccess = sidebar?.querySelector('.quick-access');
    
    if (quickAccess) {
        const searchContainer = document.createElement('div');
        searchContainer.className = 'menu-search-container';
        searchContainer.innerHTML = `
            <div class="menu-search">
                <i class="fas fa-search search-icon"></i>
                <input type="text" 
                       id="menu-search" 
                       placeholder="Buscar menu... (Ctrl+K)"
                       autocomplete="off">
                <button class="search-clear" id="search-clear" style="display: none;">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="search-results" id="search-results" style="display: none;"></div>
        `;
        
        // Inserir após o quick-access
        quickAccess.parentNode.insertBefore(searchContainer, quickAccess.nextSibling);
        
        // Setup dos eventos de busca
        const searchInput = document.getElementById('menu-search');
        const searchClear = document.getElementById('search-clear');
        const searchResults = document.getElementById('search-results');
        
        searchInput.addEventListener('input', function(e) {
            const query = e.target.value.toLowerCase().trim();
            
            if (query.length > 0) {
                searchClear.style.display = 'flex';
                performMenuSearch(query);
            } else {
                clearMenuSearch();
            }
        });
        
        searchClear.addEventListener('click', clearMenuSearch);
        
        // Focus no search com animação
        searchInput.addEventListener('focus', function() {
            searchContainer.classList.add('focused');
        });
        
        searchInput.addEventListener('blur', function() {
            setTimeout(() => {
                searchContainer.classList.remove('focused');
            }, 200);
        });
    }
}

// Realizar busca no menu
function performMenuSearch(query) {
    const navItems = document.querySelectorAll('.nav-item');
    const searchResults = document.getElementById('search-results');
    const results = [];
    
    navItems.forEach(item => {
        const link = item.querySelector('a');
        const text = link ? link.textContent.toLowerCase() : '';
        const tooltip = item.getAttribute('data-tooltip') || '';
        
        if (text.includes(query) || tooltip.toLowerCase().includes(query)) {
            results.push({
                element: item,
                text: link.textContent.trim(),
                tooltip: tooltip,
                href: link.href
            });
        }
    });
    
    if (results.length > 0) {
        searchResults.innerHTML = results.map(result => `
            <div class="search-result-item" data-href="${result.href}">
                <div class="result-text">${highlightText(result.text, query)}</div>
                <div class="result-tooltip">${result.tooltip}</div>
            </div>
        `).join('');
        
        searchResults.style.display = 'block';
        
        // Adicionar eventos de clique nos resultados
        searchResults.querySelectorAll('.search-result-item').forEach(item => {
            item.addEventListener('click', function() {
                window.location.href = this.getAttribute('data-href');
            });
        });
    } else {
        searchResults.innerHTML = '<div class="no-results">Nenhum resultado encontrado</div>';
        searchResults.style.display = 'block';
    }
    
    // Filtrar menu principal
    filterMainMenu(query);
}

// Filtrar menu principal
function filterMainMenu(query) {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        const link = item.querySelector('a');
        const text = link ? link.textContent.toLowerCase() : '';
        const tooltip = item.getAttribute('data-tooltip') || '';
        
        if (query === '' || text.includes(query) || tooltip.toLowerCase().includes(query)) {
            item.style.display = '';
            item.classList.remove('search-hidden');
        } else {
            item.style.display = 'none';
            item.classList.add('search-hidden');
        }
    });
}

// Limpar busca
function clearMenuSearch() {
    const searchInput = document.getElementById('menu-search');
    const searchClear = document.getElementById('search-clear');
    const searchResults = document.getElementById('search-results');
    
    if (searchInput) searchInput.value = '';
    if (searchClear) searchClear.style.display = 'none';
    if (searchResults) searchResults.style.display = 'none';
    
    filterMainMenu('');
}

// Focar na busca
function focusMenuSearch() {
    const searchInput = document.getElementById('menu-search');
    if (searchInput) {
        searchInput.focus();
        searchInput.select();
    }
}

// Destacar texto na busca
function highlightText(text, query) {
    const regex = new RegExp(`(${query})`, 'gi');
    return text.replace(regex, '<mark>$1</mark>');
} 

// Navegação por teclado no menu
function navigateMenu(direction) {
    const visibleItems = Array.from(document.querySelectorAll('.nav-item:not(.search-hidden) .nav-item-link'));
    const currentIndex = visibleItems.findIndex(item => item === document.activeElement);
    
    let nextIndex;
    if (direction === 'up') {
        nextIndex = currentIndex > 0 ? currentIndex - 1 : visibleItems.length - 1;
    } else {
        nextIndex = currentIndex < visibleItems.length - 1 ? currentIndex + 1 : 0;
    }
    
    if (visibleItems[nextIndex]) {
        visibleItems[nextIndex].focus();
    }
}

// Setup dos favoritos
function setupFavorites() {
    const favorites = getFavorites();
    
    // Adicionar estrelas nos itens do menu (apenas se ainda não tiver)
    document.querySelectorAll('.nav-item').forEach(item => {
        const link = item.querySelector('a');
        if (link && !link.querySelector('.nav-favorite-btn')) {
            const href = link.getAttribute('href');
            const isFavorite = favorites.includes(href);
            const star = document.createElement('button');
            star.className = 'nav-favorite-btn';
            star.innerHTML = isFavorite ? 
                '<i class="fas fa-star"></i>' : 
                '<i class="far fa-star"></i>';
            star.title = isFavorite ? 'Remover dos favoritos' : 'Adicionar aos favoritos';
            
            // Adicionar classe ao nav-item se for favorito
            if (isFavorite) {
                item.classList.add('is-favorite');
            }
            
            star.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                toggleFavorite(href, star);
            });
            
            link.appendChild(star);
        }
    });
    
    // Criar seção de favoritos
    createFavoritesSection();
}

// Toggle favorito
function toggleFavorite(href, starButton) {
    let favorites = getFavorites();
    const icon = starButton.querySelector('i');
    const navItem = starButton.closest('.nav-item');
    
    if (favorites.includes(href)) {
        favorites = favorites.filter(fav => fav !== href);
        icon.className = 'far fa-star';
        starButton.title = 'Adicionar aos favoritos';
        // Remover classe de favorito
        if (navItem) {
            navItem.classList.remove('is-favorite');
        }
    } else {
        favorites.push(href);
        icon.className = 'fas fa-star';
        starButton.title = 'Remover dos favoritos';
        // Adicionar classe de favorito
        if (navItem) {
            navItem.classList.add('is-favorite');
        }
    }
    
    localStorage.setItem('menu-favorites', JSON.stringify(favorites));
    updateFavoritesSection();
}

// Obter favoritos
function getFavorites() {
    const stored = localStorage.getItem('menu-favorites');
    return stored ? JSON.parse(stored) : [];
}

// Criar seção de favoritos
function createFavoritesSection() {
    
    // Tentar por ID primeiro, depois por classe como fallback (apenas dentro da sidebar)
    let favoritesList = document.getElementById('favorites-list');
    
    if (!favoritesList) {
        const sidebar = document.querySelector('.sidebar');
        favoritesList = sidebar ? sidebar.querySelector('.favorites-list') : null;
        
        // Se encontrou pela classe, adicionar o ID
        if (favoritesList && !favoritesList.id) {
            favoritesList.id = 'favorites-list';
        }
    }

    if (favoritesList) {
        updateFavoritesSection();
    }
}

// Atualizar seção de favoritos
function updateFavoritesSection() {
    // Tentar por ID primeiro, depois por classe como fallback
    let favoritesList = document.getElementById('favorites-list');
    
    if (!favoritesList) {
        const sidebar = document.querySelector('.sidebar');
        favoritesList = sidebar ? sidebar.querySelector('.favorites-list') : null;
    }
    
    const favorites = getFavorites();
    
    if (!favoritesList) return;
    
    if (favorites.length === 0) {
        favoritesList.innerHTML = '<div class="no-favorites">Nenhum favorito adicionado</div>';
        return;
    }
    
    const navItems = document.querySelectorAll('.nav-item');
    const favoriteItems = [];
    const addedHrefs = new Set(); // Para evitar duplicatas
    
    favorites.forEach(href => {
        // Se já adicionamos este href, pular
        if (addedHrefs.has(href)) {
            return;
        }
        
        navItems.forEach(item => {
            // Se já encontramos este href, pular
            if (addedHrefs.has(href)) {
                return;
            }
            
            const link = item.querySelector('a');
            if (link && link.getAttribute('href') === href) {
                // Buscar ícone dentro do link (se existir), excluindo ícone do botão de favorito
                const navContent = link.querySelector('.nav-content');
                let icon = 'fas fa-star'; // ícone padrão
                
                if (navContent) {
                    // Se tem nav-content, pegar o ícone de dentro
                    const iconElement = navContent.querySelector('i');
                    if (iconElement) {
                        icon = iconElement.className;
                    }
                } else {
                    // Buscar ícone diretamente no link
                    const iconElement = link.querySelector('i:not(.fa-star)');
                    if (iconElement) {
                        icon = iconElement.className;
                    }
                }
                
                // Pegar apenas o texto do link, excluindo o botão de favorito
                const linkClone = link.cloneNode(true);
                const starButton = linkClone.querySelector('.nav-favorite-btn');
                if (starButton) {
                    starButton.remove();
                }
                const text = linkClone.textContent.trim();
                
                favoriteItems.push({ href, icon, text });
                addedHrefs.add(href); // Marcar como adicionado
            }
        });
    });
    
    favoritesList.innerHTML = favoriteItems.map(item => `
        <div class="favorite-item">
            <a href="${item.href}">
                <i class="${item.icon}"></i>
                <span>${item.text}</span>
            </a>
        </div>
    `).join('');
    
    // Atualizar destaque nos favoritos
    updateFavoriteHighlight();
}

// Menu contextual
function showContextMenu(e, navItem, favoriteItem = null) {
    // Remover menu contextual existente
    const existingMenu = document.querySelector('.nav-context-menu');
    if (existingMenu) {
        existingMenu.remove();
    }
    
    const link = favoriteItem ? favoriteItem.querySelector('a') : navItem.querySelector('a');
    const href = link.getAttribute('href');
    const isFavorite = getFavorites().includes(href);
    
    const contextMenu = document.createElement('div');
    contextMenu.className = 'nav-context-menu';

    // Adicionar opções ao menu contextual
    contextMenu.innerHTML = `
        <div class="context-item" data-action="open">
            <i class="fas fa-external-link-alt"></i>
            Abrir
        </div>
        <div class="context-item" data-action="new-tab">
            <i class="fas fa-plus"></i>
            Abrir em nova aba
        </div>
        <div class="context-divider"></div>
        <div class="context-item" data-action="favorite">
            <i class="fas ${isFavorite ? 'fa-star' : 'far fa-star'}"></i>
            ${isFavorite ? 'Remover dos favoritos' : 'Adicionar aos favoritos'}
        </div>
    `;
    
    // Posicionar menu
    contextMenu.style.left = e.pageX + 'px';
    contextMenu.style.top = e.pageY + 'px';
    
    document.body.appendChild(contextMenu);
    
    // Adicionar eventos
    contextMenu.addEventListener('click', function(e) {
        const action = e.target.closest('.context-item')?.getAttribute('data-action');
        
        switch (action) {
            case 'open':
                window.location.href = href;
                break;
            case 'new-tab':
                window.open(href, '_blank');
                break;
            case 'favorite':
                const starButton = navItem.querySelector('.nav-favorite-btn');
                toggleFavorite(href, starButton);
                break;
        }
        
        contextMenu.remove();
    });
    
    // Remover ao clicar fora
    setTimeout(() => {
        document.addEventListener('click', function handler() {
            contextMenu.remove();
            document.removeEventListener('click', handler);
        });
    }, 100);
}

// Setup do menu contextual
function setupContextMenu() {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        if (!item.hasAttribute('data-context-setup')) {
            item.setAttribute('data-context-setup', 'true');
            
            // Adicionar suporte a clique direito apenas
            item.addEventListener('contextmenu', function(e) {
                e.preventDefault();
                showContextMenu(e, this);
            });
        }
    });
}

// Setup dos indicadores em tempo real
function setupRealtimeIndicators() {
    // Adicionar indicadores de status
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        const link = item.querySelector('a');
        if (link && !item.querySelector('.status-indicator')) {
            const indicator = document.createElement('div');
            indicator.className = 'status-indicator';
            indicator.title = 'Status da página';
            
            // Simular status (implementar conforme necessário)
            if (Math.random() > 0.7) {
                indicator.classList.add('has-updates');
                indicator.title = 'Há atualizações disponíveis';
            }
            
            item.appendChild(indicator);
        }
    });
    
    // Atualizar indicadores periodicamente
    setInterval(updateRealtimeIndicators, 1800000); // A cada 30 minutos
}

// Atualizar indicadores em tempo real
function updateRealtimeIndicators() {
    const indicators = document.querySelectorAll('.status-indicator');
    
    indicators.forEach(indicator => {
        // Simular mudanças de status (implementar lógica real conforme necessário)
        if (Math.random() > 0.8) {
            indicator.classList.toggle('has-updates');
            indicator.title = indicator.classList.contains('has-updates') ? 
                'Há atualizações disponíveis' : 'Status da página';
        }
    });
}

// Setup das animações
function setupMenuAnimations() {
    // Animação de entrada dos itens do menu
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach((item) => {
        item.classList.add('nav-item-animated');
    });
    
    // Animações de scroll suave
    const sidebar = document.querySelector('.sidebar');
    if (sidebar) {
        sidebar.style.scrollBehavior = 'smooth';
    }
}

// Indicadores em tempo real
function setupRealtimeIndicators() {
    // Simular dados em tempo real
    setInterval(() => {
        updateRealtimeIndicators();
    }, 1800000); // Atualizar a cada 30 minutos
    
    // Atualização inicial
    updateRealtimeIndicators();
}

// Atualizar indicadores
function updateRealtimeIndicators() {
    // Simular atualizações dos badges e indicadores
    const badges = document.querySelectorAll('.nav-badge');
    const indicators = document.querySelectorAll('.nav-indicator.live');
    
    badges.forEach(badge => {
        // Simular mudança nos números
        if (Math.random() > 0.7) {
            const currentNum = parseInt(badge.textContent) || 0;
            const newNum = Math.max(0, currentNum + Math.floor(Math.random() * 3) - 1);
            badge.textContent = newNum;
            
            // Animação de pulse
            badge.classList.add('badge-pulse');
            setTimeout(() => badge.classList.remove('badge-pulse'), 1000);
        }
    });
    
    indicators.forEach(indicator => {
        // Pulse nos indicadores live
        indicator.classList.add('indicator-pulse');
        setTimeout(() => indicator.classList.remove('indicator-pulse'), 2000);
    });
}

// Função de debug para o menu
window.debugMenu = function() {
    const sidebar = document.querySelector('.sidebar');
    const toggle = document.getElementById('sidebar-toggle');
    
    console.log('=== DEBUG MENU ===');
    console.log('Sidebar element:', sidebar);
    console.log('Toggle element:', toggle);
    console.log('Sidebar classes:', sidebar?.className);
    console.log('Is collapsed:', sidebar?.classList.contains('collapsed'));
    console.log('LocalStorage value:', localStorage.getItem('sidebar-collapsed'));
    
    if (sidebar && toggle) {
        console.log('Elementos encontrados - Menu funcionando');
    } else {
        console.error('Elementos não encontrados!');
    }
};

// Função para resetar o menu
window.resetMenu = function() {
    localStorage.removeItem('sidebar-collapsed');
    const sidebar = document.querySelector('.sidebar');
    if (sidebar) {
        sidebar.classList.remove('collapsed');
        document.body.classList.remove('sidebar-collapsed');
    }
    console.log('Menu resetado');
    window.location.reload();
};

// Função para debug rápido - adicionar botões temporários
window.addDebugButtons = function() {
    const debugPanel = document.createElement('div');
    debugPanel.style.cssText = `
        position: fixed;
        top: 80px;
        right: 10px;
        background: #333;
        color: white;
        padding: 10px;
        border-radius: 8px;
        z-index: 10000;
        font-family: monospace;
        font-size: 12px;
    `;
    debugPanel.innerHTML = `
        <div>Debug Menu</div>
        <button onclick="expandSidebar()" style="margin: 5px;">Expandir</button>
        <button onclick="collapseSidebar()" style="margin: 5px;">Colapsar</button>
        <button onclick="resetMenu()" style="margin: 5px;">Reset</button>
        <button onclick="debugMenu()" style="margin: 5px;">Info</button>
    `;
    document.body.appendChild(debugPanel);
};