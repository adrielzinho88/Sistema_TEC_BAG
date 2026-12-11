// JavaScript para a página de Paradas de Máquina
let paradasData = [];
let maquinasData = [];
let funcionariosData = [];
let setoresData = [];
let currentPage = 1;
let totalPages = 1;
let currentFilters = {};
const MACHINE_SETOR = (window.APP_MACHINE_SETOR || '').trim().toUpperCase();

// Detectar se é página POLIJUTA pela URL ou pela flag POLIJUTA_ALL
const isPolijutaAll = MACHINE_SETOR === 'POLIJUTA_ALL';
const isPolijuta = isPolijutaAll || window.location.pathname.includes('polijuta');
const API_PREFIX = isPolijuta ? '/paradas-polijuta' : '/paradas';

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    console.log('Inicializando página de Paradas de Máquina...');
    initializeParadas();
});

function initializeParadas() {
    setupEventListeners();
    loadMaquinas();
    loadFuncionarios();
    loadParadas();
    loadEstatisticas();
    setDefaultDates();
}

function setupEventListeners() {
    // Botões principais
    document.getElementById('btn-nova-parada')?.addEventListener('click', () => openModal());
    document.getElementById('btn-exportar')?.addEventListener('click', exportarParadas);
    
    // Botão de aplicar filtros (barra superior)
    document.getElementById('btn-aplicar-filtros')?.addEventListener('click', aplicarTodosFiltros);
    document.getElementById('btn-limpar-todos-filtros')?.addEventListener('click', limparTodosFiltros);
    
    // Modal de parada
    document.getElementById('btn-fechar-modal')?.addEventListener('click', closeModal);
    document.getElementById('btn-cancelar-modal')?.addEventListener('click', closeModal);
    document.getElementById('parada-form')?.addEventListener('submit', handleParadaSubmit);
    
    // Modal de detalhes
    document.getElementById('btn-fechar-detalhes')?.addEventListener('click', closeDetalhesModal);
    document.getElementById('btn-fechar-detalhes-footer')?.addEventListener('click', closeDetalhesModal);
    
    // Filtro de operadores por turno
    document.getElementById('parada-turno')?.addEventListener('change', handleTurnoChange);
    
    // Filtro de máquinas por setor
    document.getElementById('parada-setor')?.addEventListener('change', handleSetorChange);
    
    // Fechar modal clicando fora
    document.getElementById('modal-parada')?.addEventListener('click', function(e) {
        if (e.target === this) closeModal();
    });
    
    document.getElementById('modal-detalhes')?.addEventListener('click', function(e) {
        if (e.target === this) closeDetalhesModal();
    });
}

function setDefaultDates() {
    const hoje = new Date();
    const primeiroDia = new Date(hoje.getFullYear(), hoje.getMonth(), 1);
    
    const dataInicioInput = document.getElementById('filtro-periodo-inicio');
    const dataFimInput = document.getElementById('filtro-periodo-fim');
    const paradaDataInput = document.getElementById('parada-data');
    
    if (dataInicioInput) dataInicioInput.value = formatDateForInput(primeiroDia);
    if (dataFimInput) dataFimInput.value = formatDateForInput(hoje);
    if (paradaDataInput) paradaDataInput.value = formatDateForInput(hoje);
    
    // Aplicar filtro inicial
    aplicarTodosFiltros();
}

// ============================================================================
// FILTROS
// ============================================================================

function aplicarTodosFiltros() {
    const dataInicio = document.getElementById('filtro-periodo-inicio')?.value;
    const dataFim = document.getElementById('filtro-periodo-fim')?.value;
    const maquinaId = document.getElementById('filtro-maquina')?.value;
    const status = document.getElementById('filtro-status')?.value;
    const motivo = document.getElementById('filtro-motivo')?.value;
    const setor = isPolijutaAll ? document.getElementById('filtro-setor')?.value : null;
    
    currentFilters = {};
    
    if (dataInicio) currentFilters.data_inicio = dataInicio;
    if (dataFim) currentFilters.data_fim = dataFim;
    if (maquinaId) currentFilters.maquina_id = maquinaId;
    if (status) currentFilters.status = status;
    if (motivo) currentFilters.motivo = motivo;
    if (setor) currentFilters.setor = setor;
    
    loadParadas(1);
    loadEstatisticas();
}

function limparTodosFiltros() {
    const hoje = new Date();
    const primeiroDia = new Date(hoje.getFullYear(), hoje.getMonth(), 1);
    
    // Limpar inputs de data
    const dataInicioInput = document.getElementById('filtro-periodo-inicio');
    const dataFimInput = document.getElementById('filtro-periodo-fim');
    if (dataInicioInput) dataInicioInput.value = formatDateForInput(primeiroDia);
    if (dataFimInput) dataFimInput.value = formatDateForInput(hoje);
    
    // Limpar selects
    const maquinaSelect = document.getElementById('filtro-maquina');
    const statusSelect = document.getElementById('filtro-status');
    const motivoSelect = document.getElementById('filtro-motivo');
    const setorSelect = document.getElementById('filtro-setor');
    
    if (maquinaSelect) maquinaSelect.value = '';
    if (statusSelect) statusSelect.value = '';
    if (motivoSelect) motivoSelect.value = '';
    if (setorSelect) setorSelect.value = '';;
    
    // Aplicar filtros padrão
    aplicarTodosFiltros();
}

// ============================================================================
// CARREGAMENTO DE DADOS
// ============================================================================

async function loadMaquinas() {
    try {
        // RAFIBAG busca de maquinas_rafibag (todas as máquinas RAFIBAG)
        // POLIJUTA busca de maquinas_tec_bag (todas as máquinas POLIJUTA)
        let maquinasUrl;
        if (MACHINE_SETOR === 'RAFIBAG') {
            // Buscar todas as máquinas RAFIBAG (Célula de Corte, Célula 01, etc.)
            maquinasUrl = '/maquinas-rafibag';
        } else {
            // Para POLIJUTA, buscar todas as máquinas de maquinas_tec_bag
            // O setor será extraído de cada máquina (Tecelagem, Acabamento, etc.)
            maquinasUrl = '/maquinas';
        }
        
        console.log('Carregando máquinas de:', maquinasUrl);
        console.log('MACHINE_SETOR:', MACHINE_SETOR);
        
        const response = await apiRequest(maquinasUrl);
        console.log('Resposta de máquinas:', response);
        
        if (response.success) {
            maquinasData = response.data;
            console.log('Máquinas carregadas:', maquinasData.length);
            if (maquinasData.length > 0) {
                console.log('Primeira máquina:', maquinasData[0]);
            }
            extractSetoresFromMaquinas();
            populateSetoresSelect();
            if (isPolijutaAll) populateFiltroSetorSelect();
            populateMaquinasSelects();
        }
    } catch (error) {
        console.error('Erro ao carregar máquinas:', error);
        showNotification('Erro ao carregar máquinas', 'error');
    }
}

async function loadFuncionarios() {
    try {
        // Após migração: RAFIBAG usa funcionarios_rafibag, POLIJUTA usa funcionarios_tec_bag
        const funcionariosUrl = MACHINE_SETOR === 'RAFIBAG' ? '/funcionarios-rafibag' : '/funcionarios';
        
        const response = await apiRequest(funcionariosUrl);
        
        // Suporta resposta no formato { success: true, data: [...] } ou um array direto
        const funcionarios = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        
        if (funcionarios.length > 0) {
            funcionariosData = funcionarios;
            populateFuncionariosSelect();
            console.log('Funcionários carregados de', funcionariosUrl, ':', funcionarios.length);
        } else {
            console.warn('Nenhum funcionário encontrado em', funcionariosUrl);
        }
    } catch (error) {
        console.error('Erro ao carregar funcionários:', error);
    }
}

function extractSetoresFromMaquinas() {
    // Extrair setores únicos das máquinas
    const setoresUnicos = new Set();
    
    console.log('Extraindo setores de', maquinasData.length, 'máquinas');
    
    maquinasData.forEach(maquina => {
        console.log('Máquina:', maquina.nome, '| Setor:', maquina.setor);
        if (maquina.setor) {
            setoresUnicos.add(maquina.setor);
        }
    });
    
    // Converter para array de objetos com id e nome
    setoresData = Array.from(setoresUnicos).sort().map(setor => ({
        id: setor,
        nome: setor
    }));
    
    console.log('Setores extraídos das máquinas:', setoresData);
}

function populateFiltroSetorSelect() {
    const select = document.getElementById('filtro-setor');
    if (!select) return;
    
    while (select.options.length > 1) select.remove(1);
    
    setoresData.forEach(setor => {
        const option = document.createElement('option');
        option.value = setor.nome;
        option.textContent = setor.nome;
        select.appendChild(option);
    });
}

async function loadParadas(page = 1) {
    try {
        // Carregar apenas os últimos 10 registros
        const paramsObject = {
            page: 1,
            per_page: 10,
            ...currentFilters
        };

        // Não aplicar filtro de setor - a tabela paradas_maquina_rafibag já é exclusiva RAFIBAG
        // O JavaScript busca máquinas de /maquinas-rafibag que inclui todas as células

        const params = new URLSearchParams(paramsObject);
        
        const response = await apiRequest(`${API_PREFIX}?${params.toString()}`);
        
        if (response.success) {
            paradasData = response.paradas || [];
            renderParadasTable();
            // Não renderizar paginação - apenas últimos 10 registros
        }
    } catch (error) {
        console.error('Erro ao carregar paradas:', error);
        showNotification('Erro ao carregar paradas', 'error');
    }
}

async function loadEstatisticas() {
    try {
        const paramsObject = { ...currentFilters };
        // Não aplicar filtro de setor - a tabela paradas_maquina_rafibag já é exclusiva RAFIBAG
        
        const params = new URLSearchParams(paramsObject);
        const response = await apiRequest(`${API_PREFIX}/estatisticas?${params.toString()}`);
        
        if (response.success) {
            updateEstatisticas(response.data);
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

// ============================================================================
// RENDERIZAÇÃO
// ============================================================================

function populateMaquinasSelects() {
    const selects = [
        document.getElementById('filtro-maquina'),
        document.getElementById('parada-maquina')
    ];
    
    // Ordenar máquinas por número/código (ordem numérica crescente)
    const maquinasOrdenadas = [...maquinasData].sort((a, b) => {
        // Extrair apenas números do código/numero_tear
        const codigoA = String(a.numero_tear || a.codigo || '0');
        const codigoB = String(b.numero_tear || b.codigo || '0');
        
        // Extrair parte numérica
        const numA = parseInt(codigoA.replace(/\D/g, '') || '0');
        const numB = parseInt(codigoB.replace(/\D/g, '') || '0');
        
        return numA - numB;
    });
    
    selects.forEach(select => {
        if (!select) return;
        
        // Limpar opções existentes (exceto a primeira)
        while (select.options.length > 1) {
            select.remove(1);
        }
        
        // Adicionar máquinas ordenadas
        maquinasOrdenadas.forEach(maquina => {
            const option = document.createElement('option');
            option.value = maquina.id;
            option.textContent = `${maquina.codigo} - ${maquina.nome}`;
            select.appendChild(option);
        });
    });
}

function populateFuncionariosSelect() {
    const select = document.getElementById('parada-funcionario');
    if (!select) return;
    
    // Limpar opções existentes (exceto a primeira)
    while (select.options.length > 1) {
        select.remove(1);
    }
    
    // Adicionar funcionários
    funcionariosData.forEach(func => {
        const option = document.createElement('option');
        option.value = func.id;
        option.textContent = func.nome_completo || func.nome || func.username;
        select.appendChild(option);
    });
}

function populateSetoresSelect() {
    const select = document.getElementById('parada-setor');
    console.log('populateSetoresSelect chamado');
    console.log('Select encontrado:', select);
    console.log('Setores a popular:', setoresData);
    
    if (!select) {
        console.warn('Select #parada-setor não encontrado!');
        return;
    }
    
    // Limpar opções existentes (exceto a primeira)
    while (select.options.length > 1) {
        select.remove(1);
    }
    
    // Adicionar setores extraídos das máquinas
    setoresData.forEach(setor => {
        const option = document.createElement('option');
        option.value = setor.nome; // Usar o nome como valor também
        option.textContent = setor.nome;
        select.appendChild(option);
        console.log('Setor adicionado ao select:', setor.nome);
    });
    
    console.log('Setores populados no select:', setoresData.length);
    console.log('Total de opções no select:', select.options.length);
}

function handleTurnoChange() {
    const turnoSelect = document.getElementById('parada-turno');
    const funcionarioSelect = document.getElementById('parada-funcionario');
    
    if (!turnoSelect || !funcionarioSelect) return;
    
    const turnoSelecionado = turnoSelect.value;
    
    // Limpar select de funcionários (manter primeira opção)
    while (funcionarioSelect.options.length > 1) {
        funcionarioSelect.remove(1);
    }
    
    // Se não há turno selecionado, mostrar todos os funcionários
    if (!turnoSelecionado) {
        populateFuncionariosSelect();
        return;
    }
    
    // Filtrar funcionários pelo turno selecionado
    const funcionariosFiltrados = funcionariosData.filter(func => {
        // Se o funcionário não tem turno definido, não mostrar
        if (!func.turno) return false;
        
        // Verificar se o turno do funcionário corresponde ao selecionado
        // Considerar que func.turno pode ser string simples ou array
        if (Array.isArray(func.turno)) {
            return func.turno.includes(turnoSelecionado);
        } else if (typeof func.turno === 'string') {
            // Pode ser "Turno A" ou "Turno A, Turno B"
            return func.turno.includes(turnoSelecionado);
        }
        return false;
    });
    
    // Preencher com funcionários filtrados
    funcionariosFiltrados.forEach(func => {
        const option = document.createElement('option');
        option.value = func.id;
        option.textContent = func.nome_completo || func.nome || func.username;
        funcionarioSelect.appendChild(option);
    });
    
    // Se não houver funcionários no turno, mostrar mensagem
    if (funcionariosFiltrados.length === 0) {
        const option = document.createElement('option');
        option.value = '';
        option.textContent = 'Nenhum operador cadastrado neste turno';
        option.disabled = true;
        funcionarioSelect.appendChild(option);
    }
}

async function handleSetorChange() {
    const setorSelect = document.getElementById('parada-setor');
    const maquinaSelect = document.getElementById('parada-maquina');
    
    if (!setorSelect || !maquinaSelect) return;
    
    const setorSelecionado = setorSelect.value;
    
    // Limpar select de máquinas (manter primeira opção)
    while (maquinaSelect.options.length > 1) {
        maquinaSelect.remove(1);
    }
    
    // Se não há setor selecionado, mostrar todas as máquinas
    if (!setorSelecionado) {
        populateMaquinasSelects();
        return;
    }
    
    // Filtrar máquinas do setor selecionado
    const maquinasDoSetor = maquinasData.filter(maq => maq.setor === setorSelecionado);
    
    // Ordenar máquinas por número/código (ordem numérica crescente)
    const maquinasOrdenadas = [...maquinasDoSetor].sort((a, b) => {
        const codigoA = String(a.numero_tear || a.codigo || '0');
        const codigoB = String(b.numero_tear || b.codigo || '0');
        const numA = parseInt(codigoA.replace(/\D/g, '') || '0');
        const numB = parseInt(codigoB.replace(/\D/g, '') || '0');
        return numA - numB;
    });
    
    // Adicionar máquinas ordenadas ao select
    maquinasOrdenadas.forEach(maquina => {
        const option = document.createElement('option');
        option.value = maquina.id;
        option.textContent = `${maquina.codigo} - ${maquina.nome}`;
        maquinaSelect.appendChild(option);
    });
    
    console.log(`Máquinas filtradas para o setor ${setorSelecionado}:`, maquinasOrdenadas.length);
    
    if (maquinasOrdenadas.length === 0) {
        const option = document.createElement('option');
        option.value = '';
        option.textContent = 'Nenhuma máquina cadastrada neste setor';
        option.disabled = true;
        maquinaSelect.appendChild(option);
    }
}

function renderParadasTable() {
    const tbody = document.getElementById('paradas-tbody');
    if (!tbody) return;
    
    if (paradasData.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="11" class="empty-row">
                    <i class="fas fa-inbox"></i>
                    Nenhuma parada registrada
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = paradasData.map(parada => `
        <tr>
            <td>${formatDate(parada.data_parada)}</td>
            <td>
                <strong>${parada.maquina_nome}</strong><br>
            </td>
            <td>
                ${parada.turno 
                    ? `<span class="badge badge-info">${parada.turno}</span>`
                    : '<span class="text-muted">--</span>'
                }
            </td>
            <td>
                ${parada.duracao_minutos 
                    ? `<strong>${formatDuracao(parada.duracao_minutos)}</strong>`
                    : '<span class="badge badge-warning">Em andamento</span>'
                }
            </td>
            <td>${parada.funcionario_nome || '--'}</td>
            <td>
                <span class="badge badge-${getStatusClass(parada.status)}">
                    ${parada.status}
                </span>
            </td>
            <td>
                <div class="action-buttons">
                    <button class="btn-icon btn-view" onclick="viewParada(${parada.id})" title="Visualizar">
                        <i class="fas fa-eye"></i>
                    </button>
                </div>
            </td>
        </tr>
    `).join('');
}

// Função de paginação desativada - mostrando apenas últimos 10 registros
// Para histórico completo com paginação, usar a página de Manutenção
/*
function renderPagination(pagination) {
    const paginationDiv = document.getElementById('pagination');
    const infoText = document.getElementById('table-info-text');
    
    if (!paginationDiv) return;
    
    // Atualizar informações
    if (infoText) {
        const start = (pagination.page - 1) * pagination.per_page + 1;
        const end = Math.min(pagination.page * pagination.per_page, pagination.total);
        infoText.textContent = `Mostrando ${start} a ${end} de ${pagination.total} registros`;
    }
    
    // Renderizar botões de paginação
    let html = '';
    
    if (pagination.pages > 1) {
        // Botão anterior
        html += `
            <button class="pagination-btn" ${pagination.page === 1 ? 'disabled' : ''} 
                    onclick="loadParadas(${pagination.page - 1})">
                <i class="fas fa-chevron-left"></i>
            </button>
        `;
        
        // Páginas
        for (let i = 1; i <= pagination.pages; i++) {
            if (i === 1 || i === pagination.pages || (i >= pagination.page - 2 && i <= pagination.page + 2)) {
                html += `
                    <button class="pagination-btn ${i === pagination.page ? 'active' : ''}" 
                            onclick="loadParadas(${i})">
                        ${i}
                    </button>
                `;
            } else if (i === pagination.page - 3 || i === pagination.page + 3) {
                html += `<span class="pagination-ellipsis">...</span>`;
            }
        }
        
        // Botão próximo
        html += `
            <button class="pagination-btn" ${pagination.page === pagination.pages ? 'disabled' : ''} 
                    onclick="loadParadas(${pagination.page + 1})">
                <i class="fas fa-chevron-right"></i>
            </button>
        `;
    }
    
    paginationDiv.innerHTML = html;
}
*/

function updateEstatisticas(data) {
    const total = data.resumo.total_paradas;
    const andamento = data.resumo.paradas_andamento;
    const finalizadas = data.resumo.paradas_finalizadas;
    const tempoHoras = data.resumo.tempo_total_horas;
    const tempoMinutos = data.resumo.tempo_total_minutos;
    
    // Atualizar valores principais
    document.getElementById('stat-total-paradas').textContent = total;
    document.getElementById('stat-em-andamento').textContent = andamento;
    document.getElementById('stat-finalizadas').textContent = finalizadas;
    document.getElementById('stat-tempo-total').textContent = `${tempoHoras}h`;
    
    // Atualizar informações adicionais
    const percentFinalizadas = total > 0 ? Math.round((finalizadas / total) * 100) : 0;
    document.getElementById('stat-finalizadas-percent').textContent = `${percentFinalizadas}%`;
    document.getElementById('stat-tempo-minutos').textContent = `${tempoMinutos} minutos`;
    
    // Atualizar info de paradas em andamento
    const infoAndamento = document.getElementById('stat-andamento-info');
    if (andamento === 0) {
        infoAndamento.textContent = 'Nenhuma parada ativa';
    } else if (andamento === 1) {
        infoAndamento.textContent = 'Aguardando finalização';
    } else {
        infoAndamento.textContent = `${andamento} máquinas paradas`;
    }
}

// ============================================================================
// MODAL DE PARADA
// ============================================================================

function openModal(parada = null) {
    const modal = document.getElementById('modal-parada');
    const form = document.getElementById('parada-form');
    const title = document.getElementById('modal-parada-title');
    const horaInicioInput = document.getElementById('parada-hora-inicio');
    
    if (!modal || !form) return;
    
    // Resetar formulário
    form.reset();
    document.getElementById('parada-id').value = '';
    
    if (parada) {
        // Modo edição
        title.innerHTML = '<i class="fas fa-edit"></i> Editar Parada';
        // Remover readonly para permitir edição
        if (horaInicioInput) horaInicioInput.removeAttribute('readonly');
        populateForm(parada);
    } else {
        // Modo criação
        title.innerHTML = '<i class="fas fa-plus-circle"></i> Nova Parada';
        const hoje = new Date();
        document.getElementById('parada-data').value = formatDateForInput(hoje);
        
        // Definir hora atual e tornar readonly
        if (horaInicioInput) {
            const agora = new Date();
            const horas = String(agora.getHours()).padStart(2, '0');
            const minutos = String(agora.getMinutes()).padStart(2, '0');
            horaInicioInput.value = `${horas}:${minutos}`;
            horaInicioInput.setAttribute('readonly', 'readonly');
        }
    }
    
    modal.style.display = 'flex';
}

function closeModal() {
    const modal = document.getElementById('modal-parada');
    if (modal) modal.style.display = 'none';
}

function populateForm(parada) {
    document.getElementById('parada-id').value = parada.id;
    document.getElementById('parada-setor').value = parada.setor_id || '';
    
    // Carregar máquinas do setor se houver
    if (parada.setor_id) {
        handleSetorChange();
    }
    
    document.getElementById('parada-maquina').value = parada.maquina_id;
    document.getElementById('parada-turno').value = parada.turno || '';
    
    // Atualizar lista de funcionários baseado no turno
    if (parada.turno) {
        handleTurnoChange();
    }
    
    document.getElementById('parada-funcionario').value = parada.funcionario_id || '';
    document.getElementById('parada-data').value = parada.data_parada;
    document.getElementById('parada-hora-inicio').value = parada.hora_inicio;
    document.getElementById('parada-motivo').value = parada.motivo;
    document.getElementById('parada-descricao').value = parada.descricao || '';
}

// ============================================================================
// CRUD OPERATIONS
// ============================================================================

async function handleParadaSubmit(e) {
    e.preventDefault();
    
    const form = e.target;
    const paradaId = document.getElementById('parada-id').value;
    
    const data = {
        setor_id: form.setor_id?.value || null,
        maquina_id: parseInt(form.maquina_id.value),
        turno: form.turno.value,
        funcionario_id: form.funcionario_id.value ? parseInt(form.funcionario_id.value) : null,
        data_parada: form.data_parada.value,
        hora_inicio: form.hora_inicio.value,
        motivo: form.motivo.value,
        descricao: form.descricao.value,
        usuario_registro: 'Sistema'
    };
    
    try {
        let response;
        if (paradaId) {
            // Atualizar
            response = await apiRequest(`${API_PREFIX}/${paradaId}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
        } else {
            // Criar
            response = await apiRequest(`${API_PREFIX}`, {
                method: 'POST',
                body: JSON.stringify(data)
            });
        }
        
        if (response.success) {
            showNotification(response.message || 'Parada registrada com sucesso', 'success');
            closeModal();
            loadParadas(currentPage);
            loadEstatisticas();
        } else {
            showNotification(response.error || 'Erro ao salvar parada', 'error');
        }
    } catch (error) {
        console.error('Erro ao salvar parada:', error);
        showNotification('Erro ao salvar parada', 'error');
    }
}

async function editParada(id) {
    try {
        const response = await apiRequest(`${API_PREFIX}/${id}`);
        if (response.success) {
            openModal(response.data);
        }
    } catch (error) {
        console.error('Erro ao carregar parada:', error);
        showNotification('Erro ao carregar parada', 'error');
    }
}

async function deleteParada(id) {
    if (!confirm('Tem certeza que deseja excluir esta parada?')) return;
    
    try {
        const response = await apiRequest(`${API_PREFIX}/${id}`, {
            method: 'DELETE'
        });
        if (response.success) {
            showNotification('Parada excluída com sucesso', 'success');
            loadParadas(currentPage);
            loadEstatisticas();
        }
    } catch (error) {
        console.error('Erro ao excluir parada:', error);
        showNotification('Erro ao excluir parada', 'error');
    }
}

async function finalizarParada(id) {
    const horaFim = prompt('Digite a hora de fim (HH:MM):', new Date().toTimeString().slice(0, 5));
    
    if (!horaFim) return;
    
    try {
        const response = await apiRequest(`${API_PREFIX}/${id}/finalizar`, {
            method: 'PUT',
            body: JSON.stringify({ hora_fim: horaFim })
        });
        
        if (response.success) {
            showNotification('Parada finalizada com sucesso', 'success');
            loadParadas(currentPage);
            loadEstatisticas();
        } else {
            showNotification(response.error || 'Erro ao finalizar parada', 'error');
        }
    } catch (error) {
        console.error('Erro ao finalizar parada:', error);
        showNotification('Erro ao finalizar parada', 'error');
    }
}

async function viewParada(id) {
    try {
        const response = await apiRequest(`${API_PREFIX}/${id}`);
        if (response.success) {
            showDetalhes(response.data);
        }
    } catch (error) {
        console.error('Erro ao carregar detalhes:', error);
        showNotification('Erro ao carregar detalhes', 'error');
    }
}

function showDetalhes(parada) {
    const modal = document.getElementById('modal-detalhes');
    const content = document.getElementById('detalhes-content');
    
    if (!modal || !content) return;
    
    content.innerHTML = `
        <div class="detalhes-parada">
            <div class="detalhes-row">
                <div class="detalhes-label">Máquina:</div>
                <div class="detalhes-value"><strong>${parada.maquina_codigo} - ${parada.maquina_nome}</strong></div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Data:</div>
                <div class="detalhes-value">${formatDate(parada.data_parada)}</div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Turno:</div>
                <div class="detalhes-value">
                    ${parada.turno 
                        ? `<span class="badge badge-info">${parada.turno}</span>`
                        : '<span class="text-muted">Não informado</span>'
                    }
                </div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Hora Início:</div>
                <div class="detalhes-value">${parada.hora_inicio}</div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Hora Fim:</div>
                <div class="detalhes-value">${parada.hora_fim || '--:--'}</div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Duração:</div>
                <div class="detalhes-value">
                    ${parada.duracao_minutos 
                        ? `<strong>${formatDuracao(parada.duracao_minutos)}</strong>`
                        : '<span class="badge badge-warning">Em andamento</span>'
                    }
                </div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Motivo:</div>
                <div class="detalhes-value">
                    <span class="badge badge-motivo badge-${getMotivoClass(parada.motivo)}">
                        ${parada.motivo}
                    </span>
                </div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Operador:</div>
                <div class="detalhes-value">${parada.funcionario_nome || '--'}</div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Status:</div>
                <div class="detalhes-value">
                    <span class="badge badge-${getStatusClass(parada.status)}">
                        ${parada.status}
                    </span>
                </div>
            </div>
            
            ${parada.descricao ? `
                <div class="detalhes-row detalhes-full">
                    <div class="detalhes-label">Descrição:</div>
                    <div class="detalhes-value">${parada.descricao}</div>
                </div>
            ` : ''}
            
            <div class="detalhes-row">
                <div class="detalhes-label">Registrado por:</div>
                <div class="detalhes-value">${parada.usuario_registro || '--'}</div>
            </div>
            
            <div class="detalhes-row">
                <div class="detalhes-label">Data de Registro:</div>
                <div class="detalhes-value">${formatDateTime(parada.data_registro)}</div>
            </div>
        </div>
    `;
    
    modal.style.display = 'flex';
}

function closeDetalhesModal() {
    const modal = document.getElementById('modal-detalhes');
    if (modal) modal.style.display = 'none';
}

// ============================================================================
// FILTROS
// ============================================================================

// ============================================================================
// EXPORTAÇÃO
// ============================================================================

function exportarParadas() {
    // Preparar dados para exportação
    const dados = paradasData.map(parada => ({
        'Data': formatDate(parada.data_parada),
        'Máquina': `${parada.maquina_codigo} - ${parada.maquina_nome}`,
        'Turno': parada.turno || '--',
        'Hora Início': parada.hora_inicio,
        'Hora Fim': parada.hora_fim || '--',
        'Duração (min)': parada.duracao_minutos || '--',
        'Motivo': parada.motivo,
        'Operador': parada.funcionario_nome || '--',
        'Status': parada.status,
        'Descrição': parada.descricao || '--'
    }));
    
    // Converter para CSV
    const csv = convertToCSV(dados);
    
    // Fazer download
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `paradas_${dataLocalISO()}.csv`);
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function convertToCSV(data) {
    if (data.length === 0) return '';
    
    const headers = Object.keys(data[0]);
    const csvRows = [];
    
    // Adicionar cabeçalhos
    csvRows.push(headers.join(';'));
    
    // Adicionar dados
    for (const row of data) {
        const values = headers.map(header => {
            const value = row[header];
            return `"${value}"`;
        });
        csvRows.push(values.join(';'));
    }
    
    return csvRows.join('\n');
}

// ============================================================================
// UTILITÁRIOS
// ============================================================================

function formatDate(dateString) {
    if (!dateString) return '--/--/----';
    const [year, month, day] = dateString.split('-');
    return `${day}/${month}/${year}`;
}

function formatDateTime(dateTimeString) {
    if (!dateTimeString) return '--/--/---- --:--';
    const date = new Date(dateTimeString);
    return date.toLocaleString('pt-BR');
}

function formatDateForInput(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

function formatDuracao(minutos) {
    const horas = Math.floor(minutos / 60);
    const mins = minutos % 60;
    return `${horas}h ${mins}min`;
}

function getMotivoClass(motivo) {
    const classes = {
        'Manutenção': 'warning',
        'Setup': 'primary',
        'Quebra': 'danger',
        'Outros': 'secondary'
    };
    return classes[motivo] || 'secondary';
}

function getStatusClass(status) {
    return status === 'Finalizada' ? 'success' : 'warning';
}

// Função de requisição API (reutilizar do app-base.js ou definir aqui)
async function apiRequest(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    if (data && method !== 'GET') {
        options.body = JSON.stringify(data);
    }
    
    const response = await fetch(url, options);
    
    // Se retornar 401, redirecionar para login
    if (response.status === 401) {
        console.warn('Sessão expirada (401). Redirecionando para login...');
        window.location.href = '/login';
        throw new Error('Sessão expirada');
    }
    
    return await response.json();
}

// Função de notificação (reutilizar do app-base.js ou definir aqui)
function showNotification(message, type = 'info') {
    // Implementação simples
    showPopup(message, type, type === 'error' ? 'Erro' : type === 'success' ? 'Sucesso' : 'Informação');
    console.log(`[${type.toUpperCase()}] ${message}`);
}
