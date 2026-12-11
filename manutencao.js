// Controle de Manutenção - JavaScript

let currentPage = 1;
let totalPages = 1;
let maquinasDisponiveis = [];
let filtrosAtivos = {
    dataInicio: '',
    dataFim: '',
    maquinaId: '',
    status: ''
};
const MACHINE_SETOR = (window.APP_MACHINE_SETOR || '').trim().toUpperCase();

// Detectar se é página POLIJUTA pela URL
const isPolijuta = window.location.pathname.includes('polijuta');
const API_PREFIX = isPolijuta ? '/paradas-polijuta' : '/paradas';

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    inicializarDatas();
    carregarMaquinas();
    carregarTiposManutencao();
    carregarMaquinasParadas();
    carregarEstatisticas();
    carregarManutencoes();
    inicializarEventListeners();
    iniciarAtualizacaoAutomatica();

    // Carregar preventivas
    carregarPreventivas();
});

function inicializarDatas() {
    const hoje = dataLocalISO();
    const primeiroDiaMes = dataLocalISO(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
    
    const filtroDataInicio = document.getElementById('filtro-data-inicio');
    const filtroDataFim = document.getElementById('filtro-data-fim');
    const manutencaoData = document.getElementById('manutencao-data');
    
    if (filtroDataInicio) {
        filtroDataInicio.value = primeiroDiaMes;
        filtrosAtivos.dataInicio = primeiroDiaMes;
    }
    if (filtroDataFim) {
        filtroDataFim.value = hoje;
        filtrosAtivos.dataFim = hoje;
    }
    if (manutencaoData) {
        manutencaoData.value = hoje;
    }
    const manutencaoDataFim = document.getElementById('manutencao-data-fim');
    if (manutencaoDataFim) {
        manutencaoDataFim.value = hoje;
    }
}

function inicializarEventListeners() {
    // Botões principais
    const btnNovaManutencao = document.getElementById('btn-nova-manutencao');
    if (btnNovaManutencao) {
        btnNovaManutencao.addEventListener('click', abrirModalNovaManutencao);
    }
    
    // Botão de nova preventiva
    const btnNovaPreventiva = document.getElementById('btn-nova-preventiva');
    if (btnNovaPreventiva) {
        btnNovaPreventiva.addEventListener('click', abrirModalNovaPreventiva);
    }
    
    // Select de setor no modal de preventiva
    const preventivaSetor = document.getElementById('preventiva-setor');
    if (preventivaSetor) {
        preventivaSetor.addEventListener('change', carregarMaquinasPorSetorPreventiva);
    }
    
    // Modal Preventiva
    const btnFecharPreventiva = document.getElementById('btn-fechar-modal-preventiva');
    const btnCancelarPreventiva = document.getElementById('btn-cancelar-preventiva');
    if (btnFecharPreventiva) {
        btnFecharPreventiva.addEventListener('click', fecharModalPreventiva);
    }
    if (btnCancelarPreventiva) {
        btnCancelarPreventiva.addEventListener('click', fecharModalPreventiva);
    }
    const preventivaForm = document.getElementById('preventiva-form');
    if (preventivaForm) {
        preventivaForm.addEventListener('submit', salvarPreventiva);
        console.log(' Event listener de submit adicionado ao preventiva-form');
    } else {
        console.warn(' Formulário preventiva-form não encontrado');
    }
    
    // Modal Popup
    const btnFecharPopup = document.getElementById('btn-fechar-popup');
    const btnOkPopup = document.getElementById('btn-ok-popup');
    if (btnFecharPopup) {
        btnFecharPopup.addEventListener('click', fecharPopup);
    }
    if (btnOkPopup) {
        btnOkPopup.addEventListener('click', fecharPopup);
    }
    
    // Modal Confirm
    const btnFecharConfirm = document.getElementById('btn-fechar-confirm');
    const btnCancelarConfirm = document.getElementById('btn-cancelar-confirm');
    if (btnFecharConfirm) {
        btnFecharConfirm.addEventListener('click', () => fecharConfirm(false));
    }
    if (btnCancelarConfirm) {
        btnCancelarConfirm.addEventListener('click', () => fecharConfirm(false));
    }
    
    // Filtros
    const btnAplicarFiltros = document.getElementById('btn-aplicar-filtros');
    const btnLimparFiltros = document.getElementById('btn-limpar-filtros');
    if (btnAplicarFiltros) {
        btnAplicarFiltros.addEventListener('click', aplicarFiltros);
    }
    if (btnLimparFiltros) {
        btnLimparFiltros.addEventListener('click', limparFiltros);
    }
    
    // Modal Status Change
    const btnFecharStatusChange = document.getElementById('btn-fechar-status-change');
    const btnCancelarStatusChange = document.getElementById('btn-cancelar-status-change');
    const btnConfirmarStatusChange = document.getElementById('btn-confirmar-status-change');
    if (btnFecharStatusChange) {
        btnFecharStatusChange.addEventListener('click', fecharModalStatusChange);
    }
    if (btnCancelarStatusChange) {
        btnCancelarStatusChange.addEventListener('click', fecharModalStatusChange);
    }
    if (btnConfirmarStatusChange) {
        btnConfirmarStatusChange.addEventListener('click', confirmarMudancaStatus);
    }
    
    // Modal Manutenção
    const btnFecharModal = document.getElementById('btn-fechar-modal');
    const btnCancelarModal = document.getElementById('btn-cancelar-modal');
    const manutencaoForm = document.getElementById('manutencao-form');
    if (btnFecharModal) {
        btnFecharModal.addEventListener('click', fecharModal);
    }
    if (btnCancelarModal) {
        btnCancelarModal.addEventListener('click', fecharModal);
    }
    if (manutencaoForm) {
        manutencaoForm.addEventListener('submit', salvarManutencao);
    }
    
    // Modal Detalhes
    const btnFecharDetalhes = document.getElementById('btn-fechar-detalhes');
    const btnFecharDetalhesFooter = document.getElementById('btn-fechar-detalhes-footer');
    if (btnFecharDetalhes) {
        btnFecharDetalhes.addEventListener('click', fecharModalDetalhes);
    }
    if (btnFecharDetalhesFooter) {
        btnFecharDetalhesFooter.addEventListener('click', fecharModalDetalhes);
    }
    
    // Cálculo automático de duração
    const dataInicio = document.getElementById('manutencao-data');
    const dataFim = document.getElementById('manutencao-data-fim');
    const horaInicio = document.getElementById('manutencao-hora-inicio');
    const horaFim = document.getElementById('manutencao-hora-fim');
    if (dataInicio) {
        dataInicio.addEventListener('change', calcularDuracaoModal);
    }
    if (dataFim) {
        dataFim.addEventListener('change', calcularDuracaoModal);
    }
    if (horaInicio) {
        horaInicio.addEventListener('change', calcularDuracaoModal);
    }
    if (horaFim) {
        horaFim.addEventListener('change', calcularDuracaoModal);
    }
}

// CARREGAMENTO DE DADOS

async function carregarMaquinas() {
    try {
        // RAFIBAG usa endpoint específico para suas máquinas
        const maquinasUrl = isPolijuta ? '/maquinas' : '/maquinas-rafibag';
        const response = await apiRequest(maquinasUrl);
        
        // Suporta resposta no formato { success: true, data: [...] } ou um array direto
        const maquinas = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        
        if (maquinas.length > 0) {
            // Ordenar máquinas por número/código
            const maquinasOrdenadas = [...maquinas].sort((a, b) => {
                const numA = parseInt(a.numero_tear || a.codigo || 0);
                const numB = parseInt(b.numero_tear || b.codigo || 0);
                return numA - numB;
            });
            
            maquinasDisponiveis = maquinasOrdenadas;
            
            // Popular select do filtro
            const selectFiltro = document.getElementById('filtro-maquina');
            if (selectFiltro) {
                selectFiltro.innerHTML = '<option value="">Todas as máquinas</option>';
                maquinasOrdenadas.forEach(maq => {
                    selectFiltro.innerHTML += `<option value="${maq.id}">${maq.numero_tear || maq.nome}</option>`;
                });
            }
            
            // Popular select do modal de manutenção
            const selectModal = document.getElementById('manutencao-maquina');
            if (selectModal) {
                selectModal.innerHTML = '<option value="">Selecione a máquina</option>';
                maquinasOrdenadas.forEach(maq => {
                    selectModal.innerHTML += `<option value="${maq.id}">${maq.numero_tear || maq.nome}</option>`;
                });
            }
            
            // Popular select do modal de preventiva
            const selectPreventiva = document.getElementById('preventiva-maquina');
            if (selectPreventiva) {
                selectPreventiva.innerHTML = '<option value="">Selecione a máquina</option>';
                maquinasOrdenadas.forEach(maq => {
                    selectPreventiva.innerHTML += `<option value="${maq.id}">${maq.numero_tear || maq.nome}</option>`;
                });
                console.log('Select preventiva-maquina populado com', maquinasOrdenadas.length, 'máquinas');
            }
        }
    } catch (error) {
        console.error('Erro ao carregar máquinas:', error);
        showNotification('Erro ao carregar máquinas', 'error');
    }
}

async function carregarTiposManutencao() {
    if (!isPolijuta) return;
    try {
        const response = await apiRequest('/paradas-polijuta/tipos-manutencao');
        if (!response.success) return;
        const select = document.getElementById('manutencao-tipo');
        if (!select) return;
        const valorAtual = select.value;
        select.innerHTML = '<option value="">Selecione o tipo</option>';
        response.data.forEach(tipo => {
            select.innerHTML += `<option value="${tipo}">${tipo}</option>`;
        });
        if (valorAtual) select.value = valorAtual;
    } catch (e) {
        console.error('Erro ao carregar tipos de manutenção:', e);
    }
}

async function carregarMaquinasParadas() {
    try {
        const response = await apiRequest(`${API_PREFIX}?status=Em Andamento`);
        console.log('Resposta máquinas paradas:', response);
        
        const grid = document.getElementById('maquinas-paradas-grid');
        const badge = document.getElementById('badge-paradas-count');
        
        if (response.success && response.paradas && response.paradas.length > 0) {
            // Filtrar máquinas que não estão em manutenção para o alerta
            const maquinasAguardandoManutencao = response.paradas.filter(p => {
                const statusMaquina = p.maquina_status || 'Parada';
                return statusMaquina !== 'Manutenção';
            });
            
            badge.textContent = response.paradas.length;
            badge.classList.remove('badge-success');
            badge.classList.add('badge-danger');
            
            grid.innerHTML = response.paradas.map(parada => {
                const statusMaquina = parada.maquina_status || 'Parada';
                const statusClass = statusMaquina === 'Manutenção' ? 'status-manutencao' : 'status-parada';
                const statusTexto = statusMaquina.toUpperCase();
                
                const tecnico = parada.tecnico || '-';
                
                return `
                <div class="maquina-parada-card" data-parada-id="${parada.id}">
                    <div class="maquina-parada-header">
                        <div class="maquina-numero">
                            <i class="fas fa-exclamation-triangle"></i>
                            ${parada.maquina_codigo || parada.maquina_nome}
                        </div>
                        <div class="maquina-status ${statusClass}">
                            <i class="fas fa-poll"></i>
                            ${statusTexto}
                        </div>
                    </div>
                    <div class="maquina-parada-body">
                        <div class="info-row">
                            <i class="fas fa-clock"></i>
                            <span>Início: ${parada.hora_inicio}</span>
                        </div>
                        <div class="info-row">
                            <i class="fas fa-hourglass-half"></i>
                            <span>Parado há: ${calcularTempoParado(parada.data_parada, parada.hora_inicio)}</span>
                        </div>
                        <div class="info-row">
                            <i class="fas fa-tools"></i>
                            <span>${parada.descricao || 'Sem descrição'}</span>
                        </div>
                        <div class="info-row">
                            <i class="fas fa-user-alt"></i>
                            <span>Técnico: ${tecnico}</span>
                        </div>
                    </div>
                    <div class="maquina-parada-footer">
                        <button class="btn btn-sm btn-danger" onclick="deletarManutencao(${parada.id})" title="Excluir chamado">
                            <i class="fas fa-trash"></i>
                        </button>
                        <button class="btn btn-sm btn-warning" onclick="toggleMachineStatusManutencao(${parada.maquina_id}, '${statusMaquina}', '${(parada.maquina_codigo || parada.maquina_nome || '').replace(/'/g, '\\\'')}')" title="Alterar status">
                            <i class="fas fa-power-off"></i>
                            Status
                        </button>
                        <button class="btn btn-sm btn-primary" onclick="editarManutencao(${parada.id})">
                            <i class="fas fa-edit"></i>
                            Editar
                        </button>
                    </div>
                </div>
            `;
            }).join('');
            
            // Mostrar alerta apenas se houver máquinas aguardando manutenção
            if (maquinasAguardandoManutencao.length > 0) {
                mostrarAlertaParadas(maquinasAguardandoManutencao.length);
            } else {
                document.getElementById('alert-section').innerHTML = '';
            }
        } else {
            badge.textContent = '0';
            badge.classList.remove('badge-danger');
            badge.classList.add('badge-success');
            grid.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-check-circle"></i>
                    <p>Nenhuma máquina parada no momento</p>
                </div>
            `;
            
            // Remover alerta
            document.getElementById('alert-section').innerHTML = '';
        }
    } catch (error) {
        console.error('Erro ao carregar máquinas paradas:', error);
    }
}

function mostrarAlertaParadas(quantidade) {
    const alertSection = document.getElementById('alert-section');
    alertSection.innerHTML = `
        <div class="alert alert-danger">
            <div class="alert-icon">
                <i class="fas fa-exclamation-triangle"></i>
            </div>
            <div class="alert-content">
                <strong>Atenção!</strong> 
                Existem ${quantidade} máquina(s) parada(s) aguardando manutenção.
            </div>
        </div>
    `;
}

async function carregarEstatisticas() {
    try {
        const dataInicio = document.getElementById('filtro-data-inicio').value;
        const dataFim = document.getElementById('filtro-data-fim').value;
        
        const response = await apiRequest(`${API_PREFIX}/estatisticas?data_inicio=${dataInicio}&data_fim=${dataFim}`);
        
        if (response.success && response.data && response.data.resumo) {
            const stats = response.data.resumo;
            
            // Máquinas paradas agora (em andamento)
            const paradasAndamento = stats.paradas_andamento || 0;
            document.getElementById('stat-paradas-agora').textContent = paradasAndamento;
            
            // Calcular tempo total em andamento das máquinas paradas agora
            const paradasEmAndamento = await apiRequest(`${API_PREFIX}?status=Em Andamento`);
            let tempoTotalEmAndamento = 0;
            if (paradasEmAndamento.success && paradasEmAndamento.paradas) {
                paradasEmAndamento.paradas.forEach(parada => {
                    const minutos = calcularMinutosParado(parada.data_parada, parada.hora_inicio);
                    tempoTotalEmAndamento += minutos;
                });
            }
            document.getElementById('stat-tempo-parado-total').textContent = 
                formatarTempo(tempoTotalEmAndamento);
            
            // Em manutenção (máquinas com status manutenção que estão em andamento)
            const maquinasUrl = isPolijuta ? '/maquinas' : '/maquinas-rafibag';
            const maquinasManutencao = await apiRequest(maquinasUrl);
            let emManutencao = 0;
            if (maquinasManutencao) {
                const maquinas = Array.isArray(maquinasManutencao) ? maquinasManutencao : 
                                (maquinasManutencao.data ? maquinasManutencao.data : []);
                emManutencao = maquinas.filter(m => m.status === 'Manutenção').length;
            }
            document.getElementById('stat-em-manutencao').textContent = emManutencao;
            
            // Concluídas hoje
            const hoje = dataLocalISO();
            const responseHoje = await apiRequest(`${API_PREFIX}/estatisticas?data_inicio=${hoje}&data_fim=${hoje}`);
            const concluidasHoje = responseHoje.success && responseHoje.data ? responseHoje.data.resumo.paradas_finalizadas : 0;
            document.getElementById('stat-concluidas-hoje').textContent = concluidasHoje;
            document.getElementById('stat-manutencoes-hoje').textContent = concluidasHoje;
            
            // Tempo médio (calculado a partir do tempo total / paradas finalizadas)
            const tempoMedio = stats.paradas_finalizadas > 0 ? Math.round(stats.tempo_total_minutos / stats.paradas_finalizadas) : 0;
            document.getElementById('stat-tempo-medio').textContent = tempoMedio.toLocaleString('pt-BR') + ' min';
            
            // Total no período
            document.getElementById('stat-total-periodo').textContent = stats.total_paradas || 0;
            document.getElementById('stat-tempo-total-periodo').textContent = 
                stats.tempo_total_horas.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + 'h';
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
        showNotification('Erro ao carregar estatísticas', 'error');
    }
}

// Função auxiliar para calcular minutos de uma parada em andamento
function calcularMinutosParado(dataParada, horaInicio) {
    try {
        const dataHoraInicio = new Date(`${dataParada}T${horaInicio}`);
        const agora = new Date();
        const diffMs = agora - dataHoraInicio;
        return Math.floor(diffMs / (1000 * 60));
    } catch (error) {
        return 0;
    }
}

async function carregarManutencoes(page = 1) {
    try {
        currentPage = page;
        const tbody = document.getElementById('manutencoes-tbody');

        if (page === 1) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="9" class="loading-row">
                        <i class="fas fa-spinner fa-spin"></i>
                        Carregando dados...
                    </td>
                </tr>
            `;
        }

        const params = new URLSearchParams({
            page: page,
            per_page: 10
        });
        
        if (filtrosAtivos.dataInicio) params.append('data_inicio', filtrosAtivos.dataInicio);
        if (filtrosAtivos.dataFim) params.append('data_fim', filtrosAtivos.dataFim);
        if (filtrosAtivos.maquinaId) params.append('maquina_id', filtrosAtivos.maquinaId);
        if (filtrosAtivos.status) params.append('status', filtrosAtivos.status);
        
        const response = await apiRequest(`${API_PREFIX}?${params}`);
        console.log('Resposta manutenções:', response);
        
        if (response.success && response.paradas) {
            totalPages = response.pages || 1;

            if (page === 1 && response.paradas.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="9" class="empty-row">
                            <i class="fas fa-inbox"></i>
                            Nenhuma manutenção encontrada
                        </td>
                    </tr>
                `;
            } else {
                if (page === 1) tbody.innerHTML = '';
                tbody.insertAdjacentHTML('beforeend', response.paradas.map(item => {
                    const dataFim = item.data_fim || null;
                    let horaFim = item.hora_fim || '-';
                    let duracao = '-';
                    
                    if (item.status === 'Em Andamento') {
                        // Parada em andamento - calcular duração atual
                        horaFim = '<span style="color: #f39c12;"><i class="fas fa-clock"></i> Em andamento</span>';
                        duracao = calcularTempoParado(item.data_parada, item.hora_inicio);
                    } else {
                        // Parada finalizada - usar duração do banco
                        duracao = formatarDuracao(item.duracao_minutos);
                    }
                    
                    return `
                        <tr>
                            <td>
                                <strong>${item.maquina_codigo || item.maquina_nome}</strong>
                            </td>
                            <td>${formatarData(item.data_parada)}</td>
                            <td>${dataFim ? formatarData(dataFim) : '-'}</td>
                            <td>${item.hora_inicio}</td>
                            <td>${horaFim}</td>
                            <td>${duracao}</td>
                            <td>
                                <span class="badge ${item.status === 'Finalizada' ? 'badge-success' : 'badge-warning'}">
                                    ${item.status}
                                </span>
                            </td>
                            <td class="table-actions">
                                <button class="btn-icon btn-view" onclick="verDetalhes(${item.id})" title="Ver detalhes">
                                    <i class="fas fa-eye"></i>
                                </button>
                                <button class="btn-icon btn-edit" onclick="editarManutencao(${item.id})" title="Editar">
                                    <i class="fas fa-edit"></i>
                                </button>
                                <button class="btn-icon btn-delete" onclick="deletarManutencao(${item.id})" title="Excluir">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </td>
                        </tr>
                    `;
                }).join(''));
            }

            // Atualizar informações e botão carregar mais
            const exibindo = tbody.querySelectorAll('tr').length;
            atualizarInfoTabela(response.total, exibindo);
            renderizarCarregarMais(response.total, exibindo);
        }
    } catch (error) {
        console.error('Erro ao carregar manutenções:', error);
        showNotification('Erro ao carregar manutenções', 'error');
    }
}

// ==================== FILTROS ====================

function aplicarFiltros() {
    const dataInicio = document.getElementById('filtro-data-inicio');
    const dataFim = document.getElementById('filtro-data-fim');
    const maquina = document.getElementById('filtro-maquina');
    const status = document.getElementById('filtro-status');
    
    if (dataInicio) filtrosAtivos.dataInicio = dataInicio.value;
    if (dataFim) filtrosAtivos.dataFim = dataFim.value;
    if (maquina) filtrosAtivos.maquinaId = maquina.value;
    if (status) filtrosAtivos.status = status.value;
    
    carregarManutencoes(1);
    carregarEstatisticas();
}

function limparFiltros() {
    const hoje = dataLocalISO();
    const primeiroDia = dataLocalISO(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
    
    const dataInicio = document.getElementById('filtro-data-inicio');
    const dataFim = document.getElementById('filtro-data-fim');
    const maquina = document.getElementById('filtro-maquina');
    const status = document.getElementById('filtro-status');
    
    if (dataInicio) dataInicio.value = primeiroDia;
    if (dataFim) dataFim.value = hoje;
    if (maquina) maquina.value = '';
    if (status) status.value = '';
    
    filtrosAtivos = {
        dataInicio: primeiroDia,
        dataFim: hoje,
        maquinaId: '',
        status: ''
    };
    
    carregarManutencoes(1);
    carregarEstatisticas();
}

//  MODAL MANUTENÇÃO 

function abrirModalNovaManutencao() {
    const modalTitle = document.getElementById('modal-manutencao-title');
    const form = document.getElementById('manutencao-form');
    const id = document.getElementById('manutencao-id');
    const data = document.getElementById('manutencao-data');
    const horaInicio = document.getElementById('manutencao-hora-inicio');
    const horaFim = document.getElementById('manutencao-hora-fim');
    const duracao = document.getElementById('manutencao-duracao');
    const modal = document.getElementById('modal-manutencao');
    
    if (modalTitle) {
        modalTitle.innerHTML = `
            <i class="fas fa-plus"></i>
            Nova Manutenção
        `;
    }
    
    if (form) form.reset();
    if (id) id.value = '';
    
    const hoje = dataLocalISO();
    const agora = new Date().toTimeString().slice(0, 5);
    
    if (data) data.value = hoje;
    const dataFimEl = document.getElementById('manutencao-data-fim');
    if (dataFimEl) dataFimEl.value = hoje;
    if (horaInicio) horaInicio.value = agora;
    if (horaFim) horaFim.value = '';
    if (duracao) duracao.value = '';

    const descTextarea = document.getElementById('manutencao-descricao');
    const descReadonly = document.getElementById('manutencao-descricao-readonly');
    if (descTextarea) { descTextarea.style.display = ''; descTextarea.setAttribute('required', ''); }
    if (descReadonly) descReadonly.style.display = 'none';
    const descServicoEl = document.getElementById('manutencao-descricao-servico');
    if (descServicoEl) descServicoEl.value = '';

    if (modal) modal.style.display = 'flex';
}

async function editarManutencao(id) {
    try {
        const response = await apiRequest(`${API_PREFIX}/${id}`);
        
        if (response.success && response.data) {
            const parada = response.data;
            
            document.getElementById('modal-manutencao-title').innerHTML = `
                <i class="fas fa-edit"></i>
                Editar Manutenção
            `;
            
            document.getElementById('manutencao-id').value = parada.id;
            document.getElementById('manutencao-maquina').value = parada.maquina_id;
            document.getElementById('manutencao-data').value = parada.data_parada;
            const dataFimEl = document.getElementById('manutencao-data-fim');
            if (dataFimEl) dataFimEl.value = parada.data_fim || '';
            document.getElementById('manutencao-hora-inicio').value = parada.hora_inicio;
            document.getElementById('manutencao-hora-fim').value = parada.hora_fim || '';
            // Descrição do problema: somente leitura ao editar
            const descTextarea = document.getElementById('manutencao-descricao');
            const descReadonly = document.getElementById('manutencao-descricao-readonly');
            if (descTextarea && descReadonly) {
                descTextarea.value = parada.descricao || '';
                descReadonly.textContent = parada.descricao || '';
                descTextarea.style.display = 'none';
                descReadonly.style.display = 'block';
                descTextarea.removeAttribute('required');
            }

            // Descrição do serviço
            const descServicoEl = document.getElementById('manutencao-descricao-servico');
            if (descServicoEl) descServicoEl.value = parada.descricao_servico || '';

            const tipoSelect = document.getElementById('manutencao-tipo');
            // garantir que a opção existe antes de selecionar
            if (parada.tipo_manutencao && tipoSelect) {
                if (![...tipoSelect.options].some(o => o.value === parada.tipo_manutencao)) {
                    tipoSelect.innerHTML += `<option value="${parada.tipo_manutencao}">${parada.tipo_manutencao}</option>`;
                }
                tipoSelect.value = parada.tipo_manutencao;
            }
            document.getElementById('manutencao-pecas').value = parada.num_pecas || '';
            document.getElementById('manutencao-tecnico').value = parada.tecnico || '';
            
            calcularDuracaoModal();
            document.getElementById('modal-manutencao').style.display = 'flex';
        }
    } catch (error) {
        console.error('Erro ao carregar manutenção:', error);
        showNotification('Erro ao carregar dados da manutenção', 'error');
    }
}

async function salvarManutencao(e) {
    e.preventDefault();
    
    const id = document.getElementById('manutencao-id').value;
    const maquinaId = document.getElementById('manutencao-maquina').value;
    const data = document.getElementById('manutencao-data').value;
    const horaInicio = document.getElementById('manutencao-hora-inicio').value;
    const dataFimEl = document.getElementById('manutencao-data-fim');
    const dataFim = dataFimEl ? dataFimEl.value : '';
    const horaFim = document.getElementById('manutencao-hora-fim').value;
    const descricao = document.getElementById('manutencao-descricao').value;
    const descricaoServico = (document.getElementById('manutencao-descricao-servico') || {}).value || '';
    const tipo = document.getElementById('manutencao-tipo').value;
    const pecas = document.getElementById('manutencao-pecas').value;
    const tecnico = document.getElementById('manutencao-tecnico').value;
    
    if (!maquinaId || !data || !horaInicio || !descricao || !tipo) {
        showNotification('Preencha todos os campos obrigatórios', 'warning');
        return;
    }
    
    const dados = {
        maquina_id: parseInt(maquinaId),
        data_parada: data,
        data_fim: dataFim || null,
        hora_inicio: horaInicio,
        hora_fim: horaFim || null,
        motivo: 'Manutenção',
        descricao: descricao,
        descricao_servico: descricaoServico || null,
        tipo_manutencao: tipo || null,
        tecnico: tecnico || null,
        num_pecas: pecas || null
    };
    
    try {
        const method = id ? 'PUT' : 'POST';
        const url = id ? `${API_PREFIX}/${id}` : API_PREFIX;
        
        const response = await apiRequest(url, {
            method: method,
            body: JSON.stringify(dados)
        });
        
        if (response.success) {
            showNotification(
                id ? 'Manutenção atualizada com sucesso' : 'Manutenção registrada com sucesso',
                'success'
            );
            fecharModal();
            carregarManutencoes(currentPage);
            carregarMaquinasParadas();
            carregarEstatisticas();
        } else {
            showNotification(response.message || 'Erro ao salvar manutenção', 'error');
        }
    } catch (error) {
        console.error('Erro ao salvar manutenção:', error);
        showNotification('Erro ao salvar manutenção', 'error');
    }
}

// Variáveis globais para controle do modal de mudança de status
let statusChangeData = {
    maquinaId: null,
    maquinaNome: null,
    currentStatus: null,
    newStatus: null,
    paradaAtual: null
};

async function toggleMachineStatusManutencao(maquinaId, currentStatus, maquinaNome = '') {
    // Ciclo: Parada → Manutenção → Operando
    console.log('Status atual recebido:', currentStatus);
    
    let newStatus;
    
    // Normalizar o status recebido
    // Se não vier status ou vier "Operando" (erro), assume "Parada"
    const statusAtual = currentStatus && currentStatus !== 'Operando' ? currentStatus : 'Parada';
    
    if (statusAtual === 'Parada') {
        newStatus = 'Manutenção';
    } else if (statusAtual === 'Manutenção') {
        newStatus = 'Operando';
    } else {
        // Fallback - assume que está parada e vai para manutenção
        newStatus = 'Manutenção';
    }
    
    console.log('Status normalizado:', statusAtual);
    console.log('Novo status:', newStatus);
    
    // Se for mudar para Operando, precisa validar campos obrigatórios
    if (newStatus === 'Operando') {
        try {
            // Buscar parada em andamento desta máquina
            console.log('🔍 Buscando parada com:', `${API_PREFIX}?status=Em Andamento&maquina_id=${maquinaId}`);
            const response = await apiRequest(`${API_PREFIX}?status=Em Andamento&maquina_id=${maquinaId}`);
            
            console.log('📦 Resposta da API:', response);
            
            if (response.success && response.paradas && response.paradas.length > 0) {
                const parada = response.paradas[0];
                console.log('✅ Parada encontrada:', parada);
                
                console.log('📝 Campos da parada - descricao:', parada.descricao, 'tecnico:', parada.tecnico, 'descricao_servico:', parada.descricao_servico);

                // Verificar campos obrigatórios
                const camposFaltando = [];
                if (!parada.tecnico || parada.tecnico.trim() === '') {
                    console.log('❌ Técnico responsável vazio ou ausente');
                    camposFaltando.push('Técnico Responsável');
                }
                if (!parada.descricao_servico || parada.descricao_servico.trim() === '') {
                    console.log('❌ Descrição do serviço vazia ou ausente');
                    camposFaltando.push('Descrição do Serviço Realizado');
                }
                
                console.log('Campos faltando:', camposFaltando);
                
                if (camposFaltando.length > 0) {
                    // Mostrar mensagem de erro clara
                    let mensagemErro = `<strong>Não é possível colocar a máquina em operação!</strong><br><br>`;
                    mensagemErro += `Os seguintes campos obrigatórios não foram preenchidos:<br><br>`;
                    mensagemErro += `<ul style="margin: 0.5rem 0 0 1.5rem; text-align: left;">`;
                    camposFaltando.forEach(campo => {
                        mensagemErro += `<li>${campo}</li>`;
                    });
                    mensagemErro += `</ul><br>`;
                    mensagemErro += `<strong>Por favor</strong>, edite a manutenção e preencha todos os campos obrigatórios antes de colocar a máquina em operação.`;
                    
                    // Mostrar popup de erro
                    showPopup(mensagemErro, 'error', 'Campos Obrigatórios Não Preenchidos');
                    
                    return;
                }
                
                // Campos OK, pode prosseguir
                statusChangeData = {
                    maquinaId,
                    maquinaNome: parada.maquina_codigo || parada.maquina_nome || maquinaNome || `Máquina ${maquinaId}`,
                    currentStatus: statusAtual,
                    newStatus,
                    paradaAtual: parada,
                    camposFaltando: []
                };
            } else {
                // Não tem parada em andamento, pode prosseguir
                statusChangeData = {
                    maquinaId,
                    maquinaNome: maquinaNome || `Máquina ${maquinaId}`,
                    currentStatus: statusAtual,
                    newStatus,
                    paradaAtual: null,
                    camposFaltando: []
                };
            }
        } catch (error) {
            console.error('Erro ao verificar parada:', error);
            // Em caso de erro, prosseguir com confirmação simples
            statusChangeData = {
                maquinaId,
                maquinaNome: maquinaNome || `Máquina ${maquinaId}`,
                currentStatus: statusAtual,
                newStatus,
                paradaAtual: null,
                camposFaltando: []
            };
        }
    } else {
        // Para outros status, apenas confirmar
        statusChangeData = {
            maquinaId,
            maquinaNome: maquinaNome || `Máquina ${maquinaId}`,
            currentStatus: statusAtual,
            newStatus,
            paradaAtual: null,
            camposFaltando: []
        };
    }
    
    // Mostrar modal de confirmação
    console.log('Dados preparados para mudança de status:', statusChangeData);
    mostrarModalStatusChange();
}

function mostrarModalStatusChange(comAviso = false) {
    console.log('Abrindo modal de mudança de status, comAviso:', comAviso);
    
    const modal = document.getElementById('modal-status-change');
    const maquinaNomeEl = document.getElementById('status-maquina-nome');
    const statusAtualEl = document.getElementById('status-atual');
    const statusNovoEl = document.getElementById('status-novo');
    const warningEl = document.getElementById('status-validation-warnings');
    const warningMsgEl = document.getElementById('status-validation-message');
    const btnConfirmar = document.getElementById('btn-confirmar-status-change');
    
    if (!modal) {
        console.error('Modal não encontrado: modal-status-change');
        return;
    }
    
    // Preencher dados
    maquinaNomeEl.textContent = statusChangeData.maquinaNome;
    statusAtualEl.textContent = statusChangeData.currentStatus;
    statusNovoEl.textContent = statusChangeData.newStatus;
    
    // Aplicar classes de cor ao novo status
    statusNovoEl.className = 'status-badge';
    if (statusChangeData.newStatus === 'Operando') {
        statusNovoEl.classList.add('status-success');
    } else if (statusChangeData.newStatus === 'Manutenção') {
        statusNovoEl.classList.add('status-warning');
    } else {
        statusNovoEl.classList.add('status-danger');
    }
    
    // Mostrar/esconder aviso e desabilitar botão se necessário
    if (comAviso && statusChangeData.camposFaltando && statusChangeData.camposFaltando.length > 0) {
        warningMsgEl.innerHTML = `
            <strong>Não é possível alterar para "Operando"</strong><br>
            Os seguintes campos obrigatórios não foram preenchidos:<br>
            <ul style="margin: 0.5rem 0 0 1.5rem;">
                ${statusChangeData.camposFaltando.map(campo => `<li>${campo}</li>`).join('')}
            </ul>
            <br>
            Por favor, edite a manutenção e preencha esses campos antes de colocar a máquina em operação.
        `;
        warningEl.style.display = 'block';
        btnConfirmar.disabled = true;
        btnConfirmar.style.opacity = '0.5';
        btnConfirmar.style.cursor = 'not-allowed';
    } else {
        warningEl.style.display = 'none';
        btnConfirmar.disabled = false;
        btnConfirmar.style.opacity = '1';
        btnConfirmar.style.cursor = 'pointer';
    }
    
    // Mostrar modal
    modal.style.display = 'flex';
    console.log('Modal de mudança de status exibido');
}

function fecharModalStatusChange() {
    const modal = document.getElementById('modal-status-change');
    modal.style.display = 'none';
    statusChangeData = {
        maquinaId: null,
        maquinaNome: null,
        currentStatus: null,
        newStatus: null,
        paradaAtual: null
    };
}

// Fechar modal com a tecla Esc
document.addEventListener('keydown', function(event) {
    const modal = document.getElementById('modal-status-change');
    if (event.key === 'Escape' && modal && modal.style.display === 'flex') {
        fecharModalStatusChange();
    }
});

async function confirmarMudancaStatus() {
    try {
        // Usar endpoint correto baseado no contexto (RAFIBAG ou POLIJUTA)
        const statusEndpoint = isPolijuta 
            ? `/maquinas/${statusChangeData.maquinaId}/status`
            : `/maquinas-rafibag/${statusChangeData.maquinaId}/status`;
        
        console.log('Alterando status da máquina:', {
            maquinaId: statusChangeData.maquinaId,
            statusAtual: statusChangeData.currentStatus,
            novoStatus: statusChangeData.newStatus,
            endpoint: statusEndpoint,
            isPolijuta: isPolijuta
        });
        
        const response = await apiRequest(statusEndpoint, {
            method: 'PUT',
            body: JSON.stringify({ status: statusChangeData.newStatus })
        });
        
        console.log('📥 Resposta da API:', response);
        
        if (response.success) {
            console.log('✅ Status alterado com sucesso para:', statusChangeData.newStatus);
            showNotification(`Status alterado para: ${statusChangeData.newStatus}`, 'success');
            
            // Se mudou para Operando, finalizar a parada correspondente
            if (statusChangeData.newStatus === 'Operando') {
                await finalizarParadaPorMaquina(statusChangeData.maquinaId);
            }
            
            fecharModalStatusChange();
            carregarMaquinasParadas();
            carregarEstatisticas();
        } else {
            throw new Error(response.error || 'Erro ao alterar status');
        }
        
    } catch (error) {
        console.error('❌ Erro ao alterar status:', error);
        console.error('Stack trace:', error.stack);
        showNotification(error.message || 'Erro ao alterar status', 'error');
    }
}

async function finalizarParadaPorMaquina(maquinaId) {
    try {
        // Buscar parada em andamento desta máquina
        const response = await apiRequest(`${API_PREFIX}?status=Em Andamento&maquina_id=${maquinaId}`);
        
        if (response.success && response.paradas && response.paradas.length > 0) {
            const parada = response.paradas[0]; // Pegar a mais recente
            const agora = new Date();
            const horaFim = agora.toTimeString().slice(0, 5);
            
            // Finalizar a parada
            await apiRequest(`${API_PREFIX}/${parada.id}/finalizar`, {
                method: 'PUT',
                body: JSON.stringify({ hora_fim: horaFim })
            });
        }
    } catch (error) {
        console.error('Erro ao finalizar parada:', error);
        // Não mostrar erro ao usuário, pois é operação secundária
    }
}

async function finalizarManutencao(id) {
    const confirmado = await showConfirm('Deseja finalizar esta manutenção?', 'warning', 'Finalizar Manutenção');
    if (!confirmado) {
        return;
    }
    
    try {
        const agora = new Date();
        const horaFim = agora.toTimeString().slice(0, 5);
        
        const response = await apiRequest(`${API_PREFIX}/${id}/finalizar`, {
            method: 'PUT',
            body: JSON.stringify({ hora_fim: horaFim })
        });
        
        if (response.success) {
            showNotification('Manutenção finalizada com sucesso', 'success');
            carregarManutencoes(currentPage);
            carregarMaquinasParadas();
            carregarEstatisticas();
        } else {
            showNotification(response.message || 'Erro ao finalizar manutenção', 'error');
        }
    } catch (error) {
        console.error('Erro ao finalizar manutenção:', error);
        showNotification('Erro ao finalizar manutenção', 'error');
    }
}

async function deletarManutencao(id) {
    const confirmado = await showConfirm(
        'Tem certeza que deseja excluir esta manutenção?<br><br><strong>Esta ação não pode ser desfeita!</strong>',
        'danger',
        'Excluir Manutenção'
    );
    if (!confirmado) {
        return;
    }
    
    try {
        const deleteUrl = `${API_PREFIX}/${id}`;
        console.log('🗑️ Tentando excluir manutenção:', {
            id: id,
            url: deleteUrl,
            method: 'DELETE',
            API_PREFIX: API_PREFIX
        });
        
        const response = await apiRequest(deleteUrl, {
            method: 'DELETE'
        });
        
        console.log('📋 Resposta da exclusão:', response);
        
        if (response.success) {
            showNotification('Manutenção excluída com sucesso', 'success');
            carregarManutencoes(currentPage);
            carregarMaquinasParadas();
            carregarEstatisticas();
        } else {
            showNotification(response.message || 'Erro ao excluir manutenção', 'error');
        }
    } catch (error) {
        console.error('❌ Erro ao excluir manutenção:', error);
        showNotification('Erro ao excluir manutenção', 'error');
    }
}

function fecharModal() {
    const modal = document.getElementById('modal-manutencao');
    const form = document.getElementById('manutencao-form');
    if (modal) modal.style.display = 'none';
    if (form) form.reset();
}

function fecharModalPreventiva() {
    const modal = document.getElementById('modal-preventiva');
    const form = document.getElementById('preventiva-form');
    const preventivaNumeroInput = document.getElementById('preventiva-numero');
    
    if (modal) modal.style.display = 'none';
    if (form) form.reset();
    
    // Reabilitar campo de número ao fechar
    if (preventivaNumeroInput) {
        preventivaNumeroInput.disabled = false;
    }
}

//  MODAL DETALHES 

async function verDetalhes(id) {
    try {
        const response = await apiRequest(`${API_PREFIX}/${id}`);
        
        if (response.success && response.data) {
            const parada = response.data;
            
            let obs = {};
            try {
                obs = JSON.parse(parada.observacoes || '{}');
            } catch (e) {
                console.log('Sem observações estruturadas');
            }
            
            const content = `
                <div class="detalhes-grid">
                    <div class="detalhe-item">
                        <label>Máquina:</label>
                        <value><strong>${parada.maquina_codigo || parada.maquina_nome}</strong></value>
                    </div>
                    <div class="detalhe-item">
                        <label>Status:</label>
                        <value>
                            <span class="badge ${parada.status === 'Finalizada' ? 'badge-success' : 'badge-warning'}">
                                ${parada.status}
                            </span>
                        </value>
                    </div>
                    <div class="detalhe-item">
                        <label>Data Início:</label>
                        <value>${formatarData(parada.data_parada)}</value>
                    </div>
                    <div class="detalhe-item">
                        <label>Data Fim:</label>
                        <value>${parada.data_fim ? formatarData(parada.data_fim) : '-'}</value>
                    </div>
                    <div class="detalhe-item">
                        <label>Hora Início:</label>
                        <value>${parada.hora_inicio}</value>
                    </div>
                    <div class="detalhe-item">
                        <label>Hora Fim:</label>
                        <value>${parada.hora_fim || 'Em andamento'}</value>
                    </div>
                    <div class="detalhe-item">
                        <label>Duração:</label>
                        <value>${formatarDuracao(parada.duracao_minutos)}</value>
                    </div>
                    <div class="detalhe-item full-width">
                        <label>Tipo de Manutenção:</label>
                        <value>${parada.tipo_manutencao || '-'}</value>
                    </div>
                    <div class="detalhe-item full-width">
                        <label>Descrição do Problema:</label>
                        <value>${parada.descricao || '-'}</value>
                    </div>
                    <div class="detalhe-item full-width">
                        <label>Descrição do Serviço:</label>
                        <value>${parada.descricao_servico || '-'}</value>
                    </div>
                    <div class="detalhe-item full-width">
                        <label>Peças Utilizadas:</label>
                        <value>${parada.num_pecas || '-'}</value>
                    </div>
                    <div class="detalhe-item full-width">
                        <label>Técnico Responsável:</label>
                        <value>${parada.tecnico || '-'}</value>
                    </div>
                </div>
            `;
            
            document.getElementById('detalhes-content').innerHTML = content;
            document.getElementById('modal-detalhes').style.display = 'flex';
        }
    } catch (error) {
        console.error('Erro ao carregar detalhes:', error);
        showNotification('Erro ao carregar detalhes', 'error');
    }
}

function fecharModalDetalhes() {
    const modal = document.getElementById('modal-detalhes');
    if (modal) modal.style.display = 'none';
}

// ==================== UTILITÁRIOS ====================

function calcularDuracaoModal() {
    const dataInicioEl = document.getElementById('manutencao-data');
    const dataFimEl = document.getElementById('manutencao-data-fim');
    const horaInicioEl = document.getElementById('manutencao-hora-inicio');
    const horaFimEl = document.getElementById('manutencao-hora-fim');
    const duracaoEl = document.getElementById('manutencao-duracao');
    
    if (!dataInicioEl || !horaInicioEl || !horaFimEl || !duracaoEl) return;
    
    const dataInicio = dataInicioEl.value;
    const dataFim = dataFimEl ? dataFimEl.value : '';
    const horaInicio = horaInicioEl.value;
    const horaFim = horaFimEl.value;
    
    if (dataInicio && horaInicio && horaFim) {
        const inicio = new Date(`${dataInicio}T${horaInicio}`);
        const fimDate = dataFim || dataInicio;
        let fim = new Date(`${fimDate}T${horaFim}`);
        
        // Se fim estiver antes do início, assume virada de dia
        if (fim < inicio) {
            fim.setDate(fim.getDate() + 1);
        }
        
        const minutos = Math.round((fim - inicio) / 1000 / 60);
        duracaoEl.value = formatarDuracao(minutos);
    } else {
        duracaoEl.value = '';
    }
}

function calcularTempoParado(data, horaInicio) {
    try {
        const inicio = new Date(`${data}T${horaInicio}`);
        const agora = new Date();
        const diff = Math.floor((agora - inicio) / 1000 / 60);
        
        return formatarDuracao(diff);
    } catch (e) {
        return '-';
    }
}

function formatarDuracao(minutos) {
    if (!minutos || minutos < 0) return '-';
    
    const horas = Math.floor(minutos / 60);
    const mins = minutos % 60;
    
    if (horas > 0) {
        return `${horas}h ${mins}min`;
    }
    return `${mins}min`;
}

function parseObservacoes(obsString) {
    try {
        return JSON.parse(obsString || '{}');
    } catch (e) {
        return {};
    }
}

function formatarTempo(minutos) {
    if (!minutos || minutos < 0) return '0 minutos';
    
    const horas = Math.floor(minutos / 60);
    const mins = minutos % 60;
    
    if (horas > 0) {
        return `${horas}h ${mins}min`;
    }
    return `${mins} minutos`;
}

function formatarData(data) {
    if (!data) return '-';
    const [ano, mes, dia] = data.split('-');
    return `${dia}/${mes}/${ano}`;
}

function atualizarInfoTabela(total, exibindo) {
    document.getElementById('table-info-text').textContent = 
        `Mostrando ${exibindo} de ${total} registro${total !== 1 ? 's' : ''}`;
}

function renderizarCarregarMais(total, exibindo) {
    const container = document.getElementById('pagination');
    if (exibindo >= total) {
        container.innerHTML = '';
        return;
    }
    container.innerHTML = `
        <button class="page-btn" onclick="carregarManutencoes(${currentPage + 1})">
            <i class="fas fa-chevron-down"></i> Carregar mais
        </button>
    `;
}

function iniciarAtualizacaoAutomatica() {
    // Atualizar máquinas paradas a cada 30 segundos
    setInterval(() => {
        carregarMaquinasParadas();
        carregarEstatisticas();
    }, 30000);
}

// Fechar modais ao clicar fora
window.onclick = function(event) {
    const modalManutencao = document.getElementById('modal-manutencao');
    const modalDetalhes = document.getElementById('modal-detalhes');
    const modalPopup = document.getElementById('modal-popup');
    const modalConfirm = document.getElementById('modal-confirm');
    
    if (event.target === modalManutencao) {
        fecharModal();
    }
    if (event.target === modalDetalhes) {
        fecharModalDetalhes();
    }
    if (event.target === modalPopup) {
        fecharPopup();
    }
    if (event.target === modalConfirm) {
        fecharConfirm(false);
    }
};

// Fechar modais com a tecla ESC
window.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        fecharModal();
        fecharModalDetalhes();
        fecharPopup();
        fecharConfirm(false);
    }
});

// ==================== POPUP GENÉRICO ====================

function showPopup(mensagem, tipo = 'info', titulo = null) {
    const modal = document.getElementById('modal-popup');
    const header = document.getElementById('popup-header');
    const icon = document.getElementById('popup-icon');
    const titleText = document.getElementById('popup-title-text');
    const message = document.getElementById('popup-message');
    const btnOk = document.getElementById('btn-ok-popup');
    
    if (!modal) {
        console.error('Modal de popup não encontrado');
        return;
    }
    
    // Resetar classes
    header.className = 'modal-header';
    icon.className = 'fas';
    btnOk.className = 'btn';
    
    // Configurar baseado no tipo
    switch (tipo) {
        case 'error':
        case 'danger':
            header.style.background = 'linear-gradient(135deg, #e74c3c 0%, #c0392b 100%)';
            icon.classList.add('fa-exclamation-circle');
            btnOk.classList.add('btn-danger');
            titleText.textContent = titulo || 'Erro';
            break;
        case 'warning':
            header.style.background = 'linear-gradient(135deg, #f39c12 0%, #d68910 100%)';
            icon.classList.add('fa-exclamation-triangle');
            btnOk.classList.add('btn-warning');
            titleText.textContent = titulo || 'Atenção';
            break;
        case 'success':
            header.style.background = 'linear-gradient(135deg, #27ae60 0%, #229954 100%)';
            icon.classList.add('fa-check-circle');
            btnOk.classList.add('btn-success');
            titleText.textContent = titulo || 'Sucesso';
            break;
        default: // info
            header.style.background = 'linear-gradient(135deg, #3498db 0%, #2980b9 100%)';
            icon.classList.add('fa-info-circle');
            btnOk.classList.add('btn-primary');
            titleText.textContent = titulo || 'Informação';
    }
    
    // Definir mensagem (suporta HTML)
    message.innerHTML = mensagem;
    
    // Mostrar modal
    modal.style.display = 'flex';
}

function fecharPopup() {
    const modal = document.getElementById('modal-popup');
    if (modal) {
        modal.style.display = 'none';
    }
}

// ==================== CONFIRMAÇÃO GENÉRICA ====================

let confirmResolve = null;

function showConfirm(mensagem, tipo = 'warning', titulo = null) {
    return new Promise((resolve) => {
        const modal = document.getElementById('modal-confirm');
        const header = document.getElementById('confirm-header');
        const icon = document.getElementById('confirm-icon');
        const titleText = document.getElementById('confirm-title-text');
        const message = document.getElementById('confirm-message');
        const btnConfirmar = document.getElementById('btn-confirmar-confirm');
        
        if (!modal) {
            console.error('Modal de confirmação não encontrado');
            resolve(false);
            return;
        }
        
        // Armazenar resolve para uso posterior
        confirmResolve = resolve;
        
        // Resetar classes
        header.className = 'modal-header';
        icon.className = 'fas';
        btnConfirmar.className = 'btn';
        
        // Configurar baseado no tipo
        switch (tipo) {
            case 'danger':
                header.style.background = 'linear-gradient(135deg, #e74c3c 0%, #c0392b 100%)';
                icon.classList.add('fa-exclamation-triangle');
                btnConfirmar.classList.add('btn-danger');
                titleText.textContent = titulo || 'Atenção';
                break;
            case 'success':
                header.style.background = 'linear-gradient(135deg, #27ae60 0%, #229954 100%)';
                icon.classList.add('fa-check-circle');
                btnConfirmar.classList.add('btn-success');
                titleText.textContent = titulo || 'Confirmação';
                break;
            case 'info':
                header.style.background = 'linear-gradient(135deg, #3498db 0%, #2980b9 100%)';
                icon.classList.add('fa-info-circle');
                btnConfirmar.classList.add('btn-primary');
                titleText.textContent = titulo || 'Confirmação';
                break;
            default: // warning
                header.style.background = 'linear-gradient(135deg, #f39c12 0%, #d68910 100%)';
                icon.classList.add('fa-question-circle');
                btnConfirmar.classList.add('btn-warning');
                titleText.textContent = titulo || 'Confirmação';
        }
        
        // Definir mensagem (suporta HTML)
        message.innerHTML = mensagem;
        
        // Configurar botão de confirmação
        const btnConfirmarClone = btnConfirmar.cloneNode(true);
        btnConfirmar.parentNode.replaceChild(btnConfirmarClone, btnConfirmar);
        btnConfirmarClone.addEventListener('click', () => fecharConfirm(true));
        
        // Mostrar modal
        modal.style.display = 'flex';
    });
}

function fecharConfirm(resultado) {
    const modal = document.getElementById('modal-confirm');
    if (modal) {
        modal.style.display = 'none';
    }
    
    if (confirmResolve) {
        confirmResolve(resultado);
        confirmResolve = null;
    }
}


// ==================== CONTROLE DE PREVENTIVAS ====================

async function carregarPreventivas() {
    try {
        const setor = MACHINE_SETOR || 'POLIJUTA';
        const response = await apiRequest(`/preventivas/${setor}`);
        
        if (response.success) {
            renderizarPreventivas(response.data);
        } else {
            renderizarPreventivas([]);
        }
    } catch (error) {
        console.error('Erro ao carregar preventivas:', error);
        renderizarPreventivas([]);
    }
}

function renderizarPreventivas(preventivas) {
    const grid = document.getElementById('preventivas-grid');
    const badge = document.getElementById('badge-preventivas-count');
    
    if (!grid) return;
    
    badge.textContent = preventivas.length;
    
    if (preventivas.length === 0) {
        grid.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-calendar-check"></i>
                <p>Nenhuma preventiva ativa ou pausada no momento</p>
            </div>
        `;
        return;
    }
    
    grid.innerHTML = preventivas.map(prev => {
        const statusClass = prev.status === 'ativa' ? 'status-ativa' : 'status-pausada';
        const statusIcon = prev.status === 'ativa' ? 'play-circle' : 'pause-circle';
        const statusText = prev.status === 'ativa' ? 'Ativa' : 'Pausada';
        const duracao = calcularDuracaoPreventiva(prev);
        
        return `
            <div class="preventiva-card ${statusClass}">
                <div class="preventiva-header">
                    <div class="preventiva-maquina">
                        <i class="fas fa-cog"></i>
                        <strong>${prev.maquina_nome || 'Máquina ' + prev.maquina_id}</strong>
                    </div>
                    <span class="preventiva-status">
                        <i class="fas fa-${statusIcon}"></i>
                        ${statusText}
                    </span>
                </div>
                <div class="preventiva-body">
                    <div class="preventiva-info">
                        <i class="fas fa-clock"></i>
                        <span>Duração: ${duracao}</span>
                    </div>
                    <div class="preventiva-info">
                        <i class="fas fa-calendar"></i>
                        <span>${formatarDataHora(prev.data_inicio)}</span>
                    </div>
                    ${prev.descricao ? `
                        <div class="preventiva-descricao">
                            <i class="fas fa-comment"></i>
                            <span>${prev.descricao}</span>
                        </div>
                    ` : ''}
                    <div class="preventiva-funcionario">
                        <i class="fas fa-user"></i>
                        <span>${prev.funcionario_nome || 'Funcionário ' + prev.funcionario_id}</span>
                    </div>
                </div>
                <div class="preventiva-actions">
                    ${prev.status === 'ativa' ? `
                        <button class="btn btn-sm btn-warning" onclick="pausarPreventiva(${prev.id})">
                            <i class="fas fa-pause"></i>
                            Pausar
                        </button>
                    ` : `
                        <button class="btn btn-sm btn-success" onclick="iniciarPreventiva(${prev.id})">
                            <i class="fas fa-play"></i>
                            Retomar
                        </button>
                    `}
                    <button class="btn btn-sm btn-info" onclick="editarPreventiva(${prev.id})">
                        <i class="fas fa-edit"></i>
                        Editar
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="concluirPreventiva(${prev.id})">
                        <i class="fas fa-check"></i>
                        Concluir
                    </button>
                </div>
            </div>
        `;
    }).join('');
}

function calcularDuracaoPreventiva(preventiva) {
    // Se preventiva concluída, usar duração final calculada
    if (preventiva.status === 'concluida' && preventiva.duracao_minutos) {
        const mins = preventiva.duracao_minutos;
        if (mins < 60) {
            return `${mins}min`;
        } else {
            const horas = Math.floor(mins / 60);
            const minutos = mins % 60;
            return `${horas}h ${minutos}min`;
        }
    }
    
    if (!preventiva.data_inicio) return '0min';
    
    const inicio = new Date(preventiva.data_inicio);
    const agora = new Date();
    
    // Calcular tempo ativo (excluindo períodos pausados)
    let tempoAtivoMs = 0;
    let historico = [];
    
    try {
        if (preventiva.historico_status) {
            historico = typeof preventiva.historico_status === 'string' 
                ? JSON.parse(preventiva.historico_status) 
                : preventiva.historico_status;
        }
    } catch (e) {
        console.error('Erro ao parsear historico_status:', e);
        historico = [];
    }
    
    if (historico.length === 0) {
        // Sem histórico de pausas
        if (preventiva.status === 'pausada') {
            return '0min'; // Pausada sem histórico, considera 0
        }
        // Ativa sem pausas, tempo total desde início
        tempoAtivoMs = agora - inicio;
    } else {
        // Calcular tempo ativo com base no histórico
        let ultimoInicio = inicio;
        
        for (const evento of historico) {
            if (evento.status === 'pausada') {
                // Adicionar tempo desde último início até pausa
                const momentoPausa = new Date(evento.timestamp);
                tempoAtivoMs += momentoPausa - ultimoInicio;
            } else if (evento.status === 'ativa') {
                // Marcar novo início após pausa
                ultimoInicio = new Date(evento.timestamp);
            }
        }
        
        // Se status atual é 'ativa', adicionar tempo desde última retomada até agora
        if (preventiva.status === 'ativa') {
            tempoAtivoMs += agora - ultimoInicio;
        }
    }
    
    const diffMins = Math.floor(tempoAtivoMs / 60000);
    
    if (diffMins < 60) {
        return `${diffMins}min`;
    } else {
        const horas = Math.floor(diffMins / 60);
        const mins = diffMins % 60;
        return `${horas}h ${mins}min`;
    }
}

function formatarDataHora(dataHoraISO) {
    if (!dataHoraISO) return '-';
    
    const dt = new Date(dataHoraISO);
    const data = dt.toLocaleDateString('pt-BR');
    const hora = dt.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
    return `${data} ${hora}`;
}

async function carregarMaquinasPorSetorPreventiva() {
    const setorSelect = document.getElementById('preventiva-setor');
    const maquinaSelect = document.getElementById('preventiva-maquina');
    
    if (!setorSelect || !maquinaSelect) {
        console.error('Elementos de setor ou máquina não encontrados');
        return;
    }
    
    const setor = setorSelect.value;
    
    if (!setor) {
        maquinaSelect.disabled = true;
        maquinaSelect.innerHTML = '<option value="">Selecione primeiro o setor</option>';
        return;
    }
    
    try {
        maquinaSelect.disabled = true;
        maquinaSelect.innerHTML = '<option value="">Carregando...</option>';
        
        let endpoint = '';
        if (setor === 'TECELAGEM_BAG') {
            endpoint = '/maquinas';
        } else if (setor === 'ACABAMENTO') {
            endpoint = '/acabamento/maquinas';
        }
        
        console.log('Carregando máquinas do setor:', setor, 'endpoint:', endpoint);
        
        const response = await apiRequest(endpoint);
        const maquinas = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        
        console.log('Máquinas carregadas:', maquinas.length);
        
        if (maquinas.length > 0) {
            // Ordenar máquinas por número/código
            const maquinasOrdenadas = [...maquinas].sort((a, b) => {
                const numA = parseInt(a.numero_tear || a.codigo || a.nome || 0);
                const numB = parseInt(b.numero_tear || b.codigo || b.nome || 0);
                return numA - numB;
            });
            
            maquinaSelect.innerHTML = '<option value="">Selecione a máquina</option>';
            maquinasOrdenadas.forEach(maq => {
                const nomeMaquina = maq.numero_tear || maq.codigo || maq.nome || `Máquina ${maq.id}`;
                maquinaSelect.innerHTML += `<option value="${maq.id}">${nomeMaquina}</option>`;
            });
            
            maquinaSelect.disabled = false;
            console.log('Select de máquinas populado com', maquinasOrdenadas.length, 'máquinas');
        } else {
            maquinaSelect.innerHTML = '<option value="">Nenhuma máquina encontrada</option>';
            console.warn('Nenhuma máquina encontrada para o setor:', setor);
        }
    } catch (error) {
        console.error('Erro ao carregar máquinas do setor:', error);
        maquinaSelect.innerHTML = '<option value="">Erro ao carregar máquinas</option>';
        showNotification('Erro ao carregar máquinas do setor', 'error');
    }
}

async function abrirModalNovaPreventiva() {
    console.log('Abrindo modal preventiva...');
    
    // Limpar o formulário
    const form = document.getElementById('preventiva-form');
    const modal = document.getElementById('modal-preventiva');
    const setorSelect = document.getElementById('preventiva-setor');
    const maquinaSelect = document.getElementById('preventiva-maquina');
    const preventivaIdInput = document.getElementById('preventiva-id');
    const preventivaNumeroInput = document.getElementById('preventiva-numero');
    
    if (form) {
        form.reset();
        console.log('Formulário resetado');
    }
    
    // Limpar ID da preventiva (modo criação)
    if (preventivaIdInput) {
        preventivaIdInput.value = '';
    }
    
    // Habilitar campo de número em modo criação
    if (preventivaNumeroInput) {
        preventivaNumeroInput.disabled = false;
    }
    
    // Resetar título do modal
    document.querySelector('#modal-preventiva .modal-title').innerHTML = `
        <i class="fas fa-calendar-check"></i>
        Nova Manutenção Preventiva
    `;
    
    // Resetar texto do botão
    document.getElementById('btn-salvar-preventiva').innerHTML = `
        <i class="fas fa-save"></i>
        Registrar Preventiva
    `;
    
    // Resetar o campo de setor e máquinas
    if (setorSelect) {
        setorSelect.value = '';
    }
    
    if (maquinaSelect) {
        maquinaSelect.disabled = true;
        maquinaSelect.innerHTML = '<option value="">Selecione primeiro o setor</option>';
        console.log('Campo de máquinas resetado e desabilitado');
    }
    
    if (modal) {
        modal.style.display = 'flex';
        console.log('Modal exibido');
    }
}

async function salvarPreventiva(event) {
    event.preventDefault();
    console.log('Função salvarPreventiva chamada');
    
    const form = event.target;
    const preventivaIdInput = form.querySelector('#preventiva-id');
    const preventivaNumero = form.querySelector('#preventiva-numero');
    const setorSelect = form.querySelector('#preventiva-setor');
    const maquinaSelect = form.querySelector('#preventiva-maquina');
    const descricaoField = form.querySelector('#preventiva-descricao');
    const funcionarioField = form.querySelector('#preventiva-funcionario');
    
    const preventivaId = preventivaIdInput ? preventivaIdInput.value : null;
    const isEditMode = preventivaId && preventivaId !== '';
    
    console.log('Modo de edição:', isEditMode, 'ID:', preventivaId);
    
    console.log('Elementos do formulário:', {
        preventivaNumero: !!preventivaNumero,
        setorSelect: !!setorSelect,
        maquinaSelect: !!maquinaSelect,
        descricaoField: !!descricaoField,
        funcionarioField: !!funcionarioField
    });
    
    // Verificar se os elementos existem
    if (!preventivaNumero || !setorSelect || !maquinaSelect || !descricaoField || !funcionarioField) {
        showNotification('Erro: Formulário incompleto', 'error');
        console.error('Elementos do formulário não encontrados');
        return;
    }
    
    const setor = setorSelect.value;
    const maquinaId = maquinaSelect.value;
    const descricao = descricaoField.value;
    const funcionarioNome = funcionarioField.value;
    const numero = preventivaNumero.value;
    
    console.log('Valores do formulário:', { numero, setor, maquinaId, descricao, funcionarioNome });
    
    // Validações
    if (!setor) {
        showNotification('Selecione o setor', 'warning');
        return;
    }
    
    if (!maquinaId) {
        showNotification('Selecione uma máquina', 'warning');
        return;
    }
    
    if (!numero) {
        showNotification('Informe o número da preventiva', 'warning');
        return;
    }
    
    try {
        // Mapear setor do frontend para o setor do backend
        let setorBackend = setor;
        if (setor === 'TECELAGEM_BAG') {
            setorBackend = 'RAFIBAG';  // Backend espera RAFIBAG para Tecelagem Bag
        } else if (setor === 'ACABAMENTO') {
            // Por enquanto, acabamento também usa RAFIBAG
            // TODO: Criar suporte específico para preventivas de acabamento
            showNotification('Preventivas para máquinas de Acabamento ainda não são suportadas', 'warning');
            return;
        }
        
        console.log('Enviando preventiva:', { isEditMode, preventivaId, setor: setorBackend, maquinaId, numero, descricao, funcionarioNome });
        
        let response;
        
        if (isEditMode) {
            // Modo edição - usar PUT
            response = await apiRequest(`/preventivas/${preventivaId}`, {
                method: 'PUT',
                body: JSON.stringify({
                    maquina_id: parseInt(maquinaId),
                    funcionario_nome: funcionarioNome || null,
                    descricao: descricao || ''
                })
            });
        } else {
            // Modo criação - usar POST
            response = await apiRequest(`/preventivas/${setorBackend}`, {
                method: 'POST',
                body: JSON.stringify({
                    maquina_id: parseInt(maquinaId),
                    preventiva_numero: parseInt(numero),
                    funcionario_nome: funcionarioNome || null,
                    descricao: descricao || '',
                    usuario_criacao: 'Sistema' // Pode ser substituído por usuário logado
                })
            });
        }
        
        console.log('Resposta da API:', response);
        
        if (response.success) {
            showNotification(isEditMode ? 'Preventiva atualizada com sucesso!' : 'Preventiva criada com sucesso!', 'success');
            fecharModalPreventiva();
            carregarPreventivas();
            carregarMaquinasParadas();
            carregarEstatisticas();
        } else {
            showNotification(response.error || 'Erro ao criar preventiva', 'error');
            console.error('Erro na resposta:', response);
        }
    } catch (error) {
        console.error('Erro ao criar preventiva:', error);
        showNotification('Erro ao criar preventiva: ' + error.message, 'error');
    }
}

async function pausarPreventiva(preventivaId) {
    const confirmado = await showConfirm(
        'Deseja pausar esta preventiva?<br><br>O tempo de execução será pausado e poderá ser retomado posteriormente.',
        'warning',
        'Pausar Preventiva'
    );
    if (!confirmado) {
        return;
    }
    
    try {
        const response = await apiRequest(`/preventivas/${preventivaId}/pausar`, {
            method: 'PUT',
            body: JSON.stringify({
                usuario: 'Sistema'
            })
        });
        
        if (response.success) {
            showNotification('Preventiva pausada com sucesso!', 'success');
            carregarPreventivas();
        } else {
            showNotification(response.error || 'Erro ao pausar preventiva', 'error');
        }
    } catch (error) {
        console.error('Erro ao pausar preventiva:', error);
        showNotification('Erro ao pausar preventiva', 'error');
    }
}

async function iniciarPreventiva(preventivaId) {
    const confirmado = await showConfirm(
        'Deseja retomar esta preventiva?<br><br>O cronômetro de tempo de execução será reiniciado.',
        'success',
        'Retomar Preventiva'
    );
    if (!confirmado) {
        return;
    }
    
    try {
        const response = await apiRequest(`/preventivas/${preventivaId}/iniciar`, {
            method: 'PUT',
            body: JSON.stringify({
                usuario: 'Sistema'
            })
        });
        
        if (response.success) {
            showNotification('Preventiva retomada com sucesso!', 'success');
            carregarPreventivas();
        } else {
            showNotification(response.error || 'Erro ao retomar preventiva', 'error');
        }
    } catch (error) {
        console.error('Erro ao retomar preventiva:', error);
        showNotification('Erro ao retomar preventiva', 'error');
    }
}

async function concluirPreventiva(preventivaId) {
    const confirmado = await showConfirm(
        'Deseja concluir esta preventiva?<br><br><strong>Esta ação não pode ser desfeita!</strong><br>A preventiva será marcada como concluída e removida da lista de ativas.',
        'danger',
        'Concluir Preventiva'
    );
    if (!confirmado) {
        return;
    }
    
    try {
        const response = await apiRequest(`/preventivas/${preventivaId}/concluir`, {
            method: 'PUT',
            body: JSON.stringify({
                usuario: 'Sistema'
            })
        });
        
        if (response.success) {
            showNotification('Preventiva concluída com sucesso!', 'success');
            carregarPreventivas();
            carregarMaquinasParadas();
            carregarEstatisticas();
        } else {
            showNotification(response.error || 'Erro ao concluir preventiva', 'error');
        }
    } catch (error) {
        console.error('Erro ao concluir preventiva:', error);
        showNotification('Erro ao concluir preventiva', 'error');
    }
}

async function editarPreventiva(preventivaId) {
    try {
        console.log('Editando preventiva:', preventivaId);
        
        // Buscar dados da preventiva
        const response = await apiRequest(`/preventivas/RAFIBAG`);
        
        if (!response.success || !response.data) {
            showNotification('Erro ao carregar dados da preventiva', 'error');
            return;
        }
        
        // Encontrar a preventiva específica
        const preventiva = response.data.find(p => p.id === preventivaId);
        
        if (!preventiva) {
            showNotification('Preventiva não encontrada', 'error');
            return;
        }
        
        console.log('Dados da preventiva:', preventiva);
        
        // Preencher formulário
        const preventivaIdInput = document.getElementById('preventiva-id');
        const preventivaNumeroInput = document.getElementById('preventiva-numero');
        const setorSelect = document.getElementById('preventiva-setor');
        const maquinaSelect = document.getElementById('preventiva-maquina');
        const descricaoField = document.getElementById('preventiva-descricao');
        const funcionarioField = document.getElementById('preventiva-funcionario');
        
        // Preencher ID (modo edição)
        if (preventivaIdInput) {
            preventivaIdInput.value = preventiva.id;
        }
        
        // Preencher número da preventiva (desabilitar em modo edição)
        if (preventivaNumeroInput) {
            preventivaNumeroInput.value = preventiva.preventiva_numero || '';
            preventivaNumeroInput.disabled = true; // Não permitir alterar número
        }
        
        // Preencher descrição
        if (descricaoField) {
            descricaoField.value = preventiva.descricao || '';
        }
        
        // Preencher funcionário
        if (funcionarioField) {
            funcionarioField.value = preventiva.funcionario_nome || '';
        }
        
        // Preencher setor e máquina
        if (setorSelect) {
            setorSelect.value = 'TECELAGEM_BAG';
            // Carregar máquinas do setor
            await carregarMaquinasPorSetorPreventiva();
            
            // Selecionar a máquina
            if (maquinaSelect && preventiva.maquina_id) {
                maquinaSelect.value = preventiva.maquina_id;
            }
        }
        
        // Alterar título do modal
        document.querySelector('#modal-preventiva .modal-title').innerHTML = `
            <i class="fas fa-edit"></i>
            Editar Manutenção Preventiva
        `;
        
        // Alterar texto do botão
        document.getElementById('btn-salvar-preventiva').innerHTML = `
            <i class="fas fa-save"></i>
            Atualizar Preventiva
        `;
        
        // Abrir modal
        const modal = document.getElementById('modal-preventiva');
        if (modal) {
            modal.style.display = 'flex';
        }
        
    } catch (error) {
        console.error('Erro ao editar preventiva:', error);
        showNotification('Erro ao carregar dados para edição', 'error');
    }
}
