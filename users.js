// JavaScript para gerenciar usuÃ¡rios do app

document.addEventListener('DOMContentLoaded', function() {
    initializeUsers();
});

function initializeUsers() {
    setupUserEventListeners();
    renderAccessControls();
    loadUsersList();
}

let allUsers = [];

// Modal 

function openUserModal(userId) {
    currentUserId = userId || null;
    const modal = document.getElementById('modal-usuario');
    const titulo = document.getElementById('modal-usuario-titulo');
    const senhaHint = document.getElementById('senha-hint');
    if (!modal) return;

    // Resetar form
    document.getElementById('user-form').reset();
    applyAccessSelection([]);

    if (userId) {
        titulo.innerHTML = '<i class="fas fa-user-edit"></i> Editar Usuário';
        senhaHint.style.display = '';
        loadUserForEdit(userId);
    } else {
        titulo.innerHTML = '<i class="fas fa-user-plus"></i> Novo Usuário';
        senhaHint.style.display = 'none';
        // Novo usuário: marcar todos por padrão
        applyAccessSelection(Object.keys(window.ACCESS_PAGES || {}));
    }

    modal.classList.add('active');
}

function closeUserModal() {
    const modal = document.getElementById('modal-usuario');
    if (modal) modal.classList.remove('active');
    currentUserId = null;
}

// Fechar modal ao clicar fora do conteúdo
document.addEventListener('click', function(e) {
    const modal = document.getElementById('modal-usuario');
    if (modal && modal.classList.contains('active') && e.target === modal) {
        closeUserModal();
    }
});

// Renderizar controles de acesso 

function renderAccessControls() {
    const container = document.getElementById('access-pages');
    if (!container || !window.ACCESS_PAGES) return;

    const sections = window.ACCESS_SECTIONS || {};
    const hasSections = Object.keys(sections).length > 0;

    if (!hasSections) {
        container.innerHTML = `<div class="checkbox-grid">${
            Object.entries(window.ACCESS_PAGES)
                .map(([key, label]) => `
                    <label class="checkbox-item">
                        <input type="checkbox" name="access_pages" value="${key}" checked>
                        <span>${label}</span>
                    </label>`)
                .join('')
        }</div>`;
        return;
    }

    container.innerHTML = Object.values(sections).map((section) => {
        const allPages = Array.isArray(section.pages) ? section.pages : [];
        const hasPages = allPages.some(k => k in (window.ACCESS_PAGES || {}));
        if (!hasPages) return '';

        const groups = Array.isArray(section.groups) ? section.groups : null;
        let bodyHtml = '';

        if (groups && groups.length) {
            bodyHtml = groups.map((group) => {
                const groupPages = Array.isArray(group.pages) ? group.pages : [];
                const items = groupPages
                    .filter(k => k in (window.ACCESS_PAGES || {}))
                    .map(k => `
                        <label class="checkbox-item">
                            <input type="checkbox" name="access_pages" value="${k}" checked>
                            <span>${window.ACCESS_PAGES[k]}</span>
                        </label>`)
                    .join('');
                if (!items) return '';
                return `
                    <div class="access-subgroup">
                        <div class="access-subgroup-title">
                            <span>${group.title || ''}</span>
                            <button type="button" class="access-toggle-btn" onclick="toggleGroupAccess(this, '.access-subgroup')" title="Marcar/desmarcar todos"><i class="fas fa-check-double"></i></button>
                        </div>
                        <div class="checkbox-grid">${items}</div>
                    </div>`;
            }).join('');
        } else {
            const items = allPages
                .filter(k => k in (window.ACCESS_PAGES || {}))
                .map(k => `
                    <label class="checkbox-item">
                        <input type="checkbox" name="access_pages" value="${k}" checked>
                        <span>${window.ACCESS_PAGES[k]}</span>
                    </label>`)
                .join('');
            bodyHtml = `<div class="checkbox-grid">${items}</div>`;
        }

        if (!bodyHtml.trim()) return '';

        const sectionId = 'access-sec-' + (section.title || '').replace(/\s+/g, '-');
        return `
            <div class="access-section">
                <div class="access-section-header" onclick="toggleAccessSection(this)">
                    <span>${section.title || 'Acessos'}</span>
                    <div class="access-section-header-actions">
                        <button type="button" class="access-toggle-btn access-toggle-btn-section" onclick="event.stopPropagation(); toggleGroupAccess(this, '.access-section-body')" title="Marcar/desmarcar todos da seção"><i class="fas fa-check-double"></i> Todos</button>
                        <i class="fas fa-chevron-down"></i>
                    </div>
                </div>
                <div class="access-section-body" id="${sectionId}">
                    ${bodyHtml}
                </div>
            </div>`;
    }).join('');
}

function toggleGroupAccess(btn, containerSelector) {
    const container = btn.closest(containerSelector);
    if (!container) return;
    const checkboxes = Array.from(container.querySelectorAll('input[name="access_pages"]'));
    const allChecked = checkboxes.every(c => c.checked);
    checkboxes.forEach(c => { c.checked = !allChecked; });
}

function toggleAccessSection(header) {
    const body = header.nextElementSibling;
    const icon = header.querySelector('.fa-chevron-down, .fa-chevron-up');
    if (!body) return;
    const isOpen = !body.classList.contains('collapsed');
    body.classList.toggle('collapsed', isOpen);
    if (icon) {
        icon.classList.toggle('fa-chevron-down', isOpen);
        icon.classList.toggle('fa-chevron-up', !isOpen);
    }
}

function selectAllAccess(checked) {
    document.querySelectorAll('input[name="access_pages"]').forEach(el => {
        el.checked = checked;
    });
}

// Carregar lista de usuários 

async function loadUsersList() {
    try {
        const response = await apiRequest('/users');
        const users = Array.isArray(response) ? response : (response.data || []);
        allUsers = users;
        applyFilters();
    } catch (err) {
        console.error('Erro ao carregar usuários:', err);
        allUsers = [];
        displayUsers([]);
    }
}

function applyFilters() {
    const ativoFilter = document.getElementById('filter-ativo')?.value || 'all';
    const adminFilter = document.getElementById('filter-admin')?.value || 'all';
    const usernameQuery = (document.getElementById('search-username')?.value || '').trim().toLowerCase();

    const filteredUsers = allUsers.filter((user) => {
        if (ativoFilter !== 'all') {
            const isAtivo = ativoFilter === 'true';
            if (Boolean(user.ativo) !== isAtivo) return false;
        }

        if (adminFilter !== 'all') {
            const isAdmin = adminFilter === 'true';
            if (Boolean(user.admin) !== isAdmin) return false;
        }

        if (usernameQuery) {
            const username = String(user.username || '').toLowerCase();
            const nomeCompleto = String(user.nome_completo || '').toLowerCase();
            if (!username.includes(usernameQuery) && !nomeCompleto.includes(usernameQuery)) {
                return false;
            }
        }

        return true;
    });

    displayUsers(filteredUsers);
}

function displayUsers(users) {
    const container = document.getElementById('users-list');
    if (!container) return;

    if (users.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-user-shield"></i>
                <h3>Nenhum usuário encontrado</h3>
                <p>Cadastre o primeiro usuário do app</p>
            </div>`;
        return;
    }

    container.innerHTML = users.map(u => `
        <div class="record-item">
            <div class="record-header">
                <div class="record-title">
                    <i class="fas fa-${u.admin ? 'user-shield' : 'user'}"></i>
                    <span>${u.nome_completo || u.username}</span>
                </div>
                <div class="record-meta">
                    <span class="badge ${u.ativo ? 'badge-success' : 'badge-danger'}">
                        ${u.ativo ? 'Ativo' : 'Inativo'}
                    </span>
                    ${u.admin ? '<span class="badge badge-warning">Admin</span>' : ''}
                </div>
            </div>
            <div class="record-content">
                <div class="record-data">
                    <div class="data-item"><span class="data-label">Username:</span><span class="data-value">${u.username}</span></div>
                    <div class="data-item"><span class="data-label">Email:</span><span class="data-value">${u.email || 'N/A'}</span></div>
                    <div class="data-item"><span class="data-label">Nome:</span><span class="data-value">${u.nome_completo || 'N/A'}</span></div>
                    <div class="data-item"><span class="data-label">Último Login:</span><span class="data-value">${u.ultimo_login ? new Date(u.ultimo_login).toLocaleString('pt-BR') : 'Nunca'}</span></div>
                </div>
                <div class="record-actions">
                    <button class="btn btn-secondary" onclick="openUserModal(${u.id})">
                        <i class="fas fa-edit"></i> Editar
                    </button>
                    <button class="btn btn-danger" onclick="deleteUser(${u.id}, '${(u.nome_completo || u.username).replace(/'/g, "\\'")}')">
                        <i class="fas fa-trash"></i> Excluir
                    </button>
                </div>
            </div>
        </div>`).join('');
}

// Carregar usuário para edição 

let currentUserId = null;

async function loadUserForEdit(userId) {
    try {
        const response = await apiRequest(`/users/${userId}`);
        const user = response.data || response;

        document.getElementById('user-username').value = user.username || '';
        document.getElementById('user-email').value = user.email || '';
        document.getElementById('user-nome-completo').value = user.nome_completo || '';
        document.getElementById('user-password').value = '';
        document.getElementById('user-ativo').value = user.ativo ? 'true' : 'false';
        document.getElementById('user-admin').value = user.admin ? 'true' : 'false';
        document.getElementById('user-stop-notifications').checked = Boolean(user.receive_machine_stop_notifications);
        applyAccessSelection(user.access_pages || []);
    } catch (err) {
        console.error('Erro ao carregar usuário:', err);
        showError('Erro ao carregar dados do usuário');
        closeUserModal();
    }
}

function applyAccessSelection(pages) {
    const allowed = new Set(pages);
    document.querySelectorAll('input[name="access_pages"]').forEach(input => {
        input.checked = allowed.size === 0 ? false : allowed.has(input.value);
    });
}

// Salvar usuário

function setupUserEventListeners() {
    const userForm = document.getElementById('user-form');
    if (userForm) userForm.addEventListener('submit', handleUserSubmit);
}

async function handleUserSubmit(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());

    data.ativo = data.ativo === 'true';
    data.admin = data.admin === 'true';
    data.receive_machine_stop_notifications = document.getElementById('user-stop-notifications').checked;
    data.access_pages = Array.from(document.querySelectorAll('input[name="access_pages"]:checked'))
        .map(input => input.value);

    if (!data.password) delete data.password;

    try {
        if (!data.username) throw new Error('Username é obrigatório');

        let message;
        if (currentUserId) {
            await apiRequest(`/users/${currentUserId}`, { method: 'PUT', body: JSON.stringify(data) });
            message = 'Usuário atualizado com sucesso!';
        } else {
            await apiRequest('/users', { method: 'POST', body: JSON.stringify(data) });
            message = 'Usuário criado com sucesso!';
        }

        showSuccess(message);
        closeUserModal();
        loadUsersList();
    } catch (err) {
        console.error('Erro ao salvar usuário:', err);
        showError(err.message || 'Erro ao salvar usuário');
    }
}

// Excluir usuário

async function deleteUser(id, nome) {
    if (!confirm(`Confirma a exclusão do usuário "${nome}"?`)) return;
    try {
        await apiRequest(`/users/${id}`, { method: 'DELETE' });
        showSuccess('Usuário excluído com sucesso');
        loadUsersList();
    } catch (err) {
        console.error('Erro ao excluir usuário:', err);
        showError('Não foi possível excluir o usuário');
    }
}
