// JavaScript específico para a página de funcionários

const FUNCIONARIO_SETOR = (window.APP_FUNCIONARIO_SETOR || '').trim().toUpperCase();
const FUNCIONARIO_API_BASE = FUNCIONARIO_SETOR === 'RAFIBAG' ? '/funcionarios-rafibag' : '/funcionarios';

function getFuncionarioItemUrl(funcionarioId) {
    return `${FUNCIONARIO_API_BASE}/${funcionarioId}`;
}

function getFuncionariosApiUrl() {
    if (FUNCIONARIO_SETOR === 'RAFIBAG') {
        return '/funcionarios-rafibag';
    }
    if (!FUNCIONARIO_SETOR) {
        return '/funcionarios';
    }
    return `/funcionarios?setor=${encodeURIComponent(FUNCIONARIO_SETOR)}`;
}

document.addEventListener('DOMContentLoaded', function() {
    initializeFuncionarios();
});

function initializeFuncionarios() {
    console.log('👥 Inicializando página de funcionários...');
    
    setupEventListeners();
    loadFuncionariosList();
    
    console.log('Página de funcionários inicializada!');
}

function setupEventListeners() {
    const funcionarioForm = document.getElementById('funcionario-form');
    if (funcionarioForm) {
        funcionarioForm.addEventListener('submit', handleFuncionarioSubmit);
    }
}

async function handleFuncionarioSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());
    
    // Converter valores booleanos
    data.ativo = data.ativo === 'true';
    // Garantir campos novos (turno, funcao) existam
    if (!('turno' in data)) data.turno = '';
    if (!('funcao' in data)) data.funcao = '';
    
    try {
        if (!data.nome_completo) {
            throw new Error('Nome completo é obrigatório');
        }
        
        if (FUNCIONARIO_SETOR) {
            data.setor = FUNCIONARIO_SETOR;
        }

        const response = await apiRequest(FUNCIONARIO_API_BASE, {
            method: 'POST',
            body: JSON.stringify(data)
        });
        
        showSuccess('Funcionário salvo com sucesso!');
        event.target.reset();
        loadFuncionariosList();
    } catch (error) {
        console.error('Erro ao salvar funcionário:', error);
        showError(error.message);
    }
}

async function loadFuncionariosList() {
    try {
        const funcionarios = await apiRequest(getFuncionariosApiUrl());
        displayFuncionarios(Array.isArray(funcionarios) ? funcionarios : []);
    } catch (error) {
        console.error('Erro ao carregar funcionários:', error);
        displayFuncionarios([]);
    }
}

function displayFuncionarios(funcionarios) {
    const container = document.getElementById('funcionarios-list');
    if (!container) return;
    
    if (funcionarios.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-users"></i>
                <h3>Nenhum funcionário encontrado</h3>
                <p>Cadastre o primeiro funcionário</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = funcionarios.map(funcionario => `
        <div class="record-item">
            <div class="record-header">
                <div class="record-title">
                    <i class="fas fa-user"></i>
                    <span>${funcionario.nome_completo}</span>
                </div>
                <div class="record-meta">
                    <span class="badge ${funcionario.ativo ? 'badge-success' : 'badge-danger'}">
                        ${funcionario.ativo ? 'Ativo' : 'Inativo'}
                    </span>
                </div>
            </div>
            <div class="record-content">
                <div class="record-data">
                    <div class="data-item">
                        <span class="data-label">Turno:</span>
                        <span class="data-value">${funcionario.turno || 'N/A'}</span>
                    </div>
                    <div class="data-item">
                        <span class="data-label">Função:</span>
                        <span class="data-value">${funcionario.funcao || 'N/A'}</span>
                    </div>
                    <div class="data-item">
                        <span class="data-label">Criado em:</span>
                        <span class="data-value">${funcionario.criado_em ? new Date(funcionario.criado_em).toLocaleDateString('pt-BR') : 'N/A'}</span>
                    </div>
                </div>
                <div class="record-actions">
                    <button class="btn btn-secondary" onclick="editFuncionario(${funcionario.id})"><i class="fas fa-edit"></i> Editar</button>
                    <button class="btn btn-danger" onclick="deleteFuncionario(${funcionario.id})"><i class="fas fa-trash"></i> Excluir</button>
                </div>
            </div>
        </div>
    `).join('');
}

let currentFuncionarioId = null;

async function editFuncionario(funcionarioId) {
    currentFuncionarioId = funcionarioId;
    
    try {
        const funcionario = await apiRequest(getFuncionarioItemUrl(funcionarioId));
        
        // Preencher formulário com dados do funcionário
        document.getElementById('turno-funcionario').value = funcionario.turno || '';
        document.getElementById('funcionario-nome-completo').value = funcionario.nome_completo || '';
        document.getElementById('funcao-colaborador').value = funcionario.funcao || '';
        document.getElementById('funcionario-ativo').value = funcionario.ativo ? 'true' : 'false';
        
        // Atualizar título do formulário
        updateFormTitle();
        
        // Scroll para o formulário
        document.getElementById('funcionario-form').scrollIntoView({ behavior: 'smooth', block: 'start' });
        document.getElementById('funcionario-nome-completo').focus();
        
        console.log('Dados do funcionário carregados para edição:', funcionario.nome_completo);
    } catch (error) {
        console.error('Erro ao carregar funcionário:', error);
        showError('Erro ao carregar dados do funcionário');
    }
}

async function handleFuncionarioSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());
    
    // Converter valores booleanos
    data.ativo = data.ativo === 'true';
    // Garantir campos novos (turno, funcao) existem
    if (!('turno' in data)) data.turno = '';
    if (!('funcao' in data)) data.funcao = '';
    
    try {
        if (!data.nome_completo) {
            throw new Error('Nome completo é obrigatório');
        }
        
        let response;
        let message;

        if (currentFuncionarioId) {
            // Atualizar funcionário existente
            if (FUNCIONARIO_SETOR) {
                data.setor = FUNCIONARIO_SETOR;
            }
            response = await apiRequest(getFuncionarioItemUrl(currentFuncionarioId), {
                method: 'PUT',
                body: JSON.stringify(data)
            });
            message = 'Funcionário atualizado com sucesso!';
            currentFuncionarioId = null;
        } else {
            // Criar novo funcionário
            if (FUNCIONARIO_SETOR) {
                data.setor = FUNCIONARIO_SETOR;
            }
            response = await apiRequest(FUNCIONARIO_API_BASE, {
                method: 'POST',
                body: JSON.stringify(data)
            });
            message = 'Funcionário salvo com sucesso!';
        }
        
        showSuccess(message);
        event.target.reset();
        updateFormTitle();
        loadFuncionariosList();
    } catch (error) {
        console.error('Erro ao salvar funcionário:', error);
        showError(error.message);
    }
}

function cancelEditFuncionario() {
    currentFuncionarioId = null;
    document.getElementById('funcionario-form').reset();
    updateFormTitle();
}

function updateFormTitle() {
    const title = document.querySelector('.card-title');
    if (title && title.textContent.includes('Funcionário')) {
        if (currentFuncionarioId) {
            title.innerHTML = '<i class="fas fa-user-edit"></i> Editar Funcionário';
        } else {
            title.innerHTML = '<i class="fas fa-user-plus"></i> Cadastrar Funcionário';
        }
    }
}

async function deleteFuncionario(funcionarioId) {
    if (!confirm('Confirma a exclusão deste funcionário?')) return;
    
    try {
        await apiRequest(getFuncionarioItemUrl(funcionarioId), { method: 'DELETE' });
        showSuccess('Funcionário excluído');
        loadFuncionariosList();
    } catch (error) {
        console.error('Erro ao excluir funcionário:', error);
        showError('Não foi possível excluir o funcionário');
    }
}

function openFuncionarioModal() {
    console.log('Modal de funcionário não implementado - use o formulário');
}