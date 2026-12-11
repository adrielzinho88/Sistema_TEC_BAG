/**
 * Script de gerenciamento de Tipos de Tecidos
 */

let currentTipoId = null;
let currentPage = 1;
const perPage = 20;

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    console.log('Inicializando página de tipos de tecidos...');
    inicializarTiposTecidos();
    setupEventListeners();
});

// Inicializar tipos de tecidos (criar padrões se não existirem)
async function inicializarTiposTecidos() {
    try {
        console.log('Verificando e inicializando tipos de tecidos...');
        const response = await apiRequest('/tipos-tecidos/inicializar', {
            method: 'POST'
        });
        
        if (response.success) {
            console.log(`Inicialização: ${response.criados} criado(s), ${response.existentes} já existiam`);
            console.log(`Total de tipos: ${response.total}`);
        }
        
        // Carregar tipos após inicializar
        loadTiposTecidos();
    } catch (error) {
        console.error('Erro ao inicializar:', error);
        // Tentar carregar mesmo com erro
        loadTiposTecidos();
    }
}

// Setup de event listeners
function setupEventListeners() {
    // Form submit
    const form = document.getElementById('tipo-tecido-form');
    if (form) {
        form.addEventListener('submit', handleTipoSubmit);
    }
    
    // Filtros
    document.getElementById('filtro-busca')?.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') aplicarFiltros();
    });
}

// Carregar tipos de tecidos
async function loadTiposTecidos(page = 1) {
    try {
        const search = document.getElementById('filtro-busca')?.value || '';
        const categoria = document.getElementById('filtro-categoria')?.value || '';
        const ativo = document.getElementById('filtro-ativo')?.value || '';
        
        let url = `/tipos-tecidos?page=${page}&per_page=${perPage}`;
        
        if (search) url += `&search=${encodeURIComponent(search)}`;
        if (categoria) url += `&categoria=${encodeURIComponent(categoria)}`;
        if (ativo) url += `&ativo=${encodeURIComponent(ativo)}`;
        
        const response = await apiRequest(url, {
            method: 'GET'
        });
        
        if (response.success) {
            displayTiposTecidos(response.data);
            updateStats(response.data, response.pagination);
            currentPage = page;
        } else {
            showError('Erro ao carregar tipos de tecidos');
        }
    } catch (error) {
        console.error('Erro ao carregar tipos de tecidos:', error);
        showError(error.message);
    }
}

// Exibir tipos de tecidos
function displayTiposTecidos(tipos) {
    const grid = document.getElementById('tipos-tecidos-grid');
    
    if (!tipos || tipos.length === 0) {
        grid.innerHTML = '<p style="text-align: center; padding: 20px; color: var(--text-muted);">Nenhum tipo de tecido encontrado</p>';
        return;
    }
    
    grid.innerHTML = tipos.map(tipo => `
        <div class="record-card">
            <div class="record-header">
                <h4>${tipo.nome}</h4>
                <div class="record-badge ${tipo.ativo ? 'badge-success' : 'badge-warning'}">
                    ${tipo.ativo ? 'Ativo' : 'Inativo'}
                </div>
            </div>
            <div class="record-body">
                <div class="record-row">
                    <span class="record-label">Código:</span>
                    <span class="record-value">${tipo.codigo}</span>
                </div>
                ${tipo.categoria ? `
                <div class="record-row">
                    <span class="record-label">Categoria:</span>
                    <span class="record-value">${tipo.categoria}</span>
                </div>
                ` : ''}
                ${tipo.descricao ? `
                <div class="record-row">
                    <span class="record-label">Descrição:</span>
                    <span class="record-value">${tipo.descricao}</span>
                </div>
                ` : ''}
                ${tipo.gramatura_minima || tipo.gramatura_maxima ? `
                <div class="record-row">
                    <span class="record-label">Gramatura:</span>
                    <span class="record-value">
                        ${tipo.gramatura_minima ? tipo.gramatura_minima : '-'} - 
                        ${tipo.gramatura_maxima ? tipo.gramatura_maxima : '-'} g/m²
                    </span>
                </div>
                ` : ''}
                ${tipo.largura_nominal ? `
                <div class="record-row">
                    <span class="record-label">Largura:</span>
                    <span class="record-value">${tipo.largura_nominal} m</span>
                </div>
                ` : ''}
            </div>
            <div class="record-actions">
                <button class="btn btn-sm btn-secondary" onclick="editTipoTecido(${tipo.id})">
                    <i class="fas fa-edit"></i>
                    Editar
                </button>
                <button class="btn btn-sm btn-error" onclick="deleteTipoTecido(${tipo.id}, '${tipo.nome}')">
                    <i class="fas fa-trash"></i>
                    Excluir
                </button>
            </div>
        </div>
    `).join('');
}

// Atualizar estatísticas
async function updateStats(tipos, pagination) {
    try {
        // Carregar todos os tipos para contar ativos/inativos
        const response = await apiRequest('/tipos-tecidos?per_page=1000', { method: 'GET' });
        
        if (response.success) {
            const allTipos = response.data;
            const ativos = allTipos.filter(t => t.ativo).length;
            const inativos = allTipos.filter(t => !t.ativo).length;
            
            document.getElementById('tipos-ativos').textContent = ativos;
            document.getElementById('tipos-inativos').textContent = inativos;
            document.getElementById('tipos-total').textContent = response.pagination.total;
        }
    } catch (error) {
        console.error('Erro ao atualizar estatísticas:', error);
    }
}

// Abrir modal para novo tipo
function openTipoTecidoModal(tipoId = null) {
    currentTipoId = tipoId;
    const modal = document.getElementById('tipo-tecido-modal');
    const form = document.getElementById('tipo-tecido-form');
    const title = document.getElementById('modal-title');
    
    // Limpar form
    form.reset();
    document.getElementById('tipo-id').value = '';
    
    if (tipoId) {
        title.innerHTML = '<i class="fas fa-palette"></i> Editar Tipo de Tecido';
        loadTipoTecidoData(tipoId);
    } else {
        title.innerHTML = '<i class="fas fa-palette"></i> Novo Tipo de Tecido';
        document.getElementById('tipo-ativo').value = 'true';
    }
    
    modal.style.display = 'block';
}

// Fechar modal
function closeTipoTecidoModal() {
    const modal = document.getElementById('tipo-tecido-modal');
    modal.style.display = 'none';
    currentTipoId = null;
}

// Carregar dados do tipo de tecido
async function loadTipoTecidoData(tipoId) {
    try {
        const response = await apiRequest(`/tipos-tecidos/${tipoId}`, { method: 'GET' });
        
        if (response.success) {
            const tipo = response.data;
            document.getElementById('tipo-id').value = tipo.id;
            document.getElementById('tipo-nome').value = tipo.nome;
            document.getElementById('tipo-codigo').value = tipo.codigo;
            document.getElementById('tipo-categoria').value = tipo.categoria || '';
            document.getElementById('tipo-descricao').value = tipo.descricao || '';
            document.getElementById('tipo-gramatura-min').value = tipo.gramatura_minima || '';
            document.getElementById('tipo-gramatura-max').value = tipo.gramatura_maxima || '';
            document.getElementById('tipo-largura').value = tipo.largura_nominal || '';
            document.getElementById('tipo-ativo').value = tipo.ativo ? 'true' : 'false';
        } else {
            showError('Erro ao carregar dados do tipo');
        }
    } catch (error) {
        console.error('Erro ao carregar dados:', error);
        showError(error.message);
    }
}

// Manipular submit do form
async function handleTipoSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const data = {
        nome: formData.get('nome'),
        codigo: formData.get('codigo'),
        categoria: formData.get('categoria') || null,
        descricao: formData.get('descricao'),
        gramatura_minima: formData.get('gramatura_minima') ? parseFloat(formData.get('gramatura_minima')) : null,
        gramatura_maxima: formData.get('gramatura_maxima') ? parseFloat(formData.get('gramatura_maxima')) : null,
        largura_nominal: formData.get('largura_nominal') ? parseFloat(formData.get('largura_nominal')) : null,
        ativo: formData.get('ativo') === 'true'
    };
    
    try {
        let response;
        let message;
        
        if (currentTipoId) {
            // Editar tipo existente
            response = await apiRequest(`/tipos-tecidos/${currentTipoId}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
            message = 'Tipo de tecido atualizado com sucesso!';
        } else {
            // Criar novo tipo
            response = await apiRequest('/tipos-tecidos', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            message = 'Tipo de tecido criado com sucesso!';
        }
        
        if (response.success) {
            showSuccess(message);
            closeTipoTecidoModal();
            loadTiposTecidos();
        } else {
            throw new Error(response.error || 'Erro ao salvar tipo de tecido');
        }
        
    } catch (error) {
        console.error('Erro ao salvar tipo:', error);
        showError(error.message);
    }
}

// Editar tipo
function editTipoTecido(tipoId) {
    openTipoTecidoModal(tipoId);
}

// Deletar tipo
function deleteTipoTecido(tipoId, tipoNome) {
    currentTipoId = tipoId;
    document.getElementById('delete-tipo-name').textContent = tipoNome;
    document.getElementById('confirm-delete-modal').style.display = 'block';
}

// Confirmar exclusão
async function confirmDeleteTipoTecido() {
    try {
        const response = await apiRequest(`/tipos-tecidos/${currentTipoId}`, {
            method: 'DELETE'
        });
        
        if (response.success) {
            showSuccess('Tipo de tecido excluído com sucesso');
            closeConfirmDeleteModal();
            loadTiposTecidos();
        } else {
            throw new Error(response.error || 'Erro ao excluir tipo');
        }
    } catch (error) {
        console.error('Erro ao excluir:', error);
        showError(error.message);
    }
}

// Fechar modal de confirmação
function closeConfirmDeleteModal() {
    document.getElementById('confirm-delete-modal').style.display = 'none';
    currentTipoId = null;
}

// Aplicar filtros
function aplicarFiltros() {
    loadTiposTecidos(1);
}

// Limpar filtros
function limparFiltros() {
    document.getElementById('filtro-busca').value = '';
    document.getElementById('filtro-categoria').value = '';
    document.getElementById('filtro-ativo').value = '';
    loadTiposTecidos(1);
}

// Fechar modais ao clicar fora
window.onclick = function(event) {
    const modal = document.getElementById('tipo-tecido-modal');
    const deleteModal = document.getElementById('confirm-delete-modal');
    
    if (event.target === modal) {
        closeTipoTecidoModal();
    }
    if (event.target === deleteModal) {
        closeConfirmDeleteModal();
    }
}
