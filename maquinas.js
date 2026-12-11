// JavaScript específico para a página de máquinas

let currentMachineId = null;
let deleteTargetId = null;
let tiposTecidosList = [];
const MACHINE_SETOR = (window.APP_MACHINE_SETOR || '').trim().toUpperCase();
const MACHINE_SIMPLIFIED = window.APP_MACHINE_SIMPLIFIED === true;

// Definir API correta conforme setor
// RAFIBAG usa /maquinas-rafibag (tabela maquinas_rafibag)
// Outros setores (TEC_LEVE, SUPRA, etc.) usam /maquinas?setor=XXX
const MACHINE_API_BASE = MACHINE_SETOR === 'RAFIBAG' ? '/maquinas-rafibag' : '/maquinas';
const SETOR_PARAM = (MACHINE_SETOR && MACHINE_SETOR !== 'RAFIBAG') ? `?setor=${encodeURIComponent(MACHINE_SETOR)}` : '';

function getMaquinaItemUrl(maquinaId) {
    return `${MACHINE_API_BASE}/${maquinaId}${SETOR_PARAM}`;
}

function getMaquinaStatusUrl(maquinaId) {
    return `${MACHINE_API_BASE}/${maquinaId}/status${SETOR_PARAM}`;
}

function getMaquinasApiUrl() {
    if (MACHINE_SETOR === 'RAFIBAG') {
        return '/maquinas-rafibag';
    }
    if (!MACHINE_SETOR) {
        return '/maquinas';
    }
    return `/maquinas${SETOR_PARAM}`;
}

document.addEventListener('DOMContentLoaded', function() {
    initializeMaquinas();
});

async function initializeMaquinas() {
    console.log('Inicializando página de máquinas...');
    
    if (!MACHINE_SIMPLIFIED) {
        await loadTiposTecidosAtivos();
    }
    setupEventListeners();
    loadMaquinasData();
    
    console.log('Página de máquinas inicializada!');
}

async function loadTiposTecidosAtivos() {
    try {
        console.log('Carregando tipos de tecidos...');
        const response = await apiRequest('/tipos-tecidos/ativos');
        const tipos = response && response.data ? response.data : [];
        tiposTecidosList = tipos;
        console.log('Tipos de tecidos carregados:', tipos.length);
    } catch (error) {
        console.error('Erro ao carregar tipos de tecidos:', error);
        tiposTecidosList = [];
    }
}

function populateTiposTecidoCheckboxes() {
    const container = document.getElementById('tipos-tecido-checkboxes');
    if (!container) {
        return;
    }
    
    console.log('Populando checkboxes com', tiposTecidosList.length, 'tipos');
    container.innerHTML = '';
    
    if (tiposTecidosList.length === 0) {
        container.innerHTML = '<p style="color: #999; padding: 0.5rem;">Nenhum tipo de tecido cadastrado</p>';
        return;
    }
    
    tiposTecidosList.forEach(tipo => {
        const label = document.createElement('label');
        label.className = 'checkbox-label';
        
        const input = document.createElement('input');
        input.type = 'checkbox';
        input.name = 'tipos_tecido';
        input.value = tipo.nome;
        
        const span = document.createElement('span');
        span.textContent = tipo.nome;
        
        label.appendChild(input);
        label.appendChild(span);
        container.appendChild(label);
    });
}

function setupEventListeners() {
    // Formulário de máquina
    const maquinaForm = document.getElementById('maquina-form');
    if (maquinaForm) {
        maquinaForm.addEventListener('submit', handleMaquinaSubmit);
    }
    
    // Fechar modais ao clicar fora
    document.addEventListener('click', function(event) {
        if (event.target.classList.contains('modal')) {
            if (event.target.id === 'maquina-modal') {
                closeMaquinaModal();
            } else if (event.target.id === 'confirm-delete-modal') {
                closeConfirmDeleteModal();
            }
        }
    });
    
    // Fechar modais com ESC
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape') {
            closeMaquinaModal();
            closeConfirmDeleteModal();
        }
    });
}

async function loadMaquinasData() {
    try {
        const response = await apiRequest(getMaquinasApiUrl());
        
        if (response.success && response.data) {
            // Ordenar máquinas por código/nome
            const maquinasOrdenadas = response.data.sort((a, b) => {
                const nomeA = a.codigo || a.nome || '';
                const nomeB = b.codigo || b.nome || '';
                return nomeA.localeCompare(nomeB, 'pt-BR', { numeric: true });
            });
            displayMaquinas(maquinasOrdenadas);
            updateMaquinasStats(maquinasOrdenadas);
        } else {
            console.warn('Nenhuma máquina encontrada');
            displayMaquinas([]);
            updateMaquinasStats([]);
        }
    } catch (error) {
        console.warn('Erro ao carregar máquinas:', error);
        displayMaquinas([]);
        updateMaquinasStats([]);
    }
}

function displayMaquinas(maquinas) {
    const container = document.getElementById('maquinas-grid');
    if (!container) return;
    
    if (maquinas.length === 0) {
        container.innerHTML = `
            <div class="empty-state" style="grid-column: 1 / -1;">
                <i class="fas fa-industry"></i>
                <h3>Nenhuma máquina encontrada</h3>
                <p>Cadastre a primeira máquina do sistema</p>
                <button class="btn btn-primary" onclick="openMaquinaModal()" style="margin-top: 1rem;">
                    <i class="fas fa-plus"></i>
                    Nova Máquina
                </button>
            </div>
        `;
        return;
    }
    
    container.innerHTML = maquinas.map(maquina => {
        // Processar múltiplos tipos suportados
        const tipos = (maquina.tipos_suportados || maquina.tipo_maquina || '').split(',').map(t => t.trim()).filter(t => t);
        const tiposHTML = tipos.map(tipo => 
            `<span class="tipo-badge tipo-${tipo.toLowerCase().replace(/\s+/g, '-')}">${tipo}</span>`
        ).join('');
        const detalhesTecnicos = MACHINE_SIMPLIFIED
            ? ''
            : `
                <div class="info-item">
                    <span class="info-label">Tipos de Tecido:</span>
                    <span class="info-value tipos-list">
                        ${tiposHTML || '<span class="tipo-badge tipo-indefinido">N/A</span>'}
                    </span>
                </div>
                <div class="info-item">
                    <span class="info-label">Contador Inicial:</span>
                    <span class="info-value">${(maquina.contador_inicial || 0).toFixed(0)} m</span>
                </div>
            `;
        
        return `
        <div class="machine-card" data-machine-id="${maquina.id}">
            <div class="machine-header">
                <h4>${maquina.nome}</h4>
                <div class="machine-status ${getStatusClass(maquina.status)}">
                    ${maquina.status}
                </div>
            </div>
            <div class="machine-info">
                <div class="info-item">
                    <span class="info-label">Código:</span>
                    <span class="info-value">${maquina.codigo}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Setor:</span>
                    <span class="info-value">${maquina.setor || 'Não definido'}</span>
                </div>
                ${detalhesTecnicos}
            </div>
            <div class="machine-actions">
                <button class="btn btn-sm btn-secondary" onclick="editMaquina(${maquina.id})" title="Editar máquina">
                    <i class="fas fa-edit"></i>
                    Editar
                </button>
                <button class="btn btn-sm btn-error" onclick="deleteMaquina(${maquina.id}, '${maquina.nome}')" title="Excluir máquina">
                    <i class="fas fa-trash"></i>
                    Excluir
                </button>
            </div>
        </div>
    `}).join('');
    
    console.log('Máquinas exibidas:', maquinas.length);
}

function updateMaquinasStats(maquinas) {
    const ativas = maquinas.filter(m => m.status === 'Operando').length;
    const manutencao = maquinas.filter(m => m.status === 'Manutenção').length;
    
    document.getElementById('maquinas-ativas').textContent = ativas;
    document.getElementById('maquinas-manutencao').textContent = manutencao;
}

function getStatusClass(status) {
    switch (status?.toLowerCase()) {
        case 'operando': return 'operando';
        case 'manutenção': return 'manutencao';
        case 'parada': return 'parada';
        default: return 'indefinido';
    }
}

// MODAL DE MÁQUINA

function openMaquinaModal(maquinaId = null) {
    currentMachineId = maquinaId;
    const modal = document.getElementById('maquina-modal');
    const form = document.getElementById('maquina-form');
    const title = document.getElementById('modal-title');
    
    // Resetar formulário
    form.reset();
    document.getElementById('maquina-id').value = maquinaId || '';
    
    if (!MACHINE_SIMPLIFIED) {
        populateTiposTecidoCheckboxes();
    }
    
    if (maquinaId) {
        title.innerHTML = '<i class="fas fa-edit"></i> Editar Máquina';
        loadMaquinaData(maquinaId);
    } else {
        title.innerHTML = '<i class="fas fa-plus"></i> Nova Máquina';
    }
    
    modal.classList.add('active');
    document.getElementById('maquina-codigo').focus();
}

async function loadMaquinaData(maquinaId) {
    try {
        const response = await apiRequest(getMaquinaItemUrl(maquinaId));
        
        if (response.success && response.data) {
            const maquina = response.data;
            
            // Preencher campos básicos
            const codigoInput = document.getElementById('maquina-codigo');
            const nomeInput = document.getElementById('maquina-nome');
            const contadorInput = document.getElementById('maquina-contador-inicial');
            const setorInput = document.getElementById('maquina-setor');
            const statusInput = document.getElementById('maquina-status');

            if (codigoInput) codigoInput.value = maquina.codigo || '';
            if (nomeInput) nomeInput.value = maquina.nome || '';
            if (contadorInput) contadorInput.value = maquina.contador_inicial || 0;
            if (setorInput) {
                // Se o valor do setor não existe como option, adicionar dinamicamente
                const setorVal = maquina.setor || '';
                if (setorVal && !Array.from(setorInput.options).some(opt => opt.value === setorVal)) {
                    const newOption = document.createElement('option');
                    newOption.value = setorVal;
                    newOption.textContent = setorVal;
                    setorInput.appendChild(newOption);
                }
                setorInput.value = setorVal;
            }
            if (statusInput) statusInput.value = maquina.status || 'Operando';
            
            if (!MACHINE_SIMPLIFIED) {
                const tiposCheckboxes = document.querySelectorAll('input[name="tipos_tecido"]');
                tiposCheckboxes.forEach(cb => cb.checked = false);
                
                if (maquina.tipos_suportados) {
                    const tipos = maquina.tipos_suportados.split(',').map(t => t.trim());
                    tiposCheckboxes.forEach(cb => {
                        if (tipos.includes(cb.value)) {
                            cb.checked = true;
                        }
                    });
                }
                
                const gramaturaCheckboxes = document.querySelectorAll('input[name="gramaturas"]');
                gramaturaCheckboxes.forEach(cb => cb.checked = false);
                
                if (maquina.gramaturas_suportadas) {
                    const gramaturas = maquina.gramaturas_suportadas.split(',').map(g => g.trim());
                    gramaturaCheckboxes.forEach(cb => {
                        if (gramaturas.includes(cb.value)) {
                            cb.checked = true;
                        }
                    });
                }
            }
            
            console.log('Dados da máquina carregados:', maquina.nome);
        }
    } catch (error) {
        console.error('Erro ao carregar dados da máquina:', error);
        showError('Erro ao carregar dados da máquina');
    }
}

function closeMaquinaModal() {
    const modal = document.getElementById('maquina-modal');
    modal.classList.remove('active');
    currentMachineId = null;
}

async function handleMaquinaSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = {};
    
    // Processar campos normais
    for (const [key, value] of formData.entries()) {
        if (key !== 'gramaturas' && key !== 'tipos_tecido' && key !== 'meta') {
            data[key] = value;
        }
    }
    
    // Processar tipos de tecido (checkboxes múltiplos)
    if (!MACHINE_SIMPLIFIED) {
        const tiposSelecionados = Array.from(document.querySelectorAll('input[name="tipos_tecido"]:checked')).map(cb => cb.value);
        if (tiposSelecionados.length > 0) {
            data.tipos_suportados = tiposSelecionados.join(',');
            data.tipo_maquina = tiposSelecionados[0];
        } else {
            showError('Selecione pelo menos um tipo de tecido');
            return;
        }

        const gramaturasSelecionadas = Array.from(document.querySelectorAll('input[name="gramaturas"]:checked')).map(cb => cb.value);
        if (gramaturasSelecionadas.length > 0) {
            data.gramaturas_suportadas = gramaturasSelecionadas.join(',');
        } else {
            showError('Selecione pelo menos uma gramatura');
            return;
        }
    } else {
        data.tipo_maquina = 'AMBOS';
        delete data.tipos_suportados;
        delete data.gramaturas_suportadas;
        delete data.contador_inicial;
    }
    
    // Limpar campos vazios
    if (!data.capacidade_turno) {
        delete data.capacidade_turno;
    }

    // Não sobrescrever o setor - manter o valor selecionado pelo usuário no formulário
    // O MACHINE_SETOR é usado apenas para definir qual API usar, não o setor da máquina
    
    try {
        let response;
        let message;
        
        if (currentMachineId) {
            // Editar máquina existente
            response = await apiRequest(getMaquinaItemUrl(currentMachineId), {
                method: 'PUT',
                body: JSON.stringify(data)
            });
            message = 'Máquina atualizada com sucesso!';
        } else {
            // Criar nova máquina
            response = await apiRequest(`${MACHINE_API_BASE}${SETOR_PARAM}`, {
                method: 'POST',
                body: JSON.stringify(data)
            });
            message = 'Máquina criada com sucesso!';
        }
        
        if (response.success) {
            showSuccess(message);
            closeMaquinaModal();
            loadMaquinasData();
        } else {
            throw new Error(response.error || 'Erro ao salvar máquina');
        }
        
    } catch (error) {
        console.error('Erro ao salvar máquina:', error);
        showError(error.message);
    }
}

// EDIÇÃO E EXCLUSÃO
function editMaquina(maquinaId) {
    openMaquinaModal(maquinaId);
}

function deleteMaquina(maquinaId, maquinaNome) {
    deleteTargetId = maquinaId;
    document.getElementById('delete-machine-name').textContent = maquinaNome;
    document.getElementById('confirm-delete-modal').classList.add('active');
}

function closeConfirmDeleteModal() {
    document.getElementById('confirm-delete-modal').classList.remove('active');
    deleteTargetId = null;
}

async function confirmDeleteMachine() {
    if (!deleteTargetId) return;
    
    try {
        const response = await apiRequest(getMaquinaItemUrl(deleteTargetId), {
            method: 'DELETE'
        });
        
        if (response.success) {
            showSuccess('Máquina excluída com sucesso!');
            closeConfirmDeleteModal();
            loadMaquinasData();
        } else {
            throw new Error(response.error || 'Erro ao excluir máquina');
        }
        
    } catch (error) {
        console.error('Erro ao excluir máquina:', error);
        showError(error.message);
    }
}

async function toggleMachineStatus(maquinaId, currentStatus) {
    let newStatus;
    
    switch (currentStatus) {
        case 'Operando':
            newStatus = 'Parada';
            break;
        case 'Parada':
            newStatus = 'Manutenção';
            break;
        case 'Manutenção':
            newStatus = 'Operando';
            break;
        default:
            newStatus = 'Operando';
    }
    
    try {
        const response = await apiRequest(getMaquinaStatusUrl(maquinaId), {
            method: 'PUT',
            body: JSON.stringify({ status: newStatus })
        });
        
        if (response.success) {
            showSuccess(`Status alterado para: ${newStatus}`);
            loadMaquinasData();
        } else {
            throw new Error(response.error || 'Erro ao alterar status');
        }
        
    } catch (error) {
        console.error('Erro ao alterar status:', error);
        showError(error.message);
    }
}

