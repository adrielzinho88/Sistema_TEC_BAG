// JavaScript específico para a página de relatórios

// Variáveis globais para armazenar instâncias dos gráficos
let chartProducaoDiaria = null;
let chartProducaoMaquinas = [];
let chartProducaoTurnos = null;
let chartEficienciaMaquinas = null;

document.addEventListener('DOMContentLoaded', function() {
    initializeRelatorios();
    setupEventListeners();
});

function setupEventListeners() {

    // Listener para mudança de período
    const periodoFilter = document.getElementById('periodo-filter');
    if (periodoFilter) {
        periodoFilter.addEventListener('change', (e) => handlePeriodoChange(e.target.value));
    }
    
    // Listener para período personalizado
    const aplicarPeriodo = document.getElementById('aplicar-periodo');
    if (aplicarPeriodo) {
        aplicarPeriodo.addEventListener('click', aplicarPeriodoPersonalizado);
    }
    
    // Listener para filtro de turno
    const turnoFilter = document.getElementById('Turno');
    if (turnoFilter) {
        turnoFilter.addEventListener('change', () => loadDashboard());
    }
    
    // Listener para botão de atualizar
    const refreshButton = document.getElementById('refresh-dashboard');
    if (refreshButton) {
        refreshButton.addEventListener('click', () => {
            loadDashboard();
        });
    }
    
    // Configurar datas padrão para período personalizado
    const hoje = dataLocalISO();
    const ultimos30dias = dataLocalISO(new Date(Date.now() - 30 * 24 * 60 * 60 * 1000));
    
    const dataInicio = document.getElementById('data-inicio');
    const dataFim = document.getElementById('data-fim');
    
    if (dataInicio && dataFim) {
        dataInicio.value = ultimos30dias;
        dataFim.value = hoje;
        dataInicio.max = hoje;
        dataFim.max = hoje;
    }
}

function initializeRelatorios() {
    console.log('Inicializando página de relatórios...');
    
    // Carregar dados do dashboard
    loadDashboardData(calcularParametrosPeriodo('30'));
    
    // Carregar operadores em treinamento
    loadOperadoresTreinamento();
    
    console.log('Página de relatórios inicializada!');
}

function loadDashboard() {
    const periodo = document.getElementById('periodo-filter')?.value || '30';
    if (periodo === 'personalizado') {
        aplicarPeriodoPersonalizado();
    } else {
        const parametros = calcularParametrosPeriodo(periodo);
        loadDashboardData(parametros);
    }
}

function handlePeriodoChange(periodo) {
    const customPeriod = document.getElementById('custom-period');
    
    if (periodo === 'personalizado') {
        if (customPeriod) customPeriod.style.display = 'flex';
    } else {
        if (customPeriod) customPeriod.style.display = 'none';
        const parametros = calcularParametrosPeriodo(periodo);
        loadDashboardData(parametros);
    }
}

// Calculo para o filtro de periodo, retornando as datas de início e fim com base na opção selecionada
function calcularParametrosPeriodo(periodo) {
    const hoje = new Date();
    let dataInicio, dataFim;
    
    switch (periodo) {
        case 'hoje':
            dataInicio = new Date(hoje);
            dataFim = new Date(hoje);
            break;
        case 'ontem':
            dataInicio = new Date(hoje.getTime() - 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje.getTime() - 24 * 60 * 60 * 1000);
            break;
        case '7':
            dataInicio = new Date(hoje.getTime() - 7 * 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje);
            break;
        case '15':
            dataInicio = new Date(hoje.getTime() - 15 * 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje);
            break;
        case '30':
            dataInicio = new Date(hoje.getTime() - 30 * 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje);
            break;
        case '60':
            dataInicio = new Date(hoje.getTime() - 60 * 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje);
            break;
        case '90':
            dataInicio = new Date(hoje.getTime() - 90 * 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje);
            break;
        case 'semana_atual':
            const diaSemana = hoje.getDay();
            const diffToMonday = (diaSemana === 0 ? -6 : 1) - diaSemana;
            dataInicio = new Date(hoje.getTime() + diffToMonday * 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje);
            break;
        case 'semana_passada':
            const diaSemanaPassada = hoje.getDay();
            const diffToLastMonday = (diaSemanaPassada === 0 ? -6 : 1) - diaSemanaPassada - 7;
            dataInicio = new Date(hoje.getTime() + diffToLastMonday * 24 * 60 * 60 * 1000);
            dataFim = new Date(dataInicio.getTime() + 6 * 24 * 60 * 60 * 1000);
            break;
        case 'mes_atual':
            dataInicio = new Date(hoje.getFullYear(), hoje.getMonth(), 1);
            dataFim = new Date(hoje);
            break;
        case 'mes_passado':
            dataInicio = new Date(hoje.getFullYear(), hoje.getMonth() - 1, 1);
            dataFim = new Date(hoje.getFullYear(), hoje.getMonth(), 0);
            break;
        default:
            dataInicio = new Date(hoje.getTime() - 30 * 24 * 60 * 60 * 1000);
            dataFim = new Date(hoje);
    }
    
    return {
        data_inicio: dataLocalISO(dataInicio),
        data_fim: dataLocalISO(dataFim)
    };
}

function aplicarPeriodoPersonalizado() {
    const dataInicioInput = document.getElementById('data-inicio');
    const dataFimInput = document.getElementById('data-fim');
    
    if (!dataInicioInput.value || !dataFimInput.value) {
        showError('Por favor, selecione o período inicial e final');
        return;
    }
    
    const dataInicio = new Date(dataInicioInput.value);
    const dataFim = new Date(dataFimInput.value);
    
    if (dataInicio > dataFim) {
        showError('A data inicial não pode ser maior que a data final');
        return;
    }
    
    const parametros = {
        data_inicio: dataInicioInput.value,
        data_fim: dataFimInput.value
    };
    
    loadDashboardData(parametros);
}

async function loadDashboardData(parametros = null) {
    try {
        let url = '/relatorios/dashboard';
        let descricao = '30 dias';
        const pageSetor = window.PAGE_SETOR || '';
        
        // Obter filtro de turno
        const turnoFilter = document.getElementById('Turno');
        const turnoSelecionado = turnoFilter ? turnoFilter.value : '';
        
        if (parametros) {
            const params = new URLSearchParams();
            params.append('data_inicio', parametros.data_inicio);
            params.append('data_fim', parametros.data_fim);
            
            // Adicionar filtro de turno se selecionado
            if (turnoSelecionado) {
                params.append('turno', turnoSelecionado);
            }
            
            // Filtrar por setor se for página SUPRA
            if (pageSetor) {
                params.append('setor', pageSetor);
            }
            
            url += '?' + params.toString();
            
            // Calcular descrição do período
            const inicio = new Date(parametros.data_inicio);
            const fim = new Date(parametros.data_fim);
            const dias = Math.ceil((fim - inicio) / (1000 * 60 * 60 * 24)) + 1;
            descricao = `${dias} dia${dias > 1 ? 's' : ''} (${inicio.toLocaleDateString('pt-BR')} - ${fim.toLocaleDateString('pt-BR')})`;
            
            // Adicionar info do turno na descrição
            if (turnoSelecionado) {
                descricao += ` - ${turnoSelecionado}`;
            }
        } else {
            // Período padrão: últimos 30 dias
            const hoje = new Date();
            const trintaDiasAtras = new Date(hoje.getTime() - 30 * 24 * 60 * 60 * 1000);
            const params = new URLSearchParams();
            params.append('data_inicio', dataLocalISO(trintaDiasAtras));
            params.append('data_fim', dataLocalISO(hoje));
            
            // Adicionar filtro de turno se selecionado
            if (turnoSelecionado) {
                params.append('turno', turnoSelecionado);
                descricao += ` - ${turnoSelecionado}`;
            }
            
            // Filtrar por setor se for página SUPRA
            if (pageSetor) {
                params.append('setor', pageSetor);
            }
            
            url += '?' + params.toString();
        }
        
        // Carregar dados do dashboard
        const dashboardResponse = await apiRequest(url);
        
        if (dashboardResponse.success && dashboardResponse.data) {
            
            // Atualizar período
            const periodoAtual = document.getElementById('periodo-atual');
            if (periodoAtual) {
                periodoAtual.textContent = dashboardResponse.data.periodo || descricao;
            }
            
            // Mostrar indicador de dados reais
            const dataSourceInfo = document.getElementById('data-source-info');
            if (dataSourceInfo) {
                dataSourceInfo.style.display = 'inline';
            }
            
            // Atualizar estatísticas
            updateDashboardStats(dashboardResponse.data);
            
            // Criar gráficos
            createCharts(dashboardResponse.data);
        } else {
            console.warn('Nenhum dado retornado do dashboard');
            showEmptyState();
        }
        
        // Carregar dados de eficiência com os mesmos parâmetros
        let eficienciaUrl = '/relatorios/eficiencia-maquinas';
        const eficienciaParams = new URLSearchParams();
        
        if (parametros) {
            eficienciaParams.append('data_inicio', parametros.data_inicio);
            eficienciaParams.append('data_fim', parametros.data_fim);
        } else {
            const hoje = new Date();
            const trintaDiasAtras = new Date(hoje.getTime() - 30 * 24 * 60 * 60 * 1000);
            eficienciaParams.append('data_inicio', dataLocalISO(trintaDiasAtras));
            eficienciaParams.append('data_fim', dataLocalISO(hoje));
        }
        
        // Adicionar filtro de turno
        if (turnoSelecionado) {
            eficienciaParams.append('turno', turnoSelecionado);
            console.log('Filtro de turno aplicado ao gráfico de eficiência:', turnoSelecionado);
        }
        
        eficienciaUrl += '?' + eficienciaParams.toString();
        
        console.log('URL de eficiência:', eficienciaUrl);
        
        const eficienciaResponse = await apiRequest(eficienciaUrl);
        
        if (eficienciaResponse.success && eficienciaResponse.data) {
            console.log('Dados de eficiência carregados:', eficienciaResponse.data.length, 'máquinas');
            updateEficienciaChart(eficienciaResponse.data);
        }
        
    } catch (error) {
        console.error('Erro ao carregar dados do dashboard:', error);
        showErrorState();
    }
}

function updateDashboardStats(data = {}) {
    const tipoTecidoSelect = document.getElementById('tipo-tecido-filter');
    const tipoTecido = tipoTecidoSelect ? tipoTecidoSelect.value : '';
    
    // Obter os elementos dos cards
    const producaoTotalCard = document.querySelector('#producao-total')?.closest('.dashboard-card');
    const producaoTotalKgCard = document.querySelector('#producao-total-kg-card')?.closest('.dashboard-card');
    const producaoCorpoCard = document.querySelector('#producao-corpo')?.closest('.dashboard-card');
    const producaoFundoCard = document.querySelector('#producao-fundo')?.closest('.dashboard-card');
    const producaoCorpoKgCard = document.querySelector('#producao-corpo-kg-card')?.closest('.dashboard-card');
    const producaoFundoKgCard = document.querySelector('#producao-fundo-kg-card')?.closest('.dashboard-card');
    
    const producaoTotalEl = document.getElementById('producao-total');
    const producaoTotalKgCardEl = document.getElementById('producao-total-kg-card');
    const producaoCorpoEl = document.getElementById('producao-corpo');
    const producaoFundoEl = document.getElementById('producao-fundo');
    const producaoCorpoKgCardEl = document.getElementById('producao-corpo-kg-card');
    const producaoFundoKgCardEl = document.getElementById('producao-fundo-kg-card');
    const eficienciaEl = document.getElementById('eficiencia');
    
    // Lógica de exibição baseada no filtro
    if (tipoTecido === 'Corpo') {
        // Mostrar apenas Corpo
        if (producaoTotalCard) producaoTotalCard.style.display = 'none';
        if (producaoTotalKgCard) producaoTotalKgCard.style.display = 'none';
        if (producaoCorpoCard) producaoCorpoCard.style.display = 'flex';
        if (producaoFundoCard) producaoFundoCard.style.display = 'none';
        if (producaoCorpoKgCard) producaoCorpoKgCard.style.display = 'flex';
        if (producaoFundoKgCard) producaoFundoKgCard.style.display = 'none';
        
        if (producaoCorpoEl) {
            const valor = data.producao_corpo || 0;
            producaoCorpoEl.textContent = `${valor.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        }
        if (producaoCorpoKgCardEl) {
            const valorKg = data.producao_corpo_kg || 0;
            producaoCorpoKgCardEl.textContent = `${valorKg.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        }
    } else if (tipoTecido === 'Fundo') {
        // Mostrar apenas Fundo
        if (producaoTotalCard) producaoTotalCard.style.display = 'none';
        if (producaoTotalKgCard) producaoTotalKgCard.style.display = 'none';
        if (producaoCorpoCard) producaoCorpoCard.style.display = 'none';
        if (producaoFundoCard) producaoFundoCard.style.display = 'flex';
        if (producaoCorpoKgCard) producaoCorpoKgCard.style.display = 'none';
        if (producaoFundoKgCard) producaoFundoKgCard.style.display = 'flex';
        
        if (producaoFundoEl) {
            const valor = data.producao_fundo || 0;
            producaoFundoEl.textContent = `${valor.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        }
        if (producaoFundoKgCardEl) {
            const valorKg = data.producao_fundo_kg || 0;
            producaoFundoKgCardEl.textContent = `${valorKg.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        }
    } else {
        // Mostrar todos
        if (producaoTotalCard) producaoTotalCard.style.display = 'flex';
        if (producaoTotalKgCard) producaoTotalKgCard.style.display = 'flex';
        if (producaoCorpoCard) producaoCorpoCard.style.display = 'flex';
        if (producaoFundoCard) producaoFundoCard.style.display = 'flex';
        if (producaoCorpoKgCard) producaoCorpoKgCard.style.display = 'flex';
        if (producaoFundoKgCard) producaoFundoKgCard.style.display = 'flex';
        
        if (producaoTotalEl) {
            const valor = data.producao_total || 0;
            producaoTotalEl.textContent = `${valor.toLocaleString('pt-BR', {minimumFractionDigits: 0, maximumFractionDigits: 0})}`;
        }
        if (producaoTotalKgCardEl) {
            const valorKg = Number(data.producao_total_kg ?? 0);
            producaoTotalKgCardEl.textContent = valorKg.toLocaleString('pt-BR', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });
        }
        if (producaoCorpoEl) {
            const valor = data.producao_corpo || 0;
            producaoCorpoEl.textContent = `${valor.toLocaleString('pt-BR', {minimumFractionDigits: 0, maximumFractionDigits: 0})}`;
        }
        if (producaoCorpoKgCardEl) {
            const valorKg = data.producao_corpo_kg || 0;
            producaoCorpoKgCardEl.textContent = `${valorKg.toLocaleString('pt-BR', {minimumFractionDigits: 3, maximumFractionDigits: 3})}`;
        }
        if (producaoFundoEl) {
            const valor = data.producao_fundo || 0;
            producaoFundoEl.textContent = `${valor.toLocaleString('pt-BR', {minimumFractionDigits: 0, maximumFractionDigits: 0})}`;
        }
        if (producaoFundoKgCardEl) {
            const valorKg = data.producao_fundo_kg || 0;
            producaoFundoKgCardEl.textContent = `${valorKg.toLocaleString('pt-BR', {minimumFractionDigits: 3, maximumFractionDigits: 3})}`;
        }
    }
    
    // Eficiência sempre visível
    if (eficienciaEl) {
        const valor = data.eficiencia || 0;
        eficienciaEl.textContent = `${valor.toFixed(2)}%`;
    }
    
    // Atualizar cards de informações adicionais
    const totalMaquinasEl = document.getElementById('total-maquinas');
    const maquinasOperandoEl = document.getElementById('maquinas-operando');
    const maquinasParadasEl = document.getElementById('maquinas-paradas');
    const totalLeiturasEl = document.getElementById('total-leituras');
    
    if (totalMaquinasEl && data.maquinas) {
        totalMaquinasEl.textContent = data.maquinas.total || 0;
    }
    if (maquinasOperandoEl && data.maquinas) {
        maquinasOperandoEl.textContent = data.maquinas.operando || 0;
    }
    if (maquinasParadasEl && data.maquinas) {
        maquinasParadasEl.textContent = data.maquinas.paradas || 0;
    }
    if (totalLeiturasEl) {
        totalLeiturasEl.textContent = data.total_leituras || 0;
    }
}

function createCharts(data) {
    // 1. Gráfico de Produção Diária (Linha)
    createProducaoDiariaChart(data.producao_por_dia || []);
    
    // 2. Gráfico de Produção por Máquina (Pizza)
    createProducaoMaquinasChart(data.producao_por_maquina || []);
    
    // 3. Gráfico de Produção por Turno (Rosca)
    createProducaoTurnosChart(data.producao_por_turno || []);
    
    // 4. Gráfico de Médias de Produção
    loadMediasProducaoChart();
    
}

function createProducaoDiariaChart(dados) {
    const ctx = document.getElementById('chart-producao-diaria');
    if (!ctx) return;
    
    // Destruir gráfico anterior se existir
    if (chartProducaoDiaria) {
        chartProducaoDiaria.destroy();
    }
    
    const labels = dados.map(d => formatarData(d.data));
    const valoresMetros = dados.map(d => d.total || 0);  // Corrigido: usar 'total' em vez de 'metros'
    const valoresKg = dados.map(d => d.kg || 0);

    chartProducaoDiaria = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Produção (metros)',
                    data: valoresMetros,
                    borderColor: '#4A90E2',
                    backgroundColor: 'rgba(74, 144, 226, 0.1)',
                    borderWidth: 2,
                    fill: false,
                    tension: 0.35
                },
                {
                    label: 'Produção (kg)',
                    data: valoresKg,
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.12)',
                    borderWidth: 2,
                    fill: false,
                    tension: 0.35
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Produção: ${context.parsed.y.toLocaleString('pt-BR')} ${context.dataset.label === 'Produção (kg)' ? 'kg' : 'm'}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return value.toLocaleString('pt-BR');
                        }
                    }
                }
            }
        }
    });
}

function destroyProducaoMaquinasCharts() {
    if (!Array.isArray(chartProducaoMaquinas)) {
        if (chartProducaoMaquinas && typeof chartProducaoMaquinas.destroy === 'function') {
            chartProducaoMaquinas.destroy();
        }
        chartProducaoMaquinas = [];
        return;
    }

    chartProducaoMaquinas.forEach(chart => {
        if (chart && typeof chart.destroy === 'function') {
            chart.destroy();
        }
    });

    chartProducaoMaquinas = [];
}

function dividirEmGrupos(dados = [], tamanhoGrupo = 5) {
    const grupos = [];
    for (let i = 0; i < dados.length; i += tamanhoGrupo) {
        grupos.push(dados.slice(i, i + tamanhoGrupo));
    }
    return grupos;
}

function formatarPosicaoOrdinal(posicao) {
    const valor = Number(posicao) || 0;
    return `${valor}ª`;
}

function renderProducaoMaquinasCards(grupos = []) {
    const anchor = document.getElementById('producao-maquinas-cards-anchor');
    if (!anchor) return [];

    if (!grupos.length) {
        anchor.innerHTML = `
            <div class="chart-card chart-card-full">
                <div class="card-header">
                    <h3 class="card-title">
                        <i class="fas fa-chart-pie"></i>
                        Distribuição por Máquina
                    </h3>
                </div>
                <div class="card-content">
                    <p style="text-align: center; padding: 40px; color: #666;">Nenhuma máquina encontrada para o tipo de tecido selecionado</p>
                </div>
            </div>
        `;
        return [];
    }

    anchor.innerHTML = grupos.map((grupo, indice) => {
        const inicio = indice * 5 + 1;
        const fim = inicio + grupo.length - 1;
        const totalGrupos = grupos.length;
        const ultimoSemPar = totalGrupos % 3 !== 0 && indice === totalGrupos - 1 && grupo.length < 5;
        // Grupos 11-15 (índice 2) e 16-20 (índice 3) ficam em card largo
        const cardClass = (totalGrupos === 1 || ultimoSemPar || indice === 2 || indice === 3)
            ? 'chart-card chart-card-full'
            : 'chart-card chart-card-half';
        return `
            <div class="${cardClass}">
                <div class="card-header">
                    <h3 class="card-title">
                        <i class="fas fa-chart-pie"></i>
                        Distribuição por Máquina (Top ${inicio}-${fim})
                    </h3>
                </div>
                <div class="card-content">
                    <canvas id="chart-producao-maquinas-${indice}"></canvas>
                </div>
            </div>
        `;
    }).join('');

    return grupos
        .map((_, indice) => document.getElementById(`chart-producao-maquinas-${indice}`))
        .filter(Boolean);
}

function createProducaoMaquinasChart(dados) {
    destroyProducaoMaquinasCharts();
    
    // Filtrar dados baseado no tipo de tecido selecionado
    const tipoTecidoSelect = document.getElementById('tipo-tecido-filter');
    const tipoTecidoSelecionado = tipoTecidoSelect ? tipoTecidoSelect.value : 'todos';
    
    let dadosFiltrados = dados;
    
    // Se não for "todos", filtrar as máquinas pelo tipo de tecido
    if (tipoTecidoSelecionado && tipoTecidoSelecionado !== 'todos') {
        dadosFiltrados = dados.filter(d => {
            // Verificar se a máquina possui o tipo de tecido selecionado
            if (!d.tipo_maquina) return false;
            
            // Normalizar para comparação (remover espaços e converter para maiúsculas)
            const tipoMaquina = d.tipo_maquina.trim().toUpperCase();
            const tipoSelecionado = tipoTecidoSelecionado.trim().toUpperCase();
            
            // Se a máquina é "AMBOS", mostrar sempre
            if (tipoMaquina === 'AMBOS') return true;
            
            // Caso contrário, verificar se corresponde ao tipo selecionado
            return tipoMaquina === tipoSelecionado;
        });
    }
    
    dadosFiltrados = [...dadosFiltrados]
        .sort((a, b) => (Number(b.total) || 0) - (Number(a.total) || 0));

    const grupos = dividirEmGrupos(dadosFiltrados, 5);
    const canvases = renderProducaoMaquinasCards(grupos);

    if (!grupos.length || !canvases.length) {
        return;
    }

    const palette = [
        '#4A90E2',
        '#50C878',
        '#FFB84D',
        '#E74C3C',
        '#9B59B6',
        '#1ABC9C'
    ];

    chartProducaoMaquinas = grupos.map((grupo, indice) => {
        const ctx = canvases[indice];
        if (!ctx) return null;

        const maquinas = grupo.map(d => d.maquina || 'Desconhecida');
        const posicaoInicial = indice * 5 + 1;
        const labels = maquinas.map((maquina, posicaoNoGrupo) => {
            const posicaoGlobal = posicaoInicial + posicaoNoGrupo;
            return `${formatarPosicaoOrdinal(posicaoGlobal)} - ${maquina}`;
        });
        const valores = grupo.map(d => Number(d.total) || 0);

        return new Chart(ctx, {
            type: 'pie',
            data: {
                labels: labels,
                datasets: [{
                    data: valores,
                    backgroundColor: labels.map((_, colorIndex) => palette[colorIndex % palette.length])
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percent = total > 0 ? ((context.parsed / total) * 100).toFixed(1) : '0.0';
                                const item = grupo[context.dataIndex] || {};
                                const tipo = item.tipo_maquina || 'N/A';
                                return [
                                    `${context.label}: ${context.parsed.toLocaleString('pt-BR')} m (${percent}%)`,
                                    `Tipo: ${tipo}`
                                ];
                            }
                        }
                    }
                },
                onClick: (event, elements) => {
                    if (elements.length > 0) {
                        const index = elements[0].index;
                        const maquina = maquinas[index];
                        showDetalhesMaquina(maquina);
                    }
                }
            }
        });
    }).filter(Boolean);
}

function createProducaoTurnosChart(dados) {
    const ctx = document.getElementById('chart-producao-turnos');
    if (!ctx) return;
    
    if (chartProducaoTurnos) {
        chartProducaoTurnos.destroy();
    }
    
    const dadosOrdenados = ordenarDadosPorTurno(dados || []);
    const labels = dadosOrdenados.map(d => d.turno || 'Desconhecido');
    const valores = dadosOrdenados.map(d => d.total || 0);
    
    chartProducaoTurnos = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: valores,
                backgroundColor: [
                    '#4A90E2',
                    '#50C878',
                    '#FFB84D'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percent = ((context.parsed / total) * 100).toFixed(1);
                            return `${context.label}: ${context.parsed.toLocaleString('pt-BR')} m (${percent}%)`;
                        }
                    }
                }
            },
            onClick: (event, elements) => {
                if (elements.length > 0) {
                    const index = elements[0].index;
                    const turno = labels[index];
                    showDetalhesTurno(turno);
                }
            }
        }
    });
}

function obterPesoOrdemTurno(turno) {
    const turnoTexto = String(turno || '').trim().toUpperCase();
    const turnoNormalizado = turnoTexto.replace(/^TURNO\s+/, '').trim();

    const ordemPreferencial = {
        A: 0,
        B: 1,
        C: 2
    };

    if (Object.prototype.hasOwnProperty.call(ordemPreferencial, turnoNormalizado)) {
        return ordemPreferencial[turnoNormalizado];
    }

    return 99;
}

function ordenarDadosPorTurno(dados = []) {
    return [...dados].sort((a, b) => {
        const turnoA = a?.turno || '';
        const turnoB = b?.turno || '';

        const ordemA = obterPesoOrdemTurno(turnoA);
        const ordemB = obterPesoOrdemTurno(turnoB);

        if (ordemA !== ordemB) {
            return ordemA - ordemB;
        }

        return String(turnoA).localeCompare(String(turnoB), 'pt-BR', { numeric: true });
    });
}

function extrairNumeroSequenciaMaquina(valor) {
    const texto = String(valor || '');
    const match = texto.match(/\d+/);
    return match ? parseInt(match[0], 10) : Number.MAX_SAFE_INTEGER;
}

function ordenarEficienciaPorSequenciaMaquina(dados = []) {
    return [...dados].sort((a, b) => {
        const chaveA = a.codigo || a.maquina || '';
        const chaveB = b.codigo || b.maquina || '';
        const numeroA = extrairNumeroSequenciaMaquina(chaveA);
        const numeroB = extrairNumeroSequenciaMaquina(chaveB);

        if (numeroA !== numeroB) return numeroA - numeroB;
        return String(chaveA).localeCompare(String(chaveB), 'pt-BR', { numeric: true });
    });
}

function obterParametrosPeriodoDashboard() {
    const periodoFilter = document.getElementById('periodo-filter');
    const periodo = periodoFilter ? periodoFilter.value : '30';

    if (periodo === 'personalizado') {
        const dataInicio = document.getElementById('data-inicio')?.value;
        const dataFim = document.getElementById('data-fim')?.value;
        return { data_inicio: dataInicio, data_fim: dataFim };
    }

    return calcularParametrosPeriodo(periodo);
}

async function showDetalhesEficienciaMaquina(maquinaNome) {
    const modal = document.getElementById('modal-eficiencia-maquina');
    const modalTitle = document.getElementById('modal-eficiencia-maquina-title');
    const loading = document.getElementById('eficiencia-maquina-loading');
    const content = document.getElementById('eficiencia-maquina-content');
    const info = document.getElementById('eficiencia-maquina-info');
    const metricas = document.getElementById('eficiencia-maquina-metricas');
    const analise = document.getElementById('eficiencia-maquina-analise');

    if (!modal || !loading || !content) return;

    modal.style.display = 'flex';
    loading.style.display = 'flex';
    content.style.display = 'none';
    info.innerHTML = '';
    if (metricas) metricas.innerHTML = '';
    if (analise) analise.innerHTML = '';

    modalTitle.innerHTML = `<i class='fas fa-percentage'></i> Eficiência da Máquina: <b>${maquinaNome}</b>`;

    const parametros = obterParametrosPeriodoDashboard();
    if (!parametros?.data_inicio || !parametros?.data_fim) {
        info.innerHTML = '<p>Período inválido para carregar os dados da máquina.</p>';
        loading.style.display = 'none';
        content.style.display = 'block';
        return;
    }

    // Capturar filtro de turno
    const turnoSelect = document.getElementById('Turno');
    const turnoSelecionado = turnoSelect ? turnoSelect.value : '';
    
    console.log('🔍 Abrindo modal de eficiência da máquina:', maquinaNome);
    console.log('🔍 Filtro de turno aplicado:', turnoSelecionado || 'Todos os turnos');

    // Buscar dados de eficiência da máquina
    let maquinaData = null;
    let responseData = null;
    try {
        let url = `/relatorios/eficiencia-maquinas?data_inicio=${parametros.data_inicio}&data_fim=${parametros.data_fim}`;
        if (turnoSelecionado) {
            url += `&turno=${encodeURIComponent(turnoSelecionado)}`;
        }
        console.log('🔗 URL de eficiência da máquina:', url);
        const resp = await apiRequest(url);
        responseData = resp;

        if (resp.success && Array.isArray(resp.data)) {
            maquinaData = resp.data.find(item => item.maquina === maquinaNome || item.codigo === maquinaNome);

            if (!maquinaData) {
                info.innerHTML = '<p>Não foram encontrados dados para esta máquina no período selecionado.</p>';
                loading.style.display = 'none';
                content.style.display = 'block';
                return;
            }

            // Calcular dias trabalhados
            const dataInicio = new Date(parametros.data_inicio);
            const dataFim = new Date(parametros.data_fim);
            const diasTrabalhados = Math.max(Math.ceil((dataFim - dataInicio) / (1000 * 60 * 60 * 24)), 1);
            
            // Calcular métricas adicionais
            const mediaDiaria = maquinaData.producao_real / diasTrabalhados;
            const diferencaMeta = maquinaData.producao_real - maquinaData.meta_total;
            const percentualMeta = maquinaData.meta_total > 0 ? (diferencaMeta / maquinaData.meta_total) * 100 : 0;
            const diferencaCapacidade = maquinaData.producao_real - maquinaData.capacidade_teorica;
            const percentualCapacidade = maquinaData.capacidade_teorica > 0 ? (diferencaCapacidade / maquinaData.capacidade_teorica) * 100 : 0;

            // Informações gerais
            let infoHtml = `<div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">`;
            infoHtml += `<div><strong><i class="fas fa-calendar-alt"></i> Período:</strong> ${resp.periodo || ''}</div>`;
            if (maquinaData.tipo_maquina) {
                infoHtml += `<div><strong><i class="fas fa-cog"></i> Tipo:</strong> ${maquinaData.tipo_maquina}</div>`;
            }
            if (maquinaData.status) {
                const statusClass = maquinaData.status === 'Ativo' ? 'success' : 'secondary';
                infoHtml += `<div><strong><i class="fas fa-circle"></i> Status:</strong> <span class="badge badge-${statusClass}">${maquinaData.status}</span></div>`;
            }
            infoHtml += `</div>`;
            info.innerHTML = infoHtml;

            // Cards de métricas
            if (metricas) {
                const producaoKg = Number(maquinaData.producao_kg) || 0;
                const mediaKgDiaria = producaoKg / diasTrabalhados;
                
                metricas.innerHTML = `
                    <div style="background: linear-gradient(135deg, #5370ee 0%, #c68cff 100%); color: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                        <div style="font-size: 0.85rem; opacity: 0.9; margin-bottom: 0.5rem;"><i class="fas fa-ruler-combined"></i> Produção em Metros</div>
                        <div style="font-size: 1.5rem; font-weight: bold;">${maquinaData.producao_real.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</div>
                        <div style="font-size: 0.75rem; opacity: 0.8; margin-top: 0.25rem;">Média: ${mediaDiaria.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m/dia</div>
                    </div>
                    <div style="background: linear-gradient(135deg, #29c75e 0%, #67cfbc 100%); color: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                        <div style="font-size: 0.85rem; opacity: 0.9; margin-bottom: 0.5rem;"><i class="fas fa-weight-hanging"></i> Produção em Peso</div>
                        <div style="font-size: 1.5rem; font-weight: bold;">${producaoKg.toLocaleString('pt-BR', {maximumFractionDigits: 0})} kg</div>
                        <div style="font-size: 0.75rem; opacity: 0.8; margin-top: 0.25rem;">Média: ${mediaKgDiaria.toLocaleString('pt-BR', {maximumFractionDigits: 0})} kg/dia</div>
                    </div>
                    <div style="background: linear-gradient(135deg, #f5576c 0%, #f093fb 100%); color: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                        <div style="font-size: 0.85rem; opacity: 0.9; margin-bottom: 0.5rem;"><i class="fas fa-bullseye"></i> Meta Total</div>
                        <div style="font-size: 1.5rem; font-weight: bold;">${maquinaData.meta_total.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</div>
                        <div style="font-size: 0.75rem; opacity: 0.8; margin-top: 0.25rem;">${diferencaMeta >= 0 ? '+' : ''}${diferencaMeta.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m (${percentualMeta >= 0 ? '+' : ''}${percentualMeta.toFixed(1)}%)</div>
                    </div>
                    <div style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); color: white; padding: 1rem; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                        <div style="font-size: 0.85rem; opacity: 0.9; margin-bottom: 0.5rem;"><i class="fas fa-clock"></i> Período Analisado</div>
                        <div style="font-size: 1.5rem; font-weight: bold;">${diasTrabalhados} dias</div>
                        <div style="font-size: 0.75rem; opacity: 0.8; margin-top: 0.25rem;">${dataInicio.toLocaleDateString('pt-BR')} - ${dataFim.toLocaleDateString('pt-BR')}</div>
                    </div>
                `;
            }
        } else {
            info.innerHTML = '<p>Não foi possível carregar os dados da máquina.</p>';
            loading.style.display = 'none';
            content.style.display = 'block';
            return;
        }
    } catch (e) {
        info.innerHTML = '<p>Erro ao buscar dados da máquina.</p>';
        loading.style.display = 'none';
        content.style.display = 'block';
        return;
    }

    // Análise comparativa
    if (analise) {
        let analiseHtml = '<h4 style="margin-top: 0; margin-bottom: 1rem; color: #2c3e50;"><i class="fas fa-chart-line"></i> Análise de Performance</h4>';
        
        // Eficiência vs Meta
        const eficienciaMeta = maquinaData.eficiencia;
        const statusMeta = eficienciaMeta >= 100 ? '✅✅ Superou a meta' : eficienciaMeta >= 90 ? '✅ Meta atingida' : eficienciaMeta >= 80 ? '⚠️ Próximo da meta' : '❌ Abaixo da meta';
        const corMeta = eficienciaMeta >= 100 ? '#5f27ae' : eficienciaMeta >= 90 ? '#3ebe38' : eficienciaMeta >= 80 ? '#f39c12' : '#e74c3c';
        
        analiseHtml += `<div style="margin-bottom: 1rem;">`;
        analiseHtml += `<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">`;
        analiseHtml += `<strong style="color: ${corMeta};">${statusMeta}</strong>`;
        analiseHtml += `<span style="font-size: 1.2rem; font-weight: bold; color: ${corMeta};">${eficienciaMeta.toFixed(2)}%</span>`;
        analiseHtml += `</div>`;
        analiseHtml += `<div style="background: #e8e8e8; height: 8px; border-radius: 4px; overflow: hidden;">`;
        analiseHtml += `<div style="background: ${corMeta}; height: 100%; width: ${Math.min(eficienciaMeta, 100)}%; transition: width 0.3s ease;"></div>`;
        analiseHtml += `</div></div>`;
        
        analise.innerHTML = analiseHtml;
    }

    // Buscar dados detalhados diários
    try {
        let urlDetalhes = `/relatorios/detalhes-maquina?maquina=${encodeURIComponent(maquinaNome)}&data_inicio=${parametros.data_inicio}&data_fim=${parametros.data_fim}`;
        if (turnoSelecionado) {
            urlDetalhes += `&turno=${encodeURIComponent(turnoSelecionado)}`;
        }
        
        const respDetalhes = await apiRequest(urlDetalhes);
        
        if (respDetalhes.success && respDetalhes.data?.por_turno_dia) {
            const dadosPorTurnoDia = respDetalhes.data.por_turno_dia;
            
            if (dadosPorTurnoDia.length > 0) {
                // Agrupar por data
                const dadosAgrupados = {};
                
                dadosPorTurnoDia.forEach(item => {
                    if (!dadosAgrupados[item.data]) {
                        dadosAgrupados[item.data] = {
                            data: item.data,
                            turnos: [],
                            producao_total: 0,
                            meta_total: 0
                        };
                    }
                    
                    dadosAgrupados[item.data].turnos.push(item);
                    dadosAgrupados[item.data].producao_total += item.total;
                    dadosAgrupados[item.data].meta_total += (item.meta_total || 0);
                });
                
                // Ordenar por data (mais recente primeiro)
                const datasOrdenadas = Object.values(dadosAgrupados).sort((a, b) => {
                    return new Date(b.data) - new Date(a.data);
                });
                
                // Adicionar seção de detalhes diários
                const detalhesContainer = document.createElement('div');
                detalhesContainer.id = 'detalhes-diarios-container';
                detalhesContainer.style.marginTop = '1.5rem';
                
                let detalhesHtml = '<h4 style="margin-top: 0; margin-bottom: 1rem; color: #2c3e50;"><i class="fas fa-calendar-alt"></i> Produção Diária por Turno</h4>';
                detalhesHtml += '<div style="max-height: 450px; overflow-y: auto; padding-right: 10px;">';
                
                datasOrdenadas.forEach(diaData => {
                    const dataFormatada = new Date(diaData.data + 'T00:00:00').toLocaleDateString('pt-BR', {
                        day: '2-digit',
                        month: '2-digit',
                        year: 'numeric',
                        weekday: 'short'
                    });
                    
                    // Calcular eficiência do dia usando a meta real do dia
                    const metaDiaria = diaData.meta_total || 0;
                    const eficienciaDiaria = metaDiaria > 0 ? (diaData.producao_total / metaDiaria * 100) : 0;
                    const corEficiencia = eficienciaDiaria >= 100 ? '#27ae60' : eficienciaDiaria >= 80 ? '#f39c12' : '#e74c3c';
                    
                    detalhesHtml += `
                        <div style="background: white; border: 1px solid #ddd; border-left: 4px solid ${corEficiencia}; border-radius: 6px; padding: 15px; margin-bottom: 12px; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                                <div>
                                    <strong style="font-size: 1.05rem; color: #2c3e50;">
                                        <i class="fas fa-calendar-day"></i> ${dataFormatada}
                                    </strong>
                                </div>
                                <div style="text-align: right;">
                                    <div style="font-size: 0.85rem; color: #7f8c8d;">Produção Total</div>
                                    <strong style="font-size: 1.1rem; color: ${corEficiencia};">
                                        ${diaData.producao_total.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m
                                    </strong>
                                    ${metaDiaria > 0 ? `
                                    <div style="font-size: 0.75rem; color: #95a5a6; margin-top: 2px;">
                                        Meta: ${metaDiaria.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m (${eficienciaDiaria.toFixed(2)}%)
                                    </div>
                                    ` : ''}
                                </div>
                            </div>
                            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px;">
                    `;
                    
                    // Ordenar turnos (A, B, C, Horário Comercial)
                    const ordemTurnos = {'Turno A': 1, 'Turno B': 2, 'Turno C': 3, 'Horário Comercial': 4};
                    diaData.turnos.sort((a, b) => {
                        return (ordemTurnos[a.turno] || 99) - (ordemTurnos[b.turno] || 99);
                    });
                    
                    diaData.turnos.forEach(turno => {
                        const metaTurno = turno.meta_total || 0;
                        const eficienciaTurno = metaTurno > 0 ? (turno.total / metaTurno * 100) : 0;
                        const corTurno = eficienciaTurno >= 100 ? '#27ae60' : eficienciaTurno >= 80 ? '#f39c12' : '#e74c3c';
                        
                        detalhesHtml += `
                            <div style="background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); border-radius: 6px; padding: 12px; position: relative; overflow: hidden;">
                                <div style="position: absolute; top: 0; right: 0; width: 60px; height: 60px; background: ${corTurno}; opacity: 0.1; border-radius: 0 6px 0 100%;"></div>
                                <div style="position: relative; z-index: 1;">
                                    <div style="font-size: 0.8rem; color: #7f8c8d; margin-bottom: 4px;">
                                        <i class="fas fa-clock"></i> ${turno.turno}
                                    </div>
                                    <div style="font-size: 1.15rem; font-weight: bold; color: #2c3e50; margin-bottom: 4px;">
                                        ${turno.total.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m
                                    </div>
                                    <div style="font-size: 0.75rem; color: #95a5a6;">
                                        ${turno.total_kg.toLocaleString('pt-BR', {maximumFractionDigits: 0})} kg
                                    </div>
                                    <div style="margin-top: 6px; padding-top: 6px; border-top: 1px solid rgba(0,0,0,0.1);">
                                        <div style="display: flex; justify-content: space-between; align-items: center;">
                                            <span style="font-size: 0.8rem; font-weight: bold; color: ${corTurno};">
                                                ${eficienciaTurno.toFixed(2)}%
                                            </span>
                                            <span style="font-size: 0.7rem; color: #95a5a6;">
                                                ${turno.leituras} leitura${turno.leituras !== 1 ? 's' : ''}
                                            </span>
                                        </div>
                                        ${metaTurno > 0 ? `
                                        <div style="font-size: 0.7rem; color: #7f8c8d; margin-top: 4px;">
                                            Meta: ${metaTurno.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m
                                        </div>
                                        ` : ''}
                                    </div>
                                </div>
                            </div>
                        `;
                    });
                    
                    detalhesHtml += `
                            </div>
                        </div>
                    `;
                });
                
                detalhesHtml += '</div>';
                
                detalhesContainer.innerHTML = detalhesHtml;
                
                // Inserir após a seção de análise
                if (analise && analise.parentNode) {
                    const existingDetalhes = document.getElementById('detalhes-diarios-container');
                    if (existingDetalhes) {
                        existingDetalhes.remove();
                    }
                    analise.parentNode.insertBefore(detalhesContainer, analise.nextSibling);
                }
            }
        }
    } catch (e) {
        console.error('Erro ao carregar detalhes diários:', e);
    }

    loading.style.display = 'none';
    content.style.display = 'block';
}


function updateEficienciaChart(dados) {
    const ctx = document.getElementById('chart-eficiencia-maquinas');
    if (!ctx) return;
    
    if (chartEficienciaMaquinas) {
        chartEficienciaMaquinas.destroy();
    }
    
    // Atualizar título do card com filtro de turno ativo
    const turnoFilter = document.getElementById('Turno');
    const turnoSelecionado = turnoFilter ? turnoFilter.value : '';
    const chartCard = ctx.closest('.chart-card');
    if (chartCard) {
        const cardTitle = chartCard.querySelector('.card-title');
        if (cardTitle) {
            let tituloBase = 'Eficiência por Máquina no Período';
            if (turnoSelecionado) {
                cardTitle.innerHTML = `<i class="fas fa-chart-bar"></i> ${tituloBase} <span style="color: #4A90E2; font-weight: normal; font-size: 0.9em;">- ${turnoSelecionado}</span>`;
            } else {
                cardTitle.innerHTML = `<i class="fas fa-chart-bar"></i> ${tituloBase}`;
            }
        }
    }
    
    // Filtrar dados baseado no tipo de tecido selecionado
    const tipoTecidoSelect = document.getElementById('tipo-tecido-filter');
    const tipoTecidoSelecionado = tipoTecidoSelect ? tipoTecidoSelect.value : 'todos';
    
    let dadosFiltrados = dados;
    
    // Se não for "todos", filtrar as máquinas pelo tipo de tecido
    if (tipoTecidoSelecionado && tipoTecidoSelecionado !== 'todos') {
        dadosFiltrados = dados.filter(d => {
            // Verificar se a máquina possui o tipo de tecido selecionado
            if (!d.tipo_maquina) return false;
            
            // Normalizar para comparação (remover espaços e converter para maiúsculas)
            const tipoMaquina = d.tipo_maquina.trim().toUpperCase();
            const tipoSelecionado = tipoTecidoSelecionado.trim().toUpperCase();
            
            // Se a máquina é "AMBOS", mostrar sempre
            if (tipoMaquina === 'AMBOS') return true;
            
            // Caso contrário, verificar se corresponde ao tipo selecionado
            return tipoMaquina === tipoSelecionado;
        });
    }
    
    dadosFiltrados = ordenarEficienciaPorSequenciaMaquina(dadosFiltrados);

    // Se não houver dados após filtro, mostrar mensagem
    if (dadosFiltrados.length === 0) {
        ctx.parentElement.innerHTML = '<p style="text-align: center; padding: 40px; color: #666;">Nenhuma máquina encontrada para o tipo de tecido selecionado</p>';
        return;
    }
    
    const labels = dadosFiltrados.map(d => d.maquina || 'Desconhecida');
    const eficiencias = dadosFiltrados.map(d => d.eficiencia || 0);
    
    chartEficienciaMaquinas = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Eficiência (%)',
                data: eficiencias,
                backgroundColor: eficiencias.map(e => e >= 85 ? '#50C878' : e >= 70 ? '#FFB84D' : '#E74C3C')
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const index = context.dataIndex;
                            const maquina = dadosFiltrados[index];
                            const tipo = maquina.tipo_maquina || 'N/A';
                            const turnoInfo = turnoSelecionado ? `Turno: ${turnoSelecionado}` : 'Todos os turnos';
                            return [
                                `Eficiência: ${context.parsed.y.toFixed(2)}%`,
                                `Tipo: ${tipo}`,
                                turnoInfo,
                                'Clique na barra para abrir detalhes'
                            ];
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            },
            onClick: (event, elements) => {
                if (!elements || !elements.length) return;
                const index = elements[0].index;
                const maquinaSelecionada = dadosFiltrados[index]?.maquina;
                if (maquinaSelecionada) {
                    showDetalhesEficienciaMaquina(maquinaSelecionada);
                }
            }
        }
    });
}

function formatarData(dataStr) {
    if (!dataStr) return '';
    const data = new Date(dataStr + 'T00:00:00');
    return data.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
}

function showEmptyState() {
    console.log('Exibindo estado vazio - Nenhum dado de produção no período');
    const chartsContainer = document.querySelector('.charts-container');
    if (chartsContainer) {
        chartsContainer.innerHTML = `
            <div class="empty-state" style="
                grid-column: 1 / -1;
                text-align: center;
                padding: 60px 20px;
                background: var(--card-bg);
                border-radius: 8px;
                border: 2px dashed var(--border-color);
            ">
                <i class="fas fa-chart-line" style="font-size: 64px; margin-bottom: 20px; opacity: 0.3; color: var(--text-muted);"></i>
                <h3 style="color: var(--text-color); margin-bottom: 10px;">Nenhum dado de produção encontrado</h3>
                <p style="color: var(--text-muted); margin-bottom: 5px;">Não há dados de produção para o período selecionado.</p>
                <p style="color: var(--text-muted); font-size: 14px; margin-top: 15px;">
                    <i class="fas fa-info-circle"></i>
                    <strong>Dica:</strong> Cadastre leituras em <strong>"Leituras de Contador"</strong> para visualizar estatísticas de produção.
                </p>
            </div>
        `;
    }
}

function showErrorState() {
    console.error('Exibindo estado de erro');
    const chartsContainer = document.querySelector('.charts-container');
    if (chartsContainer) {
        chartsContainer.innerHTML = `
            <div class="error-state">
                <i class="fas fa-exclamation-triangle"></i>
                <h3>Erro ao carregar dados</h3>
                <p>Ocorreu um erro ao carregar os dados do dashboard. Tente novamente.</p>
                <button onclick="initializeRelatorios()" class="btn btn-primary">
                    <i class="fas fa-sync-alt"></i>
                    Tentar novamente
                </button>
            </div>
        `;
    }
}

function exportData() {
    console.log('Exportando dados...');
    showInfo('Funcionalidade de exportação em desenvolvimento');
}

// Funções de detalhes (placeholders)
async function showDetalhesTurno(turno) {
    console.log('Detalhes do turno:', turno);
    showInfo('Funcionalidade em desenvolvimento');
}

async function showDetalhesMaquina(maquina) {
    console.log('Detalhes da máquina:', maquina);
    showInfo('Funcionalidade em desenvolvimento');
}

function closeDetalhesModal() {
    // Compatibilidade com código antigo - redireciona para closeModal
    closeModal('modal-eficiencia');
}

// Função genérica para fechar modais
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        // Remover classe 'active' (CSS controla a visibilidade)
        modal.classList.remove('active');
        // Limpar qualquer inline style para não interferir na próxima abertura
        modal.style.display = '';
    }
}

function configurarAbasModalProducao(somenteEvolucaoETurno = false) {
    const btnPorMaquina = document.querySelector('.tab-btn[data-tab="por-maquina"]');
    const btnTabela = document.querySelector('.tab-btn[data-tab="tabela-detalhada"]');
    const btnPorTurno = document.querySelector('.tab-btn[data-tab="por-turno"]');

    const tabPorMaquina = document.getElementById('tab-por-maquina');
    const tabTabela = document.getElementById('tab-tabela-detalhada');
    const tabPorTurno = document.getElementById('tab-por-turno');
    const tabEvolucao = document.getElementById('tab-evolucao-diaria');

    if (btnPorTurno) {
        btnPorTurno.innerHTML = somenteEvolucaoETurno
            ? '<i class="fas fa-chart-pie"></i> Por Turno (dia a dia)'
            : '<i class="fas fa-chart-pie"></i> Por Turno';
        // Controlar visibilidade da aba Por Turno
        btnPorTurno.style.display = somenteEvolucaoETurno ? '' : 'none';
    }

    if (btnPorMaquina) btnPorMaquina.style.display = somenteEvolucaoETurno ? 'none' : '';
    if (btnTabela) btnTabela.style.display = somenteEvolucaoETurno ? 'none' : '';
    if (tabPorMaquina) tabPorMaquina.style.display = somenteEvolucaoETurno ? 'none' : '';
    if (tabTabela) tabTabela.style.display = somenteEvolucaoETurno ? 'none' : '';
    if (tabPorTurno) tabPorTurno.style.display = somenteEvolucaoETurno ? '' : 'none';

    if (somenteEvolucaoETurno) {
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
        const btnEvolucao = document.querySelector('.tab-btn[data-tab="evolucao-diaria"]');
        if (btnEvolucao) btnEvolucao.classList.add('active');
        if (tabEvolucao) tabEvolucao.classList.add('active');
    } else {
        // Quando não é "somente evolução e turno", garantir que Evolução Diária está ativa
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
        const btnEvolucao = document.querySelector('.tab-btn[data-tab="evolucao-diaria"]');
        if (btnEvolucao) btnEvolucao.classList.add('active');
        if (tabEvolucao) tabEvolucao.classList.add('active');
    }
}

// Função para mostrar detalhes de produção
async function showDetalhesProducao(tipo) {
    const modal = document.getElementById('modal-producao');
    const modalTitle = document.getElementById('modal-producao-title');
    const loading = document.getElementById('producao-loading');
    const content = document.getElementById('producao-content');
    
    // Definir título baseado no tipo
    const titulos = {
        'total': 'Produção Total (metros)',
        'total-kg': 'Produção Total (kg)',
        'corpo': 'Produção Corpo (metros)',
        'corpo-kg': 'Produção Corpo (kg)',
        'fundo': 'Produção Fundo (metros)',
        'fundo-kg': 'Produção Fundo (kg)'
    };
    
    modalTitle.innerHTML = `<i class="fas fa-chart-line"></i> Detalhes - ${titulos[tipo] || 'Produção'}`;
    configurarAbasModalProducao(false);
    
    // Mostrar modal e loading
    modal.style.display = 'flex';
    loading.style.display = 'flex';
    content.style.display = 'none';
    
    try {
        // Obter parâmetros do período atual
        const periodoFilter = document.getElementById('periodo-filter');
        const periodo = periodoFilter ? periodoFilter.value : '30';
        
        let parametros;
        if (periodo === 'personalizado') {
            const dataInicio = document.getElementById('data-inicio').value;
            const dataFim = document.getElementById('data-fim').value;
            parametros = { data_inicio: dataInicio, data_fim: dataFim };
        } else {
            parametros = calcularParametrosPeriodo(periodo);
        }
        
        // Buscar dados do dashboard
        let url = '/relatorios/dashboard';
        if (parametros) {
            url += `?data_inicio=${parametros.data_inicio}&data_fim=${parametros.data_fim}`;
        }
        
        // Aplicar filtro de turno se selecionado
        const turnoFilter = document.getElementById('Turno');
        const turnoSelecionado = turnoFilter ? turnoFilter.value : '';
        if (turnoSelecionado) {
            url += `&turno=${encodeURIComponent(turnoSelecionado)}`;
        }
        
        // Aplicar filtro de tipo de tecido se necessário
        let tipoTecidoFiltro = '';
        if (tipo.includes('corpo')) {
            tipoTecidoFiltro = 'Corpo';
        } else if (tipo.includes('fundo')) {
            tipoTecidoFiltro = 'Fundo';
        }
        
        if (tipoTecidoFiltro) {
            url += `&tipo_tecido=${tipoTecidoFiltro}`;
        }
        
        const response = await apiRequest(url);
        
        if (!response.success || !response.data) {
            throw new Error('Não foi possível carregar os dados');
        }
        
        const data = response.data;
        
        const configuracaoDetalhe = obterConfiguracaoDetalheProducao(tipo, data);

        const totalPrincipalEl = document.getElementById('prod-total-metros');
        const totalSecundarioEl = document.getElementById('prod-total-kg');
        const cardPrincipal = totalPrincipalEl ? totalPrincipalEl.closest('.detail-card') : null;
        const cardSecundario = totalSecundarioEl ? totalSecundarioEl.closest('.detail-card') : null;

        if (totalPrincipalEl) {
            totalPrincipalEl.textContent = `${Number(configuracaoDetalhe.valorPrincipal || 0).toLocaleString('pt-BR', {
                minimumFractionDigits: 0,
                maximumFractionDigits: configuracaoDetalhe.unidade === 'kg' ? 2 : 0
            })} ${configuracaoDetalhe.unidade}`;
            const labelPrincipal = totalPrincipalEl.parentElement?.querySelector('p');
            if (labelPrincipal) {
                labelPrincipal.textContent = configuracaoDetalhe.unidade === 'kg' ? 'Total (kg)' : 'Total (m)';
            }
        }

        if (cardPrincipal) cardPrincipal.style.display = '';
        if (cardSecundario) cardSecundario.style.display = 'none';

        document.getElementById('prod-maquinas').textContent = data.total_maquinas || 0;
        document.getElementById('prod-turnos').textContent = (data.por_turno || []).length;
        
        const porDiaBase = data.por_dia || [];
        const porMaquinaBase = data.por_maquina || data.producao_por_maquina || [];
        const porTurnoBase = data.por_turno || data.producao_por_turno || [];

        const porDia = aplicarUnidadeNaSerie(porDiaBase, configuracaoDetalhe.fatorConversao, 'total');
        const porMaquina = aplicarUnidadeNaSerie(porMaquinaBase, configuracaoDetalhe.fatorConversao, 'total');
        const porTurno = aplicarUnidadeNaSerie(porTurnoBase, configuracaoDetalhe.fatorConversao, 'total');

        createProdDiariaChart(porDia, { unidade: configuracaoDetalhe.unidade });
        createProdMaquinasChart(porMaquina, { unidade: configuracaoDetalhe.unidade });
        createProdTurnosChart(porTurno, { unidade: configuracaoDetalhe.unidade });
        renderTabelaProducao(data, {
            unidade: configuracaoDetalhe.unidade,
            tipo,
            fatorConversao: configuracaoDetalhe.fatorConversao
        });
        
        // Esconder loading e mostrar conteúdo
        loading.style.display = 'none';
        content.style.display = 'block';
        
    } catch (error) {
        console.error('Erro ao carregar detalhes da produção:', error);
        loading.innerHTML = `
            <div class="error-state">
                <i class="fas fa-exclamation-triangle"></i>
                <p>Erro ao carregar detalhes</p>
                <small>${error.message}</small>
            </div>
        `;
    }
}

function obterConfiguracaoDetalheProducao(tipo, data) {
    const configuracoes = {
        total: { valorM: Number(data.producao_total || 0), valorKg: Number(data.producao_total_kg || 0), unidade: 'm' },
        'total-kg': { valorM: Number(data.producao_total || 0), valorKg: Number(data.producao_total_kg || 0), unidade: 'kg' },
        corpo: { valorM: Number(data.producao_corpo || 0), valorKg: Number(data.producao_corpo_kg || 0), unidade: 'm' },
        'corpo-kg': { valorM: Number(data.producao_corpo || 0), valorKg: Number(data.producao_corpo_kg || 0), unidade: 'kg' },
        fundo: { valorM: Number(data.producao_fundo || 0), valorKg: Number(data.producao_fundo_kg || 0), unidade: 'm' },
        'fundo-kg': { valorM: Number(data.producao_fundo || 0), valorKg: Number(data.producao_fundo_kg || 0), unidade: 'kg' }
    };

    const cfg = configuracoes[tipo] || configuracoes.total;
    const fatorKgPorMetro = cfg.valorM > 0 ? (cfg.valorKg / cfg.valorM) : 0;

    return {
        unidade: cfg.unidade,
        valorPrincipal: cfg.unidade === 'kg' ? cfg.valorKg : cfg.valorM,
        fatorConversao: cfg.unidade === 'kg' ? fatorKgPorMetro : 1
    };
}

function aplicarUnidadeNaSerie(serie, fatorConversao = 1, campoValor = 'total') {
    const fator = Number.isFinite(fatorConversao) ? fatorConversao : 0;
    return (serie || []).map(item => {
        const totalBase = Number(item?.[campoValor] || 0);
        return {
            ...item,
            [campoValor]: totalBase * fator
        };
    });
}

function exportDetalhes() {
    console.log('Exportando detalhes...');
    showInfo('Funcionalidade em desenvolvimento');
}

// RELATÓRIO DE PREMIAÇÕES

async function carregarRelatorioPremiacao(periodo = 'mes_atual') {
    const loadingEl = document.getElementById('loading-premiacao');
    const containerEl = document.getElementById('relatorio-premiacao-container');
    
    if (loadingEl) loadingEl.style.display = 'block';
    if (containerEl) containerEl.innerHTML = '';
    
    try {
        const response = await apiRequest(`/metas/relatorio-premiacao?periodo=${periodo}`);
        
        if (response.success) {
            exibirRelatorioPremiacao(response.data, response.resumo);
        } else {
            throw new Error(response.error || 'Erro ao carregar relatório');
        }
    } catch (error) {
        console.error('Erro ao carregar relatório de premiações:', error);
        if (containerEl) {
            containerEl.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-exclamation-circle"></i>
                    <p>Erro ao carregar relatório de premiações</p>
                </div>
            `;
        }
    } finally {
        if (loadingEl) loadingEl.style.display = 'none';
    }
}

function exibirRelatorioPremiacao(dados, resumo) {
    const container = document.getElementById('relatorio-premiacao-container');
    
    if (!dados || dados.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-inbox"></i>
                <h3>Nenhuma premiação no período</h3>
                <p>Não há colaboradores que atingiram as metas no período selecionado.</p>
            </div>
        `;
        
        // Atualizar resumo
        document.getElementById('total-colaboradores').textContent = '0';
        document.getElementById('colaboradores-premiados').textContent = '0';
        document.getElementById('total-pagar').textContent = 'R$ 0,00';
        return;
    }
    
    // Criar tabela
    let html = `
        <div class="table-responsive">
            <table class="table">
                <thead>
                    <tr>
                        <th>Posição</th>
                        <th>Colaborador</th>
                        <th>Produção</th>
                        <th>Meta</th>
                        <th>Atingimento</th>
                        <th>Metas Conquistadas</th>
                        <th class="text-right">Valor a Pagar</th>
                    </tr>
                </thead>
                <tbody>
    `;
    
    dados.forEach((colaborador, index) => {
        const posicao = index + 1;
        const medalha = posicao === 1 ? '' : posicao === 2 ? '' : posicao === 3 ? '' : '';
        
        const percentualClass = colaborador.percentual >= 100 ? 'success' :
                                colaborador.percentual >= 85 ? 'warning' : 'danger';
        
        const metasHtml = colaborador.premiacoes.length > 0
            ? colaborador.premiacoes.map(p => `
                <div class="premiacao-item">
                    <span class="badge badge-success">${p.nome_meta}</span>
                    <small>Base: R$ ${p.valor_base.toFixed(2)} | Total: R$ ${p.valor_total.toFixed(2)}</small>
                </div>
            `).join('')
            : '<span class="text-muted">Nenhuma</span>';
        
        html += `
            <tr>
                <td class="text-center">
                    <strong>${medalha} ${posicao}º</strong>
                </td>
                <td>
                    <strong>${colaborador.nome}</strong>
                    <br><small class="text-muted">${colaborador.total_leituras} leituras</small>
                </td>
                <td>${colaborador.producao_total.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</td>
                <td>${colaborador.meta_total.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</td>
                <td>
                    <span class="badge badge-${percentualClass}">
                        ${colaborador.percentual.toFixed(1)}%
                    </span>
                </td>
                <td>${metasHtml}</td>
                <td class="text-right">
                    <strong class="text-success" style="font-size: 1.1em;">
                        R$ ${colaborador.valor_total.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}
                    </strong>
                </td>
            </tr>
        `;
    });
    
    html += `
                </tbody>
            </table>
        </div>
    `;
    
    container.innerHTML = html;
    
    // Atualizar resumo
    document.getElementById('total-colaboradores').textContent = resumo.total_colaboradores;
    document.getElementById('colaboradores-premiados').textContent = resumo.colaboradores_premiados;
    document.getElementById('total-pagar').textContent = 
        'R$ ' + resumo.total_a_pagar.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
}

function exportarRelatorioPremiacao() {
    const periodo = document.getElementById('periodo-premiacao').value;
    
    // Fazer download via API
    window.open(`/api/metas/relatorio-premiacao?periodo=${periodo}&formato=excel`, '_blank');
    
    showSuccess('Exportação iniciada! O arquivo será baixado em instantes.');
}

// INTERATIVIDADE DOS GRÁFICOS

let currentDetalhesData = null;
let chartDetalheMaquinas = null;
let chartDetalheOperadores = null;
let chartDetalheDias = null;

async function showDetalhesTurno(turno) {
    try {
        // Abrir modal de produção
        const modal = document.getElementById('modal-producao');
        const modalTitle = document.getElementById('modal-producao-title');
        const loadingState = document.getElementById('producao-loading');
        const contentState = document.getElementById('producao-content');
        
        if (!modal || !modalTitle || !loadingState || !contentState) {
            console.error('Elementos do modal não encontrados');
            return;
        }
        
        modal.style.display = 'flex';
        modalTitle.textContent = `Detalhes - ${turno}`;
        configurarAbasModalProducao(false);
        loadingState.style.display = 'flex';
        contentState.style.display = 'none';
        
        // Buscar dados
        const periodo = document.getElementById('periodo-filter').value;
        let url = `/relatorios/detalhes-turno?turno=${turno}`;
        
        if (periodo === 'personalizado') {
            const dataInicio = document.getElementById('data-inicio').value;
            const dataFim = document.getElementById('data-fim').value;
            url += `&data_inicio=${dataInicio}&data_fim=${dataFim}`;
        } else if (!isNaN(periodo)) {
            url += `&dias=${periodo}`;
        }
        
        const response = await apiRequest(url);
        
        if (response.success && response.data) {
            currentDetalhesData = response.data;
            renderDetalhes(response.data);
            loadingState.style.display = 'none';
            contentState.style.display = 'block';
        } else {
            showError('Erro ao carregar detalhes');
            closeModal('modal-producao');
        }
        
    } catch (error) {
        console.error('Erro ao carregar detalhes do turno:', error);
        showError('Erro ao carregar detalhes');
        closeModal('modal-producao');
    }
}

async function showDetalhesMaquina(maquina) {
    try {
        const modal = document.getElementById('modal-producao');
        const modalTitle = document.getElementById('modal-producao-title');
        const loadingState = document.getElementById('producao-loading');
        const contentState = document.getElementById('producao-content');
        
        if (!modal || !modalTitle || !loadingState || !contentState) {
            console.error('Elementos do modal não encontrados');
            return;
        }
        
        modal.style.display = 'flex';
        modalTitle.textContent = `Detalhes - ${maquina}`;
        configurarAbasModalProducao(true);
        loadingState.style.display = 'flex';
        contentState.style.display = 'none';
        
        const periodo = document.getElementById('periodo-filter').value;
        let url = `/relatorios/detalhes-maquina?maquina=${encodeURIComponent(maquina)}`;
        
        if (periodo === 'personalizado') {
            const dataInicio = document.getElementById('data-inicio').value;
            const dataFim = document.getElementById('data-fim').value;
            url += `&data_inicio=${dataInicio}&data_fim=${dataFim}`;
        } else if (!isNaN(periodo)) {
            url += `&dias=${periodo}`;
        }
        
        const response = await apiRequest(url);
        
        if (response.success && response.data) {
            currentDetalhesData = response.data;
            renderDetalhesMaquina(response.data);
            loadingState.style.display = 'none';
            contentState.style.display = 'block';
        } else {
            showError('Erro ao carregar detalhes');
            closeModal('modal-producao');
        }
        
    } catch (error) {
        console.error('Erro ao carregar detalhes da máquina:', error);
        showError('Erro ao carregar detalhes');
        closeModal('modal-producao');
    }
}

function renderDetalhes(data) {
    // Atualizar cards do modal de produção
    const totalMetros = document.getElementById('prod-total-metros');
    const totalKg = document.getElementById('prod-total-kg');
    const maquinas = document.getElementById('prod-maquinas');
    const turnos = document.getElementById('prod-turnos');

    if (totalMetros) totalMetros.textContent = (data.resumo?.producao_total || 0).toLocaleString('pt-BR') + ' m';
    if (totalKg) totalKg.textContent = (data.resumo?.producao_total_kg || 0).toLocaleString('pt-BR') + ' kg';
    if (maquinas) maquinas.textContent = data.resumo?.maquinas ?? '-';
    if (turnos) turnos.textContent = data.resumo?.operadores ?? '-';

    // Gráficos do modal de produção
    // Evolução diária
    createProdDiariaChart(data.por_dia || []);

    // Por máquina: transformar {nome,total} em {maquina,total}
    const porMaquina = (data.por_maquina || []).map(m => ({ maquina: m.nome || m.maquina, total: m.total }));
    createProdMaquinasChart(porMaquina);

    // Por turno: para detalhes de turno não há lista; mostrar um donut com o turno selecionado
    const porTurno = data.por_turno || (data.turno ? [{ turno: data.turno, total: data.resumo?.producao_total || 0 }] : []);
    createProdTurnosChart(porTurno);

    // Tabela detalhada (por dia)
    renderTabelaProducao({ por_dia: data.por_dia }, 'total');
}

function renderDetalhesMaquina(data) {
    // Atualizar cards do modal de produção
    const totalMetros = document.getElementById('prod-total-metros');
    const totalKg = document.getElementById('prod-total-kg');
    const maquinas = document.getElementById('prod-maquinas');
    const turnos = document.getElementById('prod-turnos');

    if (totalMetros) totalMetros.textContent = (data.resumo?.producao_total || 0).toLocaleString('pt-BR') + ' m';
    if (totalKg) totalKg.textContent = (data.resumo?.producao_total_kg || 0).toLocaleString('pt-BR') + ' kg';
    if (maquinas) maquinas.textContent = `1 (${data.maquina?.codigo || '-'})`;
    if (turnos) turnos.textContent = data.resumo?.turnos ?? '-';

    configurarAbasModalProducao(true);

    // Gráficos do modal de produção
    createProdDiariaChart(data.por_dia || [], { unidade: 'm' });
    createProdTurnosChart(data.por_turno_dia || [], { unidade: 'm' });
}

function createChartDetalheMaquinas(dados) {
    const ctx = document.getElementById('chart-detalhe-maquinas');
    if (!ctx) return;
    
    // Destruir gráfico existente usando Chart.getChart
    const existingChart = Chart.getChart(ctx);
    if (existingChart) {
        existingChart.destroy();
    }
    
    // Também limpar a variável global se existir
    if (chartDetalheMaquinas) {
        try {
            chartDetalheMaquinas.destroy();
        } catch (e) {
            // Ignorar erro se já foi destruído
        }
    }
    
    const labels = dados.map(d => d.nome || d.turno);
    const valores = dados.map(d => d.total);
    
    chartDetalheMaquinas = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Produção (metros)',
                data: valores,
                backgroundColor: '#3b82f6',
                borderColor: '#2563eb',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: value => value.toLocaleString('pt-BR') + ' m'
                    }
                }
            }
        }
    });
}

function createChartDetalheOperadores(dados) {
    const ctx = document.getElementById('chart-detalhe-operadores');
    if (!ctx) return;
    
    // Destruir gráfico existente usando Chart.getChart
    const existingChart = Chart.getChart(ctx);
    if (existingChart) {
        existingChart.destroy();
    }
    
    // Também limpar a variável global se existir
    if (chartDetalheOperadores) {
        try {
            chartDetalheOperadores.destroy();
        } catch (e) {
            // Ignorar erro se já foi destruído
        }
    }
    
    const labels = dados.map(d => d.operador);
    const valores = dados.map(d => d.total);
    
    chartDetalheOperadores = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Produção (metros)',
                data: valores,
                backgroundColor: '#10b981',
                borderColor: '#059669',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        callback: value => value.toLocaleString('pt-BR') + ' m'
                    }
                }
            }
        }
    });
}

function createChartDetalheDias(dados) {
    const ctx = document.getElementById('chart-detalhe-dias');
    if (!ctx) return;
    
    // Destruir gráfico existente usando Chart.getChart
    const existingChart = Chart.getChart(ctx);
    if (existingChart) {
        existingChart.destroy();
    }
    
    // Também limpar a variável global se existir
    if (chartDetalheDias) {
        try {
            chartDetalheDias.destroy();
        } catch (e) {
            // Ignorar erro se já foi destruído
        }
    }
    
    const labels = dados.map(d => formatarData(d.data));
    const valores = dados.map(d => d.total);
    
    chartDetalheDias = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Produção (metros)',
                data: valores,
                borderColor: '#f59e0b',
                backgroundColor: 'rgba(245, 158, 11, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: value => value.toLocaleString('pt-BR') + ' m'
                    }
                }
            }
        }
    });
}

function createTableMaquinas(dados) {
    const container = document.getElementById('tabela-maquinas');
    if (!dados || dados.length === 0) {
        container.innerHTML = '<p class="text-muted">Nenhum dado disponível</p>';
        return;
    }
    
    let html = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>${dados[0].nome ? 'Máquina' : 'Turno'}</th>
                    <th>Produção (m)</th>
                    <th>Leituras</th>
                    <th>Média/Leitura</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    dados.forEach(item => {
        const media = item.total / item.leituras;
        html += `
            <tr>
                <td><strong>${item.nome || item.turno}</strong></td>
                <td>${item.total.toLocaleString('pt-BR', {maximumFractionDigits: 2})} m</td>
                <td>${item.leituras}</td>
                <td>${media.toLocaleString('pt-BR', {maximumFractionDigits: 2})} m</td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

function createTableOperadores(dados) {
    const container = document.getElementById('tabela-operadores');
    if (!dados || dados.length === 0) {
        container.innerHTML = '<p class="text-muted">Nenhum dado disponível</p>';
        return;
    }
    
    let html = `
        <table class="data-table operadores-detalhado">
            <thead>
                <tr>
                    <th>Operador</th>
                    <th>Produção (m)</th>
                    <th>Meta (m)</th>
                    <th>Eficiência</th>
                    <th>Leituras</th>
                    <th>Média/Leitura</th>
                    <th class="text-center">Ações</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    dados.forEach((item, index) => {
        const media = item.total / item.leituras;
        const meta = item.meta_total || 0;
        const eficiencia = meta > 0 ? (item.total / meta * 100) : 0;
        const efClass = eficiencia >= 100 ? 'success' : eficiencia >= 80 ? 'warning' : 'danger';
        
        html += `
            <tr class="operador-row" data-operador="${item.operador}">
                <td><strong>${item.operador}</strong></td>
                <td>${item.total.toLocaleString('pt-BR', {maximumFractionDigits: 2})} m</td>
                <td>${meta.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</td>
                <td>
                    <span class="badge badge-${efClass}">${eficiencia.toFixed(1)}%</span>
                </td>
                <td>${item.leituras}</td>
                <td>${media.toLocaleString('pt-BR', {maximumFractionDigits: 2})} m</td>
                <td class="text-center">
                    <button class="btn-icon btn-small" onclick="toggleOperadorDetalhes('${item.operador}', ${index})" title="Ver detalhes diários">
                        <i class="fas fa-chevron-down" id="icon-${index}"></i>
                    </button>
                </td>
            </tr>
            <tr class="operador-detalhes-row" id="detalhes-${index}" style="display: none;">
                <td colspan="7">
                    <div class="detalhes-expandidos">
                        <div class="loading-detalhes">
                            <i class="fas fa-spinner fa-spin"></i> Carregando detalhes diários...
                        </div>
                    </div>
                </td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

async function toggleOperadorDetalhes(operador, index) {
    const detalhesRow = document.getElementById(`detalhes-${index}`);
    const icon = document.getElementById(`icon-${index}`);
    
    if (detalhesRow.style.display === 'none') {
        // Expandir e carregar dados
        detalhesRow.style.display = 'table-row';
        icon.classList.remove('fa-chevron-down');
        icon.classList.add('fa-chevron-up');
        
        // Carregar dados detalhados do operador
        await carregarDetalhesOperador(operador, index);
    } else {
        // Recolher
        detalhesRow.style.display = 'none';
        icon.classList.remove('fa-chevron-up');
        icon.classList.add('fa-chevron-down');
    }
}

async function carregarDetalhesOperador(operador, index) {
    const container = document.querySelector(`#detalhes-${index} .detalhes-expandidos`);
    if (!container) return;
    
    try {
        // Buscar dados do operador
        const parametros = obterParametrosPeriodoDashboard();
        if (!parametros?.data_inicio || !parametros?.data_fim) {
            container.innerHTML = '<p class="text-muted">Período inválido</p>';
            return;
        }
        
        const url = `/relatorios/operadores?data_inicio=${parametros.data_inicio}&data_fim=${parametros.data_fim}&operador=${encodeURIComponent(operador)}`;
        const response = await apiRequest(url);
        
        if (!response.success || !response.data || response.data.length === 0) {
            container.innerHTML = '<p class="text-muted">Nenhum dado disponível para este operador</p>';
            return;
        }
        
        const data = response.data[0];
        const diasOrdenados = (data.por_dia || []).sort((a, b) => new Date(a.data) - new Date(b.data));
        
        let html = `
            <div class="operador-detalhes-content">
                <div class="mini-chart-container">
                    <canvas id="mini-chart-${operador.replace(/\s+/g, '-')}" style="height: 200px;"></canvas>
                </div>
                <table class="data-table compact">
                    <thead>
                        <tr>
                            <th>Data</th>
                            <th>Produção</th>
                            <th>Meta</th>
                            <th>Eficiência</th>
                            <th>Leituras</th>
                            <th>Máquinas</th>
                            <th>Turnos</th>
                            <th>Análise</th>
                        </tr>
                    </thead>
                    <tbody>
        `;
        
        diasOrdenados.forEach(dia => {
            const eficiencia = dia.meta > 0 ? (dia.producao / dia.meta * 100) : 0;
            const efClass = eficiencia >= 100 ? 'success' : eficiencia >= 80 ? 'warning' : 'danger';
            
            const analise = [];
            const mediaEsperada = dia.meta / dia.leituras;
            const mediaReal = dia.producao / dia.leituras;
            
            if (eficiencia >= 100) {
                analise.push('✓ Meta atingida');
            } else if (eficiencia >= 80) {
                analise.push('⚠ Próximo da meta');
            } else {
                analise.push('✗ Abaixo da meta');
            }
            
            if (mediaReal > mediaEsperada * 1.1) {
                analise.push('+ Alta performance');
            }
            
            if (dia.maquinas && dia.maquinas.length > 2) {
                analise.push(`Operou ${dia.maquinas.length} máquinas`);
            }
            
            html += `
                <tr>
                    <td><strong>${formatarData(dia.data)}</strong></td>
                    <td>${dia.producao.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</td>
                    <td>${dia.meta.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</td>
                    <td>
                        <span class="badge badge-${efClass}">${eficiencia.toFixed(1)}%</span>
                    </td>
                    <td class="text-center">${dia.leituras}</td>
                    <td class="text-center">${dia.maquinas ? dia.maquinas.join(', ') : '-'}</td>
                    <td class="text-center">${dia.turnos ? dia.turnos.join(', ') : '-'}</td>
                    <td class="analise-cell">
                        ${analise.map(a => `<span class="analise-tag">${a}</span>`).join(' ')}
                    </td>
                </tr>
            `;
        });
        
        html += `
                    </tbody>
                </table>
            </div>
        `;
        
        container.innerHTML = html;
        
        // Criar mini gráfico de evolução
        createMiniChartOperador(data);
        
    } catch (error) {
        console.error('Erro ao carregar detalhes do operador:', error);
        container.innerHTML = '<p class="text-danger">Erro ao carregar detalhes</p>';
    }
}

function createMiniChartOperador(data) {
    const canvasId = `mini-chart-${data.operador.replace(/\s+/g, '-')}`;
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    // Destruir gráfico anterior se existir
    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();
    
    const diasOrdenados = (data.por_dia || []).sort((a, b) => new Date(a.data) - new Date(b.data));
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: diasOrdenados.map(d => formatarData(d.data)),
            datasets: [
                {
                    label: 'Eficiência (%)',
                    data: diasOrdenados.map(d => {
                        const ef = d.meta > 0 ? (d.producao / d.meta * 100) : 0;
                        return ef;
                    }),
                    borderColor: 'rgb(33, 150, 243)',
                    backgroundColor: 'rgba(33, 150, 243, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    yAxisID: 'y'
                },
                {
                    label: 'Produção (m)',
                    data: diasOrdenados.map(d => d.producao),
                    borderColor: 'rgb(76, 175, 80)',
                    backgroundColor: 'rgba(76, 175, 80, 0.1)',
                    borderWidth: 2,
                    fill: false,
                    tension: 0.4,
                    yAxisID: 'y1',
                    hidden: true
                },
                {
                    label: 'Meta (100%)',
                    data: diasOrdenados.map(() => 100),
                    borderColor: 'rgb(255, 193, 7)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    pointRadius: 0,
                    yAxisID: 'y'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            if (context.datasetIndex === 2) {
                                return 'Meta: 100%';
                            }
                            const label = context.dataset.label || '';
                            const value = context.parsed.y;
                            if (label.includes('Eficiência')) {
                                return `${label}: ${value.toFixed(1)}%`;
                            }
                            return `${label}: ${value.toLocaleString('pt-BR')} m`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Eficiência (%)'
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                },
                y1: {
                    type: 'linear',
                    display: false,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Produção (m)'
                    },
                    grid: {
                        drawOnChartArea: false
                    }
                }
            }
        }
    });
}

function createTableDias(dados) {
    const container = document.getElementById('tabela-dias');
    if (!dados || dados.length === 0) {
        container.innerHTML = '<p class="text-muted">Nenhum dado disponível</p>';
        return;
    }
    
    let html = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Data</th>
                    <th>Produção (m)</th>
                    <th>Leituras</th>
                    <th>Média/Leitura</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    dados.forEach(item => {
        const media = item.total / item.leituras;
        html += `
            <tr>
                <td><strong>${formatarData(item.data)}</strong></td>
                <td>${item.total.toLocaleString('pt-BR', {maximumFractionDigits: 2})} m</td>
                <td>${item.leituras}</td>
                <td>${media.toLocaleString('pt-BR', {maximumFractionDigits: 2})} m</td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

function createTableLeituras(dados) {
    const container = document.getElementById('tabela-leituras');
    if (!dados || dados.length === 0) {
        container.innerHTML = '<p class="text-muted">Nenhuma leitura disponível</p>';
        return;
    }
    
    let html = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Data</th>
                    <th>Hora</th>
                    <th>Máquina</th>
                    <th>Operador</th>
                    <th>Leitura Anterior</th>
                    <th>Leitura Atual</th>
                    <th>Produção</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    dados.forEach(item => {
        html += `
            <tr>
                <td>${formatarData(item.data)}</td>
                <td>${item.hora}</td>
                <td>${item.maquina}</td>
                <td>${item.operador || '-'}</td>
                <td>${item.leitura_anterior.toLocaleString('pt-BR')}</td>
                <td>${item.leitura_atual.toLocaleString('pt-BR')}</td>
                <td><strong>${item.producao.toLocaleString('pt-BR')} m</strong></td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

function closeDetalhesModal() {
    const modal = document.getElementById('modal-producao');
    if (modal) {
        modal.style.display = 'none';
    }
    currentDetalhesData = null;
}

function exportDetalhes() {
    console.log('Exportando detalhes...');
    showInfo('Funcionalidade em desenvolvimento');
}

// Event listeners para tabs
document.addEventListener('DOMContentLoaded', function() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const targetTab = this.dataset.tab;
            
            // Remover classe active de todos
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            // Adicionar active ao clicado
            this.classList.add('active');
            document.getElementById(`tab-${targetTab}`).classList.add('active');
        });
    });
    
    // Event listeners globais para modais (criados uma única vez)
    const modalEficienciaMaquina = document.getElementById('modal-eficiencia-maquina');
    if (modalEficienciaMaquina) {
        modalEficienciaMaquina.addEventListener('click', function(e) {
            if (e.target === modalEficienciaMaquina) {
                closeModal('modal-eficiencia-maquina');
            }
        });
    }
    
    // Fechar modal ao clicar fora
    const modalEficiencia = document.getElementById('modal-eficiencia');
    if (modalEficiencia) {
        modalEficiencia.addEventListener('click', function(e) {
            if (e.target === modalEficiencia) {
                closeModal('modal-eficiencia');
            }
        });
    }
    
    const modalProducao = document.getElementById('modal-producao');
    if (modalProducao) {
        modalProducao.addEventListener('click', function(e) {
            if (e.target === modalProducao) {
                closeModal('modal-producao');
            }
        });
    }
    
    // Event listener global para tecla ESC fechar modais
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' || e.key === 'escape') {
            // Fechar qualquer modal que esteja aberto
            const modals = [
                'modal-eficiencia-maquina',
                'modal-eficiencia',
                'modal-producao'
            ];
            
            modals.forEach(modalId => {
                const modal = document.getElementById(modalId);
                if (modal && (modal.style.display === 'flex' || modal.classList.contains('active'))) {
                    closeModal(modalId);
                }
            });
        }
    });
});

// Função para mostrar detalhes da eficiência geral
async function showDetalhesEficiencia() {
    const modal = document.getElementById('modal-eficiencia');
    const detalhesLoading = document.getElementById('eficiencia-loading');
    const detalhesContent = document.getElementById('eficiencia-content');
    
    if (!modal || !detalhesLoading || !detalhesContent) return;
    
    // Configurar event listeners das tabs (só na primeira vez)
    if (!modal.dataset.tabsConfigured) {
        const tabBtns = modal.querySelectorAll('.tab-btn');
        tabBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                const tabId = this.dataset.tab;
                
                // Remover active de todos E limpar estilos inline forçados
                modal.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
                modal.querySelectorAll('.tab-content').forEach(c => {
                    c.classList.remove('active');
                    // Limpar estilos inline que podem ter sido forçados
                    c.style.display = '';
                    c.style.visibility = '';
                    c.style.opacity = '';
                    
                    // Limpar também os containers de gráficos dentro da tab
                    const containers = c.querySelectorAll('.chart-container');
                    containers.forEach(container => {
                        container.style.display = '';
                        container.style.visibility = '';
                    });
                });
                
                // Adicionar active no clicado
                this.classList.add('active');
                const tabContent = document.getElementById('tab-' + tabId);
                if (tabContent) {
                    // Se for por-turno, forçar visibilidade ANTES de adicionar a classe active
                    if (tabId === 'por-turno') {
                        tabContent.style.display = 'block';
                        tabContent.style.visibility = 'visible';
                        tabContent.style.opacity = '1';
                    }
                    
                    tabContent.classList.add('active');
                    
                    // Se for a aba por-turno, sempre recriar os gráficos
                    if (tabId === 'por-turno') {
                        // Forçar reflow do DOM para garantir que a mudança inline seja aplicada
                        tabContent.offsetHeight; // Força reflow
                        // Aguardar a aba ficar completamente visível antes de criar os gráficos
                        setTimeout(() => {
                            // FORÇAR visibilidade NOVAMENTE dentro do setTimeout (pode ter sido resetado)
                            const tabContentAgain = document.getElementById('tab-por-turno');
                            if (tabContentAgain) {
                                tabContentAgain.style.display = 'block';
                                tabContentAgain.style.visibility = 'visible';
                                tabContentAgain.style.opacity = '1';
                                
                                // Forçar também todos os containers filhos
                                const containers = tabContentAgain.querySelectorAll('.chart-container');
                                containers.forEach(c => {
                                    c.style.display = 'flex';
                                    c.style.visibility = 'visible';
                                });
                                
                                // Forçar reflow IMEDIATAMENTE
                                tabContentAgain.offsetHeight;
                            }
                            
                            // AGUARDAR o navegador processar o reflow ANTES de criar os gráficos
                            requestAnimationFrame(() => {
                                setTimeout(() => {
                                    // Obter dados armazenados
                                    const dadosTurnoA = modal.dadosTurnoA || [];
                                    const dadosTurnoB = modal.dadosTurnoB || [];
                                    const dadosTurnoC = modal.dadosTurnoC || [];
                                    
                                    // Configurações dos gráficos
                                    const configsTurnos = [
                                        { canvasId: 'chart-turno-a', dados: dadosTurnoA, titulo: 'Turno A', cor: '#FFA726' },
                                        { canvasId: 'chart-turno-b', dados: dadosTurnoB, titulo: 'Turno B', cor: '#42A5F5' },
                                        { canvasId: 'chart-turno-c', dados: dadosTurnoC, titulo: 'Turno C', cor: '#7E57C2' }
                                    ];
                                    
                                    // Criar gráficos SEQUENCIALMENTE começando com 100ms de delay inicial
                                    let delayAcumulado = 100; // Delay inicial aumentado para 100ms
                                    configsTurnos.forEach((config, index) => {
                                        setTimeout(() => {
                                            renderGraficoTurno(config.canvasId, config.dados, config.titulo, config.cor);
                                        }, delayAcumulado);
                                        delayAcumulado += 30; // 30ms entre cada gráfico
                                    });
                                    
                                    // Aguardar todos os gráficos serem criados antes de forçar redimensionamento
                                    setTimeout(() => {
                                        // Forçar redimensionamento dos gráficos após criação
                                        setTimeout(() => {
                                            configsTurnos.forEach(config => {
                                                const canvas = document.getElementById(config.canvasId);
                                                if (canvas) {
                                                    const chart = Chart.getChart(canvas);
                                                    if (chart) {
                                                        chart.resize();
                                                        chart.update('active');
                                                    }
                                                }
                                            });
                                        }, 50);
                                    }, delayAcumulado + 100);
                                }, 150); // Delay aumentado para garantir reflow completo
                            });
                        }, 200);
                    }
                }
            });
        });
        modal.dataset.tabsConfigured = 'true';
    }
    
    // Limpar qualquer inline style anterior que possa estar bloqueando o CSS
    modal.style.display = '';
    
    // Exibir o modal usando a classe CSS
    modal.classList.add('active');
    detalhesLoading.style.display = 'flex';
    detalhesContent.style.display = 'none';
    
    try {
        // Obter parâmetros do período atual
        const periodoFilter = document.getElementById('periodo-filter');
        const periodo = periodoFilter ? periodoFilter.value : '30';
        
        let parametros;
        if (periodo === 'personalizado') {
            const dataInicio = document.getElementById('data-inicio').value;
            const dataFim = document.getElementById('data-fim').value;
            parametros = { data_inicio: dataInicio, data_fim: dataFim };
        } else {
            parametros = calcularParametrosPeriodo(periodo);
        }
        
        // Buscar dados do dashboard
        let url = '/relatorios/dashboard';
        if (parametros) {
            url += `?data_inicio=${parametros.data_inicio}&data_fim=${parametros.data_fim}`;
        }
        
        // Aplicar filtro de turno se selecionado
        const turnoFilter = document.getElementById('Turno');
        const turnoSelecionado = turnoFilter ? turnoFilter.value : '';
        if (turnoSelecionado) {
            url += `&turno=${encodeURIComponent(turnoSelecionado)}`;
        }
        
        const tipoTecidoSelect = document.getElementById('tipo-tecido-filter');
        const tipoTecido = tipoTecidoSelect ? tipoTecidoSelect.value : '';
        if (tipoTecido) {
            url += url.includes('?') ? '&' : '?';
            url += `tipo_tecido=${tipoTecido}`;
        }
        
        const response = await apiRequest(url);
        
        if (!response.success || !response.data) {
            throw new Error('Não foi possível carregar os dados');
        }
        
        const data = response.data;

        // Processar dados de operadores por turno
        const dadosPorOperadorTurno = (data.por_operador_turno || []).map(opt => ({
            turno: opt.turno,
            operador: opt.operador,
            producao: parseFloat(opt.total) || 0,
            meta: parseFloat(opt.meta_total) || 0,
            eficiencia: opt.meta_total > 0 ? (parseFloat(opt.total) / parseFloat(opt.meta_total) * 100) : 0,
            leituras: opt.leituras || 0
        }));

        // Separar dados por turno
        const turnoA = dadosPorOperadorTurno.filter(d => d.turno && d.turno.toUpperCase().includes('A'))
            .sort((a, b) => b.eficiencia - a.eficiencia).slice(0, 10);
        const turnoB = dadosPorOperadorTurno.filter(d => d.turno && d.turno.toUpperCase().includes('B'))
            .sort((a, b) => b.eficiencia - a.eficiencia).slice(0, 10);
        const turnoC = dadosPorOperadorTurno.filter(d => d.turno && d.turno.toUpperCase().includes('C'))
            .sort((a, b) => b.eficiencia - a.eficiencia).slice(0, 10);

        // Armazenar dados na modal para poder recriar gráficos ao trocar de aba
        modal.dadosTurnoA = turnoA;
        modal.dadosTurnoB = turnoB;
        modal.dadosTurnoC = turnoC;

        const dadosPorOperador = (data.por_operador || []).map(o => ({
            operador: o.operador,
            producao: parseFloat(o.total) || 0,
            meta: parseFloat(o.meta_total) || 0,
            eficiencia: o.meta_total > 0 ? (parseFloat(o.total) / parseFloat(o.meta_total) * 100) : 0,
            leituras: o.leituras || 0
        })).sort((a, b) => b.eficiencia - a.eficiencia);

        const dadosOperadorPorData = (data.por_operador_por_data || []).map(opd => ({
            operador: opd.operador,
            data: opd.data,
            producao: parseFloat(opd.total) || 0,
            meta: parseFloat(opd.meta_total) || 0,
            eficiencia: opd.meta_total > 0 ? (parseFloat(opd.total) / parseFloat(opd.meta_total) * 100) : 0
        }));

        const ctxOperadores = document.getElementById('chart-detalhe-operadores');
        if (ctxOperadores) {
            const existingChart = Chart.getChart(ctxOperadores);
            if (existingChart) existingChart.destroy();

            if (dadosPorOperador.length > 0) {
                const top10Operadores = dadosPorOperador.slice(0, 10);

                new Chart(ctxOperadores, {
                    type: 'bar',
                    data: {
                        labels: top10Operadores.map(o => getNomeOperadorCurto(o.operador)),
                        datasets: [{
                            label: 'Eficiência (%)',
                            data: top10Operadores.map(o => o.eficiencia),
                            backgroundColor: top10Operadores.map(o =>
                                o.eficiencia >= 100 ? 'rgba(76, 175, 80, 0.8)' :
                                o.eficiencia >= 80 ? 'rgba(255, 193, 7, 0.8)' :
                                'rgba(244, 67, 54, 0.8)'
                            ),
                            borderColor: top10Operadores.map(o =>
                                o.eficiencia >= 100 ? 'rgb(76, 175, 80)' :
                                o.eficiencia >= 80 ? 'rgb(255, 193, 7)' :
                                'rgb(244, 67, 54)'
                            ),
                            borderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        indexAxis: 'y',
                        plugins: {
                            legend: { display: false },
                            title: {
                                display: true,
                                text: 'Top 10 Operadores por Eficiência',
                                font: { size: 16, weight: 'bold' }
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        const idx = context.dataIndex;
                                        const item = top10Operadores[idx];
                                        return [
                                            `Eficiência: ${item.eficiencia.toFixed(1)}%`,
                                            `Produção: ${item.producao.toFixed(0)} m`,
                                            `Meta: ${item.meta.toFixed(0)} m`,
                                            `Leituras: ${item.leituras}`
                                        ];
                                    }
                                }
                            }
                        },
                        scales: {
                            x: {
                                beginAtZero: true,
                                title: { display: true, text: 'Eficiência (%)' },
                                ticks: {
                                    callback: function(value) {
                                        return value + '%';
                                    }
                                }
                            }
                        }
                    }
                });
            } else {
                // Criar gráfico vazio ao invés de destruir o canvas
                new Chart(ctxOperadores, {
                    type: 'bar',
                    data: { labels: [], datasets: [{ data: [] }] },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false },
                            title: {
                                display: true,
                                text: 'Nenhum dado de operador disponível para o período',
                                font: { size: 14 },
                                color: '#999'
                            }
                        }
                    }
                });
            }
        }

        const ctxOperadorPorData = document.getElementById('chart-operador-por-data');
        if (ctxOperadorPorData) {
            const existingChartPorData = Chart.getChart(ctxOperadorPorData);
            if (existingChartPorData) existingChartPorData.destroy();

            if (dadosOperadorPorData.length > 0) {
                createOperadorPorDataChart(dadosOperadorPorData);
            } else {
                // Criar gráfico vazio ao invés de destruir o canvas
                new Chart(ctxOperadorPorData, {
                    type: 'bar',
                    data: { labels: [], datasets: [{ data: [] }] },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false },
                            title: {
                                display: true,
                                text: 'Nenhum dado de operador por data disponível',
                                font: { size: 14 },
                                color: '#999'
                            }
                        }
                    }
                });
            }
        }
        
        // Esconder loading e mostrar conteúdo
        detalhesLoading.style.display = 'none';
        detalhesContent.style.display = 'block';
        
        // IMPORTANTE: Renderizar gráficos por turno SOMENTE DEPOIS do conteúdo estar visível
        // O Chart.js não renderiza corretamente em elementos com display: none
        requestAnimationFrame(() => {
            setTimeout(() => {
                renderGraficoTurno('chart-turno-a', modal.dadosTurnoA, 'Turno A', '#FFA726');
                renderGraficoTurno('chart-turno-b', modal.dadosTurnoB, 'Turno B', '#42A5F5');
                renderGraficoTurno('chart-turno-c', modal.dadosTurnoC, 'Turno C', '#7E57C2');
                
                // Forçar redimensionamento após renderização inicial
                setTimeout(() => {
                    ['chart-turno-a', 'chart-turno-b', 'chart-turno-c'].forEach(canvasId => {
                        const canvas = document.getElementById(canvasId);
                        if (canvas) {
                            const chart = Chart.getChart(canvas);
                            if (chart) {
                                chart.resize();
                                chart.update('active');
                            }
                        }
                    });
                }, 100);
            }, 50);
        });
        
    } catch (error) {
        console.error('Erro ao carregar detalhes da eficiência:', error);
        detalhesLoading.innerHTML = `
            <div class="error-state">
                <i class="fas fa-exclamation-triangle"></i>
                <p>Erro ao carregar detalhes</p>
                <small>${error.message}</small>
            </div>
        `;
        detalhesLoading.style.display = 'flex';
        detalhesContent.style.display = 'none';
    }
}

function renderGraficoTurno(canvasId, dados, tituloTurno, corPrincipal) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) {
        console.warn(`Canvas ${canvasId} não encontrado`);
        return;
    }
    
    // Se o canvas tiver dimensão zero, tentar forçar reflow e aguardar
    if (ctx.offsetWidth === 0 || ctx.offsetHeight === 0) {
        
        // Forçar TODOS os elementos pais a serem visíveis
        let parent = ctx.parentElement;
        while (parent) {
            if (parent.classList && (parent.classList.contains('tab-content') || parent.classList.contains('chart-container'))) {
                parent.style.display = 'block';
                parent.style.visibility = 'visible';
                parent.style.opacity = '1';
            }
            parent = parent.parentElement;
            if (parent && parent.tagName === 'BODY') break;
        }
        
        // Forçar o container a ter dimensões
        const container = ctx.closest('.chart-container');
        if (container) {
            container.style.minHeight = '300px';
            container.style.display = 'block';
            container.style.visibility = 'visible';
        }
        
        // Forçar o canvas a ser visível
        ctx.style.display = 'block';
        ctx.style.width = '100%';
        ctx.style.height = '280px';
        ctx.style.visibility = 'visible';
        
        // Forçar reflow
        ctx.offsetHeight;
        
        // Aguardar mais tempo e tentar novamente
        setTimeout(() => {
            if (ctx.offsetWidth === 0 || ctx.offsetHeight === 0) {
                console.error(`Canvas ${canvasId} ainda tem dimensões zero após forçar visibilidade.`);
                return;
            }
            
            // Tentar criar o gráfico novamente
            _criarGraficoTurno(ctx, dados, tituloTurno, corPrincipal, canvasId);
        }, 250);
        
        return;
    }
    
    // Se as dimensões são válidas, criar o gráfico imediatamente
    _criarGraficoTurno(ctx, dados, tituloTurno, corPrincipal, canvasId);
}

function _criarGraficoTurno(ctx, dados, tituloTurno, corPrincipal, canvasId) {
    // Destruir gráfico existente
    const existingChart = Chart.getChart(ctx);
    if (existingChart) {
        existingChart.destroy();
    }
    
    // Verificar se há dados
    if (!dados || dados.length === 0) {
        // Criar gráfico vazio com mensagem ao invés de destruir o canvas
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: [],
                datasets: [{
                    label: 'Eficiência (%)',
                    data: [],
                    backgroundColor: []
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    title: {
                        display: true,
                        text: `${tituloTurno} - Sem dados disponíveis`,
                        font: { size: 14, weight: 'bold' },
                        color: '#999'
                    }
                }
            }
        });
        return;
    }
    
    // Top 10 operadores do turno
    const top10 = dados.slice(0, 10);
    
    const chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: top10.map(d => getNomeOperadorCurto(d.operador)),
            datasets: [{
                label: 'Eficiência (%)',
                data: top10.map(d => d.eficiencia),
                backgroundColor: top10.map(d =>
                    d.eficiencia >= 100 ? 'rgba(76, 175, 80, 0.8)' :
                    d.eficiencia >= 80 ? 'rgba(255, 193, 7, 0.8)' :
                    'rgba(244, 67, 54, 0.8)'
                ),
                borderColor: top10.map(d =>
                    d.eficiencia >= 100 ? 'rgb(76, 175, 80)' :
                    d.eficiencia >= 80 ? 'rgb(255, 193, 7)' :
                    'rgb(244, 67, 54)'
                ),
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: `Top 10 Operadores - ${tituloTurno}`,
                    font: { size: 14, weight: 'bold' },
                    color: corPrincipal
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const idx = context.dataIndex;
                            const item = top10[idx];
                            return [
                                `Eficiência: ${item.eficiencia.toFixed(1)}%`,
                                `Produção: ${item.producao.toFixed(0)} m`,
                                `Meta: ${item.meta.toFixed(0)} m`,
                                `Leituras: ${item.leituras}`
                            ];
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    max: Math.max(120, Math.max(...top10.map(d => d.eficiencia)) * 1.1),
                    title: { display: true, text: 'Eficiência (%)' },
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                },
                y: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
    
    return chart;
}

function renderTabelaEficiencia(containerId, dados, campoNome, labelNome) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    let html = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>${labelNome}</th>
                    <th class="text-right">Produção (m)</th>
                    <th class="text-right">Meta (m)</th>
                    <th class="text-right">Eficiência</th>
                    <th class="text-center">Leituras</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    dados.forEach(item => {
        const eficienciaClass = item.eficiencia >= 100 ? 'success' : 
                                item.eficiencia >= 80 ? 'warning' : 'danger';
        html += `
            <tr>
                <td><strong>${item[campoNome]}</strong></td>
                <td class="text-right">${item.producao.toFixed(0)}</td>
                <td class="text-right">${item.meta.toFixed(0)}</td>
                <td class="text-right">
                    <span class="badge badge-${eficienciaClass}">
                        ${item.eficiencia.toFixed(1)}%
                    </span>
                </td>
                <td class="text-center">${item.leituras}</td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

function renderTabelaEficienciaDia(containerId, dados) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    let html = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Data</th>
                    <th class="text-right">Produção (m)</th>
                    <th class="text-right">Meta (m)</th>
                    <th class="text-right">Eficiência</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    dados.forEach(item => {
        const date = new Date(item.data + 'T00:00:00');
        const eficienciaClass = item.eficiencia >= 90 ? 'success' : 
                                item.eficiencia >= 70 ? 'warning' : 'danger';
        html += `
            <tr>
                <td><strong>${date.toLocaleDateString('pt-BR')}</strong></td>
                <td class="text-right">${item.producao.toFixed(0)}</td>
                <td class="text-right">${item.meta.toFixed(0)}</td>
                <td class="text-right">
                    <span class="badge badge-${eficienciaClass}">
                        ${item.eficiencia.toFixed(2)}%
                    </span>
                </td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

function renderResumoEficienciaGeral(containerId, resumo) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const eficienciaClass = resumo.eficienciaGeral >= 100 ? 'success' : 
                            resumo.eficienciaGeral >= 80 ? 'warning' : 'danger';
    
    let html = `
        <div class="eficiencia-resumo-geral">
            <div class="resumo-header">
                <h2>Análise da Eficiência Geral</h2>
                <div class="eficiencia-badge badge-${eficienciaClass}">
                    ${resumo.eficienciaGeral.toFixed(2)}%
                </div>
            </div>
            
            <div class="resumo-cards">
                <div class="resumo-card">
                    <div class="resumo-icon primary">
                        <i class="fas fa-industry"></i>
                    </div>
                    <div class="resumo-info">
                        <h4>${resumo.producaoTotal.toFixed(0)} metros</h4>
                        <p>Produção Total Realizada</p>
                    </div>
                </div>
                
                <div class="resumo-card">
                    <div class="resumo-icon success">
                        <i class="fas fa-bullseye"></i>
                    </div>
                    <div class="resumo-info">
                        <h4>${resumo.metaTotal.toFixed(0)} metros</h4>
                        <p>Meta Total Esperada</p>
                    </div>
                </div>
                
                <div class="resumo-card">
                    <div class="resumo-icon ${eficienciaClass}">
                        <i class="fas fa-chart-line"></i>
                    </div>
                    <div class="resumo-info">
                        <h4>${(resumo.producaoTotal - resumo.metaTotal).toFixed(0)} metros</h4>
                        <p>${resumo.producaoTotal >= resumo.metaTotal ? 'Acima' : 'Abaixo'} da Meta</p>
                    </div>
                </div>
            </div>
            
            <div class="analise-section">
                <h3><i class="fas fa-chart-pie"></i> Contribuição por Turno</h3>
                <table class="data-table compact">
                    <thead>
                        <tr>
                            <th>Turno</th>
                            <th class="text-right">Produção</th>
                            <th class="text-right">Meta</th>
                            <th class="text-right">Eficiência</th>
                            <th class="text-right">% do Total</th>
                        </tr>
                    </thead>
                    <tbody>
    `;
    
    resumo.dadosPorTurno.forEach(turno => {
        const percentualTotal = resumo.producaoTotal > 0 ? (turno.producao / resumo.producaoTotal * 100) : 0;
        const efClass = turno.eficiencia >= 100 ? 'success' : turno.eficiencia >= 80 ? 'warning' : 'danger';
        html += `
            <tr>
                <td><strong>${turno.turno}</strong></td>
                <td class="text-right">${turno.producao.toFixed(0)} m</td>
                <td class="text-right">${turno.meta.toFixed(0)} m</td>
                <td class="text-right">
                    <span class="badge badge-${efClass}">${turno.eficiencia.toFixed(1)}%</span>
                </td>
                <td class="text-right">${percentualTotal.toFixed(1)}%</td>
            </tr>
        `;
    });
    
    html += `
                    </tbody>
                </table>
            </div>
            
            <div class="analise-section">
                <h3><i class="fas fa-trophy"></i> Melhores Performances</h3>
                <div class="performance-grid">
                    <div class="performance-item">
                        <h4>Melhor Máquina</h4>
                        <p class="performance-name">${resumo.dadosPorMaquina[0]?.nome || 'N/A'}</p>
                        <p class="performance-value">${resumo.dadosPorMaquina[0]?.eficiencia.toFixed(1) || '0'}%</p>
                    </div>
                    <div class="performance-item">
                        <h4>Melhor Operador</h4>
                        <p class="performance-name">${resumo.dadosPorOperador[0]?.operador || 'N/A'}</p>
                        <p class="performance-value">${resumo.dadosPorOperador[0]?.eficiencia.toFixed(1) || '0'}%</p>
                    </div>
                    <div class="performance-item">
                        <h4>Pior Máquina</h4>
                        <p class="performance-name">${resumo.dadosPorMaquina[resumo.dadosPorMaquina.length - 1]?.nome || 'N/A'}</p>
                        <p class="performance-value">${resumo.dadosPorMaquina[resumo.dadosPorMaquina.length - 1]?.eficiencia.toFixed(1) || '0'}%</p>
                    </div>
                    <div class="performance-item">
                        <h4>Pior Operador</h4>
                        <p class="performance-name">${resumo.dadosPorOperador[resumo.dadosPorOperador.length - 1]?.operador || 'N/A'}</p>
                        <p class="performance-value">${resumo.dadosPorOperador[resumo.dadosPorOperador.length - 1]?.eficiencia.toFixed(1) || '0'}%</p>
                    </div>
                </div>
            </div>
            
            <div class="analise-section">
                <h3><i class="fas fa-lightbulb"></i> Análise e Recomendações</h3>
                <div class="recomendacoes">
    `;
    
    // Adicionar recomendações baseadas nos dados
    if (resumo.eficienciaGeral < 70) {
        html += `
            <div class="recomendacao warning">
                <i class="fas fa-exclamation-triangle"></i>
                <p><strong>Atenção:</strong> A eficiência geral está abaixo de 70%. Revisar processos e identificar gargalos.</p>
            </div>
        `;
    } else if (resumo.eficienciaGeral >= 90) {
        html += `
            <div class="recomendacao success">
                <i class="fas fa-check-circle"></i>
                <p><strong>Excelente:</strong> Meta superada! Manter o ritmo e identificar boas práticas para replicar.</p>
            </div>
        `;
    } else {
        html += `
            <div class="recomendacao info">
                <i class="fas fa-info-circle"></i>
                <p><strong>Bom desempenho:</strong> Eficiência dentro do esperado. Buscar oportunidades de otimização.</p>
            </div>
        `;
    }
    
    // Verificar disparidade entre máquinas
    const melhorMaquina = resumo.dadosPorMaquina[0];
    const piorMaquina = resumo.dadosPorMaquina[resumo.dadosPorMaquina.length - 1];
    if (melhorMaquina && piorMaquina && (melhorMaquina.eficiencia - piorMaquina.eficiencia) > 20) {
        html += `
            <div class="recomendacao warning">
                <i class="fas fa-balance-scale"></i>
                <p><strong>Grande variação entre máquinas:</strong> ${melhorMaquina.nome} (${melhorMaquina.eficiencia.toFixed(1)}%) vs ${piorMaquina.nome} (${piorMaquina.eficiencia.toFixed(1)}%). Investigar causas da diferença.</p>
            </div>
        `;
    }
    
    html += `
                </div>
            </div>
        </div>
    `;
    
    container.innerHTML = html;
}

// Função para criar gráfico de operador por data
function createOperadorPorDataChart(dados) {
    const ctx = document.getElementById('chart-operador-por-data');
    if (!ctx) return;
    
    // Destruir gráfico anterior se existir
    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();
    
    // Agrupar dados por operador para criar datasets
    const operadores = [...new Set(dados.map(d => d.operador))];
    const datas = [...new Set(dados.map(d => d.data))].sort();
    
    // Pegar top 5 operadores por produção total
    const producaoPorOperador = operadores.map(op => {
        const totalOp = dados.filter(d => d.operador === op).reduce((sum, d) => sum + d.producao, 0);
        return { operador: op, total: totalOp };
    }).sort((a, b) => b.total - a.total).slice(0, 5);
    
    const topOperadores = producaoPorOperador.map(p => p.operador);
    
    // Cores para cada operador
    const cores = [
        'rgb(33, 150, 243)',
        'rgb(76, 175, 80)',
        'rgb(255, 193, 7)',
        'rgb(156, 39, 176)',
        'rgb(255, 87, 34)'
    ];
    
    // Criar datasets para cada operador
    const datasets = topOperadores.map((operador, idx) => {
        const labelOperador = getNomeOperadorCurto(operador);
        return {
            label: labelOperador,
            data: datas.map(data => {
                const item = dados.find(d => d.operador === operador && d.data === data);
                return item ? item.producao : 0;
            }),
            borderColor: cores[idx],
            backgroundColor: cores[idx].replace('rgb', 'rgba').replace(')', ', 0.1)'),
            borderWidth: 2,
            fill: true,
            tension: 0.4
        };
    });
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: datas.map(d => {
                const date = new Date(d + 'T00:00:00');
                return date.toLocaleDateString('pt-BR');
            }),
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Produção dos Top 5 Operadores por Data',
                    font: { size: 16, weight: 'bold' }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Produção (m)' }
                }
            }
        }
    });
}

// Função para renderizar tabela de operador por data
function renderTabelaOperadorPorData(containerId, dados) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    // Agrupar dados por operador
    const operadores = [...new Set(dados.map(d => d.operador))];
    
    let html = `
        <div class="table-responsive">
            <table class="efficiency-table">
                <thead>
                    <tr>
                        <th>Operador</th>
                        <th>Data</th>
                        <th class="text-right">Produção</th>
                        <th class="text-right">Meta</th>
                        <th class="text-right">Eficiência</th>
                    </tr>
                </thead>
                <tbody>
    `;
    
    // Ordenar por operador e data
    const dadosOrdenados = [...dados].sort((a, b) => {
        if (a.operador !== b.operador) {
            return a.operador.localeCompare(b.operador);
        }
        return a.data.localeCompare(b.data);
    });
    
    let operadorAtual = '';
    dadosOrdenados.forEach((item, idx) => {
        const efClass = item.eficiencia >= 100 ? 'success' : item.eficiencia >= 80 ? 'warning' : 'danger';
        const isNewOperador = item.operador !== operadorAtual;
        operadorAtual = item.operador;
        
        const dataFormatada = new Date(item.data + 'T00:00:00').toLocaleDateString('pt-BR');
        
        html += `
            <tr ${isNewOperador ? 'class="new-group"' : ''}>
                <td><strong>${isNewOperador ? item.operador : ''}</strong></td>
                <td>${dataFormatada}</td>
                <td class="text-right">${item.producao.toFixed(0)} m</td>
                <td class="text-right">${item.meta.toFixed(0)} m</td>
                <td class="text-right">
                    <span class="badge badge-${efClass}">${item.eficiencia.toFixed(1)}%</span>
                </td>
            </tr>
        `;
    });
    
    html += `
                </tbody>
            </table>
        </div>
    `;
    
    container.innerHTML = html;
}

// OPERADORES EM TREINAMENTO

async function loadOperadoresTreinamento() {
    try {
        console.log('Carregando operadores em treinamento...');
        
        const response = await fetch('/api/relatorios/operadores-treinamento');
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Erro ao carregar operadores em treinamento');
        }
        
        if (data.success && data.data) {
            displayOperadoresTreinamento(data.data);
        } else {
            showEmptyStateTreinamento();
        }
    } catch (error) {
        console.error('Erro ao carregar operadores em treinamento:', error);
        showErrorTreinamento(error.message);
    }
}

function displayOperadoresTreinamento(operadores) {
    const container = document.getElementById('operadores-treinamento-container');
    const emptyState = document.getElementById('operadores-treinamento-empty');
    
    // Filtrar apenas operadores com ID cadastrado
    const operadoresComId = operadores ? operadores.filter(op => op.id !== null && op.id !== undefined) : [];
    
    if (!operadoresComId || operadoresComId.length === 0) {
        showEmptyStateTreinamento();
        return;
    }
    
    // Ocultar estado vazio e mostrar container
    if (emptyState) emptyState.style.display = 'none';
    if (container) {
        container.style.display = 'grid';
        container.innerHTML = '';
        
        operadoresComId.forEach(operador => {
            const card = createOperadorCard(operador);
            container.appendChild(card);
        });
    }
}

function createOperadorCard(operador) {
    const card = document.createElement('div');
    card.className = 'dashboard-card operadores-treinamento-card';
    card.style.cursor = 'pointer';

    const diasTreinamento = Number(operador.dias_treinamento);
    const diasTreinamentoValor = Number.isFinite(diasTreinamento) ? diasTreinamento : 0;
    const producaoTotal = Number(operador.producao_total);
    const producaoTotalValor = Number.isFinite(producaoTotal) ? producaoTotal : 0;
    const producaoKg = Number(operador.producao_kg);
    const producaoKgValor = Number.isFinite(producaoKg) ? producaoKg : 0;
    const totalLeituras = Number(operador.total_leituras);
    const totalLeiturasValor = Number.isFinite(totalLeituras) ? totalLeituras : 0;
    const eficienciaMedia = Number(operador.eficiencia_media);
    const eficienciaMediaValor = Number.isFinite(eficienciaMedia) ? eficienciaMedia : 0;

    // Calcular iniciais do nome
    const iniciais = operador.nome
        .split(' ')
        .map(n => n[0])
        .join('')
        .substring(0, 2)
        .toUpperCase();

    // Determinar badge e classe de progresso baseado na eficiência
    let badgeDestaque = '';
    let classeProgresso = 'regular';
    let corEficiencia = '#ffc107';
    
    if (eficienciaMediaValor >= 80) {
        badgeDestaque = '<span class="badge-treinamento avancado"><i class="fas fa-star"></i> Destaque</span>';
        classeProgresso = 'excelente';
        corEficiencia = '#28a745';
    } else if (eficienciaMediaValor >= 70) {
        badgeDestaque = '<span class="badge-treinamento avancado"><i class="fas fa-trophy"></i> Avançado</span>';
        classeProgresso = 'bom';
        corEficiencia = '#17a2b8';
    } else if (eficienciaMediaValor >= 60) {
        badgeDestaque = '<span class="badge-treinamento iniciante"><i class="fas fa-seedling"></i> Progredindo</span>';
        classeProgresso = 'regular';
        corEficiencia = '#ffc107';
    } else {
        badgeDestaque = '<span class="badge-treinamento iniciante"><i class="fas fa-rocket"></i> Iniciante</span>';
        classeProgresso = 'baixo';
        corEficiencia = '#dc3545';
    }

    // Calcular largura do progresso (limitado a 100%)
    const progressoWidth = Math.min(eficienciaMediaValor, 100);

    card.innerHTML = `
        <div class="card-header-treinamento">
            <div class="avatar-treinamento">
                ${iniciais}
            </div>
            <div style="flex: 1;">
                <div class="card-title">${operador.nome}</div>
                ${badgeDestaque}
                <div class="tempo-treinamento">
                    <i class="fas fa-calendar-day"></i>
                    <span>${diasTreinamentoValor} dia${diasTreinamentoValor !== 1 ? 's' : ''} de treinamento</span>
                </div>
            </div>
        </div>
        
        <div class="metricas-grid">
            <div class="metrica-item">
                <div class="metrica-label">
                    <i class="fas fa-ruler-combined" style="color: #667eea;"></i>
                    Produção
                </div>
                <div class="metrica-valor">
                    ${producaoTotalValor.toLocaleString('pt-BR', {maximumFractionDigits: 0})}
                    <span class="metrica-unidade">m</span>
                </div>
            </div>
            
            <div class="metrica-item">
                <div class="metrica-label">
                    <i class="fas fa-chart-line" style="color: ${corEficiencia};"></i>
                    Eficiência
                </div>
                <div class="metrica-valor" style="color: ${corEficiencia};">
                    ${eficienciaMediaValor.toFixed(1)}
                    <span class="metrica-unidade">%</span>
                </div>
            </div>
            
            <div class="metrica-item">
                <div class="metrica-label">
                    <i class="fas fa-list-ol" style="color: #f093fb;"></i>
                    Leituras
                </div>
                <div class="metrica-valor">
                    ${totalLeiturasValor}
                    <span class="metrica-unidade">un</span>
                </div>
            </div>
            
            <div class="metrica-item">
                <div class="metrica-label">
                    <i class="fas fa-weight-hanging" style="color: #43e97b;"></i>
                    Peso
                </div>
                <div class="metrica-valor">
                    ${producaoKgValor.toLocaleString('pt-BR', {maximumFractionDigits: 0})}
                    <span class="metrica-unidade">kg</span>
                </div>
            </div>
        </div>
        
        <div class="progress-bar-container">
            <div class="progress-label">
                <span style="color: #6c757d;"><i class="fas fa-tachometer-alt"></i> Performance Geral</span>
                <span style="color: ${corEficiencia}; font-weight: 700;">${eficienciaMediaValor.toFixed(1)}%</span>
            </div>
            <div class="progress-bar-bg">
                <div class="progress-bar-fill ${classeProgresso}" style="width: ${progressoWidth}%;"></div>
            </div>
        </div>
    `;

    // Ao clicar, abrir modal premium com gráfico de evolução do operador
    card.addEventListener('click', function() {
        showEvolucaoOperadorModal(operador);
    });

    return card;
}

// Modal premium de evolução do operador
async function showEvolucaoOperadorModal(operador) {
    // Verificar se o operador tem ID válido
    if (!operador.id) {
        alert('Este operador não possui ID cadastrado. Não é possível visualizar a evolução detalhada.');
        return;
    }

    // Abrir modal de produção já existente, mas customizar para o operador
    const modal = document.getElementById('modal-producao');
    const modalTitle = document.getElementById('modal-producao-title');
    const loadingState = document.getElementById('producao-loading');
    const contentState = document.getElementById('producao-content');
    if (!modal || !modalTitle || !loadingState || !contentState) return;
    modal.style.display = 'flex';
    modalTitle.textContent = `Evolução de ${operador.nome} - Produção em Metros`;
    loadingState.style.display = 'flex';
    contentState.style.display = 'none';

    // Buscar dados de evolução do operador
    try {
        const periodo = document.getElementById('periodo-filter')?.value || '30';
        let url = `/api/relatorios/evolucao-operador?operador_id=${operador.id}`;
        if (periodo === 'personalizado') {
            const dataInicio = document.getElementById('data-inicio').value;
            const dataFim = document.getElementById('data-fim').value;
            url += `&data_inicio=${dataInicio}&data_fim=${dataFim}`;
        } else if (!isNaN(periodo)) {
            url += `&dias=${periodo}`;
        }
        const response = await fetch(url);
        const data = await response.json();
        if (response.ok && data.success && data.data && data.data.por_dia) {
            // Transformar dados para formato esperado pelo gráfico (metros como total)
            const dadosFormatados = data.data.por_dia.map(item => ({
                data: item.data,
                total: item.metros || 0
            }));
            
            // Renderizar apenas o gráfico de evolução diária em metros
            loadingState.style.display = 'none';
            contentState.style.display = 'block';
            contentState.innerHTML = `
                <div style="background: white; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                    <h4 style="margin: 0 0 20px 0; color: var(--text-primary);">
                        <i class="fas fa-chart-line"></i> Evolução Diária - Produção em Metros
                    </h4>
                    <div style="height: 400px;">
                        <canvas id="chart-prod-diaria"></canvas>
                    </div>
                </div>
            `;
            
            // Aguardar o DOM atualizar e criar o gráfico
            setTimeout(() => {
                createProdDiariaChart(dadosFormatados, { unidade: 'm' });
            }, 100);
        } else {
            loadingState.style.display = 'none';
            contentState.style.display = 'block';
            contentState.innerHTML = '<div class="alert alert-warning">Sem dados de evolução para este operador.</div>';
        }
    } catch (e) {
        loadingState.style.display = 'none';
        contentState.style.display = 'block';
        contentState.innerHTML = '<div class="alert alert-danger">Erro ao carregar evolução do operador.</div>';
    }
}

function showEmptyStateTreinamento() {
    const container = document.getElementById('operadores-treinamento-container');
    const emptyState = document.getElementById('operadores-treinamento-empty');
    
    if (container) container.style.display = 'none';
    if (emptyState) {
        emptyState.style.display = 'flex';
        emptyState.innerHTML = `
            <i class="fas fa-graduation-cap" style="font-size: 48px; color: var(--text-secondary); margin-bottom: 16px;"></i>
            <h4 style="color: var(--text-primary); margin: 0 0 8px 0;">Nenhum operador em treinamento</h4>
            <p style="color: var(--text-secondary); margin: 0;">No momento não há operadores registrados em fase de treinamento.</p>
        `;
    }
}

function showErrorTreinamento(message) {
    const container = document.getElementById('operadores-treinamento-container');
    
    if (container) {
        container.style.display = 'block';
        container.innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle"></i>
                <div>
                    <strong>Erro ao carregar operadores</strong>
                    <p>${message}</p>
                </div>
            </div>
        `;
    }
}

function refreshOperadoresTreinamento() {
    loadOperadoresTreinamento();
}

// Helper para formatar números
function formatNumber(value) {
    return new Intl.NumberFormat('pt-BR').format(Math.round(value));
}

function getNomeOperadorCurto(operador) {
    if (!operador) return '';
    return operador.toString().trim().split(/\s+/)[0];
}

// FUNÇÕES DOS MODAIS DE DETALHES

function createProdDiariaChart(dados, options = {}) {
    const ctx = document.getElementById('chart-prod-diaria');
    if (!ctx) return;
    const unidade = options.unidade || 'm';
    
    // Destruir gráfico existente se houver
    const existingChart = Chart.getChart(ctx);
    if (existingChart) {
        existingChart.destroy();
    }
    
    const labels = dados.map(d => formatarData(d.data));
    const valores = dados.map(d => d.total || 0);
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: `Produção (${unidade})`,
                data: valores,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: value => value.toLocaleString('pt-BR') + ` ${unidade}`
                    }
                }
            }
        }
    });
}

function createProdMaquinasChart(dados, options = {}) {
    const ctx = document.getElementById('chart-prod-maquinas');
    if (!ctx) return;
    const unidade = options.unidade || 'm';

    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    const labels = (dados || []).map(d => d.maquina || d.nome || 'Máquina');
    const valores = (dados || []).map(d => Number(d.total || 0));

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: `Produção (${unidade})`,
                data: valores,
                backgroundColor: 'rgba(16, 185, 129, 0.75)',
                borderColor: 'rgba(16, 185, 129, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: value => value.toLocaleString('pt-BR') + ` ${unidade}`
                    }
                }
            }
        }
    });
}

function createProdTurnosChart(dados, options = {}) {
    const ctx = document.getElementById('chart-prod-turnos');
    if (!ctx) return;
    const unidade = options.unidade || 'm';

    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();

    const dadosOrdenados = ordenarDadosPorTurno(dados || []);
    const labels = dadosOrdenados.map(d => d.turno || 'Turno');
    const valores = dadosOrdenados.map(d => Number(d.total || 0));

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: valores,
                backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.label}: ${Number(context.parsed || 0).toLocaleString('pt-BR')} ${unidade}`;
                        }
                    }
                }
            }
        }
    });
}

function renderTabelaProducao(data, options = {}) {
    const container = document.getElementById('producao-tabela');
    if (!container) return;

    const unidade = options.unidade || 'm';
    const linhas = (data?.por_dia || []);

    if (!linhas.length) {
        container.innerHTML = '<p style="text-align:center; padding: 20px; color: #6b7280;">Sem dados para o período selecionado.</p>';
        return;
    }

    container.innerHTML = `
        <table class="table table-striped">
            <thead>
                <tr>
                    <th>Data</th>
                    <th class="text-right">Produção (${unidade})</th>
                </tr>
            </thead>
            <tbody>
                ${linhas.map(l => `
                    <tr>
                        <td>${formatarData(l.data)}</td>
                        <td class="text-right">${Number(l.total || 0).toLocaleString('pt-BR', {minimumFractionDigits: 0, maximumFractionDigits: unidade === 'kg' ? 2 : 0})} ${unidade}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

function exportarProducao() {
    showInfo('Funcionalidade de exportação em desenvolvimento');
}

// Setup dos event listeners das tabs
document.addEventListener('DOMContentLoaded', function() {
    // Event listeners para tabs
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const tabId = this.dataset.tab;

            // Remover active de todos
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

            // Adicionar active no clicado
            this.classList.add('active');
            const tabContent = document.getElementById('tab-' + tabId);
            if (tabContent) {
                tabContent.classList.add('active');
                
                // Se for a aba por-turno, redimensionar os gráficos
                if (tabId === 'por-turno') {
                    setTimeout(() => {
                        ['chart-turno-a', 'chart-turno-b', 'chart-turno-c'].forEach(canvasId => {
                            const canvas = document.getElementById(canvasId);
                            if (canvas) {
                                const chart = Chart.getChart(canvas);
                                if (chart) {
                                    chart.resize();
                                }
                            }
                        });
                    }, 50);
                }
            }
        });
    });
});

// ================================
// GRÁFICO DE MÉDIAS DE PRODUÇÃO
// ================================

let chartMediasProducao = null;

async function loadMediasProducaoChart() {
    try {
        // Obter apenas o filtro de turno (não usar filtros de data do header)
        const turnoFilter = document.getElementById('turno-filter-medias')?.value || '';
        
        // Construir URL do endpoint
        let url = '/api/relatorios/medias-producao';
        const params = new URLSearchParams();
        
        // Adicionar apenas o filtro de turno se selecionado
        if (turnoFilter) {
            params.append('turno', turnoFilter);
        }
        
        if (params.toString()) {
            url += `?${params.toString()}`;
        }
        
        const response = await fetch(url);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Erro ao carregar médias de produção');
        }
        
        if (data.success && data.data) {
            createMediasProducaoChart(data.data);
        } else {
            console.warn('Nenhum dado de médias retornado');
        }
    } catch (error) {
        console.error('Erro ao carregar médias de produção:', error);
    }
}

function createMediasProducaoChart(data) {
    const ctx = document.getElementById('chart-medias-producao');
    if (!ctx) {
        console.error('Canvas chart-medias-producao não encontrado');
        return;
    }
    
    // Destruir gráfico anterior se existir
    if (chartMediasProducao) {
        chartMediasProducao.destroy();
    }
    
    // Preparar dados do gráfico
    const medias_tear = data.medias_tear || [];
    const medias_grupo = data.medias_grupo || [];
    const media_mensal = Array.isArray(data.media_mensal) ? data.media_mensal : [];
    const periodo = data.periodo || {};
    
    // Obter turno selecionado para exibição
    const turnoSelecionado = document.getElementById('turno-filter-medias')?.value || '';
    const turnoTexto = turnoSelecionado ? ` - ${turnoSelecionado}` : ' Todos os Turnos';
    
    // Criar labels (nomes dos teares com grupo)
    const labels = medias_tear.map(mt => {
        if (mt.grupo !== 'Tear 147') {
            return `${mt.tear}`;
        }
        return mt.tear;
    });
    
    // Criar dataset para média diária de cada tear
    const mediasDiariasTear = medias_tear.map(mt => mt.media_diaria);
    
    // Criar dataset para média do grupo
    // Mapear cada tear para a média do seu grupo
    const mediasGrupo = medias_tear.map(mt => {
        const grupo = medias_grupo.find(mg => mg.grupo === mt.grupo);
        return grupo ? grupo.media_grupo : 0;
    });
    
    // Média mensal puxar a média mensal de cada tear
    const mediasMensal = medias_tear.map(mt => {
        const tear = media_mensal.find(mg => mg.tear === mt.tear);
        return tear ? tear.media_mensal : 0;
    });

    chartMediasProducao = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Média Diária Tear (%)',
                    data: mediasDiariasTear,
                    backgroundColor: 'rgba(74, 144, 226, 0.8)',
                    borderColor: '#4A90E2',
                    borderWidth: 1
                },
                {
                    label: 'Média Grupo (%)',
                    data: mediasGrupo,
                    backgroundColor: 'rgba(255, 159, 64, 0.8)',
                    borderColor: '#FF9F40',
                    borderWidth: 1
                },
                {
                    label: 'Média Mensal (%)',
                    data: mediasMensal,
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.8)',
                    borderWidth: 1,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: turnoTexto,
                    font: {
                        size: 14,
                        weight: 'bold'
                    },
                    color: '#666'
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            label += context.parsed.y.toLocaleString('pt-BR', {
                                minimumFractionDigits: 2,
                                maximumFractionDigits: 2
                            }) + '%';
                            return label;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return value.toLocaleString('pt-BR') + '%';
                        }
                    },
                    title: {
                        display: true,
                        text: 'Eficiência (%)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Teares'
                    }
                }
            }
        }
    });
}