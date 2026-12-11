// JavaScript para a página de histórico de leituras

let paginaAtual = 1;
let totalPaginas = 1;
const itensPorPagina = 20;
let leiturasCache = [];
let tiposTecidosMap = {};

function normalizeTipoKey(value) {
    return String(value || '')
        .trim()
        .toUpperCase()
        .replace(/[^A-Z0-9]/g, '');
}

document.addEventListener('DOMContentLoaded', function() {
    initializeHistorico();
});

async function initializeHistorico() {
    console.log('Inicializando página de histórico...');
    
    setupFiltros();
    await loadTiposTecidosAtivos();
    populateFiltroTiposTecido();
    carregarMaquinas();
    carregarOperadores();
    loadHistoricoData();
    
    console.log('Página de histórico inicializada!');
}

function populateFiltroTiposTecido() {
    const select = document.getElementById('filtro-tipo-tecido');
    if (!select) return;
    
    select.innerHTML = '<option value="">Todos</option>';
    tiposTecidosList.forEach(tipo => {
        const option = document.createElement('option');
        option.value = tipo.nome;
        option.textContent = tipo.nome;
        select.appendChild(option);
    });
}

async function loadTiposTecidosAtivos() {
    try {
        const response = await apiRequest('/tipos-tecidos/ativos');
        const tipos = response && response.data ? response.data : [];
        tiposTecidosMap = tipos.reduce((acc, tipo) => {
            if (tipo.nome) acc[normalizeTipoKey(tipo.nome)] = tipo.nome;
            if (tipo.codigo) acc[normalizeTipoKey(tipo.codigo)] = tipo.nome || tipo.codigo;
            return acc;
        }, {});
    } catch (error) {
        console.error('Erro ao carregar tipos de tecidos:', error);
        tiposTecidosMap = {};
    }
}

function formatTipoTecidoLabel(tipoTecido) {
    if (!tipoTecido) return '';
    const normalizado = normalizeTipoKey(tipoTecido);
    return tiposTecidosMap[normalizado] || tipoTecido;
}

function formatTipoTecidoLabel(tipoTecido) {
    if (!tipoTecido) return '';
    const normalizado = String(tipoTecido).trim().toUpperCase();
    const map = {
        'CORPO 90': 'Corpo 90X90',
        'CORPO 100': 'Corpo 100X100',
        'CORPO': 'Corpo',
        'FUNDO': 'Fundo',
        'FUNDO 90': 'Fundo 90X90',
        'FUNDO 100': 'Fundo 100X100',
        'PAINEL': 'Painel',
        'AMBOS': 'Ambos'
    };
    return map[normalizado] || tipoTecido;
}

function setupFiltros() {
    // Definir datas padrão (30 dias atrás até hoje)
    const hoje = new Date();
    const trintaDiasAtras = new Date(hoje);
    trintaDiasAtras.setDate(hoje.getDate() - 30);
    
    document.getElementById('filtro-data-inicio').value = dataLocalISO(trintaDiasAtras);
    document.getElementById('filtro-data-fim').value = dataLocalISO(hoje);
}

async function carregarMaquinas() {
    try {
        const setor = window.PAGE_SETOR || '';
        const url = setor ? `/maquinas?setor=${encodeURIComponent(setor)}` : '/maquinas';
        const response = await apiRequest(url);
        const select = document.getElementById('filtro-maquina');
        
        if (response.success && response.data) {
            // Ordenar máquinas por número/código
            const maquinasOrdenadas = [...response.data].sort((a, b) => {
                const numA = parseInt(a.numero_tear || a.codigo || 0);
                const numB = parseInt(b.numero_tear || b.codigo || 0);
                return numA - numB;
            });
            
            maquinasOrdenadas.forEach(maq => {
                const option = document.createElement('option');
                option.value = maq.id;
                option.textContent = `${maq.codigo} - ${maq.nome}`;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Erro ao carregar máquinas:', error);
    }
}

async function carregarOperadores() {
    try {
        const setor = window.PAGE_SETOR || '';
        const url = setor ? `/funcionarios?setor=${encodeURIComponent(setor)}` : '/funcionarios';
        const response = await apiRequest(url);
        const select = document.getElementById('filtro-operador');
        
        if (response.success && response.data) {
            response.data.forEach(func => {
                const option = document.createElement('option');
                option.value = func.id;
                option.textContent = func.nome_completo;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Erro ao carregar operadores:', error);
    }
}

function toggleFiltros() {
    const filterSection = document.getElementById('filter-section');
    const toggleText = document.getElementById('filter-toggle-text');
    
    if (filterSection.style.display === 'none') {
        filterSection.style.display = 'block';
        toggleText.textContent = 'Ocultar Filtros';
    } else {
        filterSection.style.display = 'none';
        toggleText.textContent = 'Mostrar Filtros';
    }
}

function aplicarFiltros() {
    paginaAtual = 1;
    loadHistoricoData();
}

function limparFiltros() {
    setupFiltros();
    document.getElementById('filtro-maquina').value = '';
    document.getElementById('filtro-operador').value = '';
    document.getElementById('filtro-turno').value = '';
    document.getElementById('filtro-tipo-tecido').value = '';
    document.getElementById('filtro-ordenacao').value = 'data_desc';
    
    aplicarFiltros();
}

async function loadHistoricoData() {
    const loadingEl = document.getElementById('loading-historico');
    const timelineEl = document.getElementById('historico-timeline');
    const emptyEl = document.getElementById('empty-historico');
    
    // Mostrar loading
    loadingEl.style.display = 'block';
    timelineEl.style.display = 'none';
    emptyEl.style.display = 'none';
    
    try {
        // Construir query params
        const params = new URLSearchParams({
            data_inicio: document.getElementById('filtro-data-inicio').value,
            data_fim: document.getElementById('filtro-data-fim').value,
            ordenacao: document.getElementById('filtro-ordenacao').value
        });
        
        const maquina = document.getElementById('filtro-maquina').value;
        if (maquina) params.append('maquina_id', maquina);
        
        const operador = document.getElementById('filtro-operador').value;
        if (operador) params.append('funcionario_id', operador);
        
        const turno = document.getElementById('filtro-turno').value;
        if (turno) params.append('turno', turno);
        
        const tipoTecido = document.getElementById('filtro-tipo-tecido').value;
        if (tipoTecido) params.append('tipo_tecido', tipoTecido);
        
        const setor = window.PAGE_SETOR || '';
        if (setor) params.append('setor', setor);
        
        const response = await apiRequest(`/leituras/historico?${params.toString()}`);
        
        if (response.success && response.data) {
            leiturasCache = response.data;
            displayHistorico(response.data);
            atualizarEstatisticas(response.data);
        } else {
            displayHistorico([]);
        }
    } catch (error) {
        console.error('Erro ao carregar histórico:', error);
        displayHistorico([]);
    } finally {
        loadingEl.style.display = 'none';
    }
}

function displayHistorico(leituras) {
    const timelineEl = document.getElementById('historico-timeline');
    const emptyEl = document.getElementById('empty-historico');
    const totalEl = document.getElementById('total-registros');

    if (!leituras || leituras.length === 0) {
        timelineEl.style.display = 'none';
        emptyEl.style.display = 'block';
        totalEl.textContent = '0 registros';
        return;
    }

    const leiturasAgrupadas = agruparPorDataETurno(leituras);

    let html = '';

    Object.keys(leiturasAgrupadas).forEach(data => {
        const dataFormatada = formatarDataGrupo(data);
        const turnosDoDia = leiturasAgrupadas[data];

        const turnosHtml = Object.keys(turnosDoDia).map(turno => {
            const turnoClass = turno.toLowerCase().replace(/\s+/g, '-');
            return `
                <div class="timeline-turno-group">
                    <div class="timeline-turno-header ${turnoClass}">
                        <i class="fas fa-clock"></i> ${turno}
                    </div>
                    <div class="timeline-items">
                        ${turnosDoDia[turno].map(leitura => renderLeituraCard(leitura)).join('')}
                    </div>
                </div>
            `;
        }).join('');

        html += `
            <div class="timeline-date-group">
                <div class="timeline-date-header">
                    <h3><i class="fas fa-calendar-day"></i> ${dataFormatada}</h3>
                </div>
                ${turnosHtml}
            </div>
        `;
    });

    timelineEl.innerHTML = html;
    timelineEl.style.display = 'block';
    totalEl.textContent = `${leituras.length} registro${leituras.length !== 1 ? 's' : ''}`;
}

function agruparPorDataETurno(leituras) {
    const ordemTurnos = ['Turno A', 'Turno B', 'Turno C', 'Horário Comercial'];
    const grupos = {};

    leituras.forEach(leitura => {
        const data = leitura.data_leitura;
        const turno = leitura.turno || 'Sem Turno';
        if (!grupos[data]) grupos[data] = {};
        if (!grupos[data][turno]) grupos[data][turno] = [];
        grupos[data][turno].push(leitura);
    });

    // Ordenar turnos dentro de cada data
    const resultado = {};
    Object.keys(grupos).forEach(data => {
        const turnosPresentes = Object.keys(grupos[data]);
        const turnosOrdenados = [
            ...ordemTurnos.filter(t => turnosPresentes.includes(t)),
            ...turnosPresentes.filter(t => !ordemTurnos.includes(t))
        ];
        resultado[data] = {};
        turnosOrdenados.forEach(t => { resultado[data][t] = grupos[data][t]; });
    });

    return resultado;
}

function formatarDataGrupo(dataStr) {
    const data = new Date(dataStr + 'T00:00:00');
    const hoje = new Date();
    const ontem = new Date(hoje);
    ontem.setDate(hoje.getDate() - 1);
    
    // Normalizar para comparação
    const dataComp = new Date(data.getFullYear(), data.getMonth(), data.getDate());
    const hojeComp = new Date(hoje.getFullYear(), hoje.getMonth(), hoje.getDate());
    const ontemComp = new Date(ontem.getFullYear(), ontem.getMonth(), ontem.getDate());
    
    if (dataComp.getTime() === hojeComp.getTime()) {
        return 'Hoje';
    } else if (dataComp.getTime() === ontemComp.getTime()) {
        return 'Ontem';
    } else {
        const opcoes = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
        return data.toLocaleDateString('pt-BR', opcoes);
    }
}

function renderLeituraCard(leitura) {
    const producao = parseFloat(leitura.producao_metros) || 0;
    const meta = parseFloat(leitura.meta_producao_metros) || 0;
    const percentual = meta > 0 ? (producao / meta * 100) : 0;
    
    let statusClass = 'success';
    if (percentual < 80) statusClass = 'danger';
    else if (percentual < 100) statusClass = 'warning';
    
    const turnoClass = leitura.turno ? leitura.turno.toLowerCase().replace(' ', '-') : '';
    
    return `
        <div class="timeline-item" onclick="mostrarDetalhes(${leitura.id})">
            <div class="timeline-item-header">
                <div class="timeline-item-title">
                    <div class="timeline-item-icon">
                        <i class="fas fa-tachometer-alt"></i>
                    </div>
                    <div class="timeline-item-info">
                        <h4>${leitura.operador_nome || 'Operador ID: ' + leitura.funcionario}</h4>
                        <p>${leitura.maquina_nome || 'Máquina ' + leitura.maquina_id}</p>
                    </div>
                </div>
                <div class="timeline-item-time">
                    <span class="time">${leitura.hora_leitura || '--:--'}</span>
                </div>
            </div>
            
            <div class="timeline-item-stats">
                <div class="timeline-stat">
                    <span class="timeline-stat-label">Leitura Atual</span>
                    <span class="timeline-stat-value">${formatarNumero(leitura.leitura_atual)} m</span>
                </div>
                <div class="timeline-stat">
                    <span class="timeline-stat-label">Produção</span>
                    <span class="timeline-stat-value">${formatarNumero(producao)} m</span>
                </div>
                <div class="timeline-stat">
                    <span class="timeline-stat-label">Meta</span>
                    <span class="timeline-stat-value">${formatarNumero(meta)} m</span>
                </div>
                <div class="timeline-stat">
                    <span class="timeline-stat-label">Atingimento</span>
                    <span class="timeline-stat-value ${statusClass}">${percentual.toFixed(1)}%</span>
                </div>
                ${leitura.tipo_tecido ? `
                <div class="timeline-stat">
                    <span class="timeline-stat-label">Tipo de Tecido</span>
                    <span class="timeline-stat-value">${formatTipoTecidoLabel(leitura.tipo_tecido)}</span>
                </div>
                ` : ''}
                ${leitura.producao_kg ? `
                <div class="timeline-stat">
                    <span class="timeline-stat-label">Produção (kg)</span>
                    <span class="timeline-stat-value">${formatarNumero(leitura.producao_kg)} kg</span>
                </div>
                ` : ''}
            </div>
        </div>
    `;
}

function mostrarDetalhes(leituraId) {
    const leitura = leiturasCache.find(l => l.id === leituraId);
    if (!leitura) return;
    
    const producao = parseFloat(leitura.producao_metros) || 0;
    const meta = parseFloat(leitura.meta_producao_metros) || 0;
    const percentual = meta > 0 ? (producao / meta * 100) : 0;
    
    let statusBadge = '<span class="badge badge-success">Meta Atingida</span>';
    if (percentual < 80) {
        statusBadge = '<span class="badge badge-danger">Abaixo da Meta</span>';
    } else if (percentual < 100) {
        statusBadge = '<span class="badge badge-warning">Próximo da Meta</span>';
    }
    
    const modalContent = document.getElementById('modal-detalhes-content');
    modalContent.innerHTML = `
        <div style="display: grid; gap: 1.5rem;">
            <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 12px; color: white;">
                <h2 style="margin: 0 0 0.5rem 0; font-size: 2.5rem;">${formatarNumero(producao)} m</h2>
                <p style="margin: 0; opacity: 0.9;">Produção Total</p>
            </div>
            
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem;">
                <div class="detail-box">
                    <i class="fas fa-cogs"></i>
                    <strong>Máquina:</strong>
                    <span>${leitura.maquina_nome || 'ID: ' + leitura.maquina_id}</span>
                </div>
                <div class="detail-box">
                    <i class="fas fa-user"></i>
                    <strong>Operador:</strong>
                    <span>${leitura.operador_nome || 'ID: ' + leitura.funcionario}</span>
                </div>
                <div class="detail-box">
                    <i class="fas fa-calendar-alt"></i>
                    <strong>Data:</strong>
                    <span>${formatarData(leitura.data_leitura)}</span>
                </div>
                <div class="detail-box">
                    <i class="fas fa-clock"></i>
                    <strong>Horário:</strong>
                    <span>${leitura.hora_leitura || '--:--'}</span>
                </div>
                <div class="detail-box">
                    <i class="fas fa-moon"></i>
                    <strong>Turno:</strong>
                    <span>${leitura.turno || 'Não informado'}</span>
                </div>
                <div class="detail-box">
                    <i class="fas fa-tshirt"></i>
                    <strong>Tipo de Tecido:</strong>
                    <span>${formatTipoTecidoLabel(leitura.tipo_tecido) || 'Não informado'}</span>
                </div>
            </div>
            
            <div style="border-top: 2px solid #f0f0f0; padding-top: 1rem;">
                <h4 style="margin: 0 0 1rem 0;"><i class="fas fa-chart-line"></i> Métricas de Produção</h4>
                <div style="display: grid; gap: 0.75rem;">
                    <div style="display: flex; justify-content: space-between; padding: 0.75rem; background: #f8f9fa; border-radius: 8px;">
                        <span>Leitura Anterior:</span>
                        <strong>${formatarNumero(leitura.leitura_anterior || 0)} m</strong>
                    </div>
                    <div style="display: flex; justify-content: space-between; padding: 0.75rem; background: #f8f9fa; border-radius: 8px;">
                        <span>Leitura Atual:</span>
                        <strong>${formatarNumero(leitura.leitura_atual)} m</strong>
                    </div>
                    <div style="display: flex; justify-content: space-between; padding: 0.75rem; background: #e3f2fd; border-radius: 8px;">
                        <span>Produção (metros):</span>
                        <strong style="color: #1976d2;">${formatarNumero(producao)} m</strong>
                    </div>
                    ${leitura.producao_kg ? `
                    <div style="display: flex; justify-content: space-between; padding: 0.75rem; background: #f3e5f5; border-radius: 8px;">
                        <span>Produção (kg):</span>
                        <strong style="color: #7b1fa2;">${formatarNumero(leitura.producao_kg)} kg</strong>
                    </div>
                    ` : ''}
                    <div style="display: flex; justify-content: space-between; padding: 0.75rem; background: #fff3e0; border-radius: 8px;">
                        <span>Meta:</span>
                        <strong style="color: #f57c00;">${formatarNumero(meta)} m</strong>
                    </div>
                    <div style="display: flex; justify-content: space-between; align-items: center; padding: 0.75rem; background: #e8f5e9; border-radius: 8px;">
                        <span>Atingimento:</span>
                        <div style="display: flex; align-items: center; gap: 0.5rem;">
                            <strong style="color: #2e7d32; font-size: 1.2rem;">${percentual.toFixed(1)}%</strong>
                            ${statusBadge}
                        </div>
                    </div>
                </div>
            </div>
            
            ${leitura.gramatura || leitura.largura ? `
            <div style="border-top: 2px solid #f0f0f0; padding-top: 1rem;">
                <h4 style="margin: 0 0 1rem 0;"><i class="fas fa-ruler-combined"></i> Especificações</h4>
                <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.75rem;">
                    ${leitura.gramatura ? `
                    <div style="padding: 0.75rem; background: #f8f9fa; border-radius: 8px;">
                        <span style="color: #7f8c8d; font-size: 0.9rem;">Gramatura:</span>
                        <strong style="display: block; margin-top: 0.25rem;">${leitura.gramatura} g/m²</strong>
                    </div>
                    ` : ''}
                    ${leitura.largura ? `
                    <div style="padding: 0.75rem; background: #f8f9fa; border-radius: 8px;">
                        <span style="color: #7f8c8d; font-size: 0.9rem;">Largura:</span>
                        <strong style="display: block; margin-top: 0.25rem;">${leitura.largura} cm</strong>
                    </div>
                    ` : ''}
                </div>
            </div>
            ` : ''}
            
            ${leitura.observacoes ? `
            <div style="border-top: 2px solid #f0f0f0; padding-top: 1rem;">
                <h4 style="margin: 0 0 0.5rem 0;"><i class="fas fa-comment"></i> Observações</h4>
                <p style="margin: 0; padding: 1rem; background: #fffbf0; border-left: 4px solid #ffc107; border-radius: 8px;">
                    ${leitura.observacoes}
                </p>
            </div>
            ` : ''}
        </div>
    `;
    
    document.getElementById('modal-detalhes').classList.add('show');
}

function fecharModal() {
    document.getElementById('modal-detalhes').classList.remove('show');
}

function atualizarEstatisticas(leituras) {
    const total = leituras.length;
    
    // Leituras das últimas 24h
    const hoje = new Date();
    const ontem = new Date(hoje);
    ontem.setDate(hoje.getDate() - 1);
    const leiturasHoje = leituras.filter(l => {
        const dataLeitura = new Date(l.data_leitura + 'T00:00:00');
        return dataLeitura >= ontem;
    }).length;
    
    // Produção total
    const producaoTotal = leituras.reduce((sum, l) => sum + (parseFloat(l.producao_metros) || 0), 0);
    
    // Atingimento médio
    let somaAtingimento = 0;
    let countAtingimento = 0;
    leituras.forEach(l => {
        const prod = parseFloat(l.producao_metros) || 0;
        const meta = parseFloat(l.meta_producao_metros) || 0;
        if (meta > 0) {
            somaAtingimento += (prod / meta * 100);
            countAtingimento++;
        }
    });
    const atingimentoMedio = countAtingimento > 0 ? somaAtingimento / countAtingimento : 0;
    
    document.getElementById('stat-total').textContent = total;
    document.getElementById('stat-hoje').textContent = leiturasHoje;
    document.getElementById('stat-producao').textContent = formatarNumero(producaoTotal) + ' m';
    document.getElementById('stat-meta').textContent = atingimentoMedio.toFixed(1) + '%';
}

async function exportarHistorico() {
    try {
        const params = new URLSearchParams({
            data_inicio: document.getElementById('filtro-data-inicio').value,
            data_fim: document.getElementById('filtro-data-fim').value,
            formato: 'excel'
        });
        
        const maquina = document.getElementById('filtro-maquina').value;
        if (maquina) params.append('maquina_id', maquina);
        
        const operador = document.getElementById('filtro-operador').value;
        if (operador) params.append('funcionario_id', operador);
        
        const turno = document.getElementById('filtro-turno').value;
        if (turno) params.append('turno', turno);
        
        const tipoTecido = document.getElementById('filtro-tipo-tecido').value;
        if (tipoTecido) params.append('tipo_tecido', tipoTecido);
        
        window.location.href = `/leituras/exportar?${params.toString()}`;
        
        showNotification('Exportação iniciada!', 'success');
    } catch (error) {
        console.error('Erro ao exportar:', error);
        showNotification('Erro ao exportar histórico', 'error');
    }
}

function formatarNumero(valor) {
    if (valor === null || valor === undefined) return '0';
    return parseFloat(valor).toLocaleString('pt-BR', { minimumFractionDigits: 0, maximumFractionDigits: 2 });
}

function formatarData(dataStr) {
    if (!dataStr) return '-';
    const data = new Date(dataStr + 'T00:00:00');
    return data.toLocaleDateString('pt-BR', { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    });
}

function carregarPagina(direcao) {
    if (direcao === 'prev' && paginaAtual > 1) {
        paginaAtual--;
        loadHistoricoData();
    } else if (direcao === 'next' && paginaAtual < totalPaginas) {
        paginaAtual++;
        loadHistoricoData();
    }
}