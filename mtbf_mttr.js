// VARIÁVEIS GLOBAIS
let dadosMTBF = [];
let graficoMTBF = null;
let graficoMTTR = null;
let graficoDispersao = null;
let graficoEvolucao = null;
const MACHINE_SETOR = (window.APP_MACHINE_SETOR || '').trim().toUpperCase();

// Detectar se é página POLIJUTA pela URL
const isPolijuta = window.location.pathname.includes('polijuta');
const API_PREFIX = isPolijuta ? '/paradas-polijuta' : '/paradas';

function appendSetor(url) {
    // Após migração:
    // - RAFIBAG: filtrar por setor "Célula de Corte" (8 máquinas)
    // - POLIJUTA: buscar TODAS as máquinas (SEM filtro de setor) - 37 máquinas
    if (!MACHINE_SETOR) {
        return url;
    }
    if (MACHINE_SETOR === 'RAFIBAG') {
        // RAFIBAG usa apenas máquinas da Célula de Corte
        return `${url}${url.includes('?') ? '&' : '?'}setor=${encodeURIComponent('Célula de Corte')}`;
    }
    // POLIJUTA não filtra por setor (usa todas as máquinas)
    return url;
}

// INICIALIZAÇÃO 
document.addEventListener('DOMContentLoaded', function() {
    inicializarPagina();
});

async function inicializarPagina() {
    await carregarMaquinas();
    definirDatasDefault();
    await carregarDados();
}

function definirDatasDefault() {
    const hoje = new Date();
    const trintaDiasAtras = new Date(hoje);
    trintaDiasAtras.setDate(hoje.getDate() - 30);
    
    document.getElementById('filtro-data-inicio').value = formatarDataInput(trintaDiasAtras);
    document.getElementById('filtro-data-fim').value = formatarDataInput(hoje);
}

function filtrarTurnos() {
    const selectTurno = document.getElementById('filtro-turno');
    const turnoSelecionado = selectTurno.value;
    const tabela = document.getElementById('tabela-mtbf-mttr');
    const linhas = tabela.getElementsByTagName('tbody')[0].getElementsByTagName('tr');
    for (let linha of linhas) {
        const turno = linha.getAttribute('data-turno');
        if (turnoSelecionado === '' || turno === turnoSelecionado) {
            linha.style.display = '';
        } else {
            linha.style.display = 'none';
        }
    }
}

// CARREGAMENTO DE DADOS 
async function carregarMaquinas() {
    try {
        const response = await fetch(appendSetor('/api/maquinas'));
        const result = await response.json();
        
        if (result.success) {
            // Ordenar máquinas por número/código
            const maquinasOrdenadas = [...result.data].sort((a, b) => {
                const numA = parseInt(a.numero_tear || a.codigo || 0);
                const numB = parseInt(b.numero_tear || b.codigo || 0);
                return numA - numB;
            });
            
            const select = document.getElementById('filtro-maquina');
            select.innerHTML = '<option value="">Todas as Máquinas</option>';
            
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

async function carregarDados() {
    try {
        const dataInicio = document.getElementById('filtro-data-inicio').value;
        const dataFim = document.getElementById('filtro-data-fim').value;
        const maquinaId = document.getElementById('filtro-maquina').value;
        
        let url = '/api/relatorios/mtbf-mttr?';
        if (dataInicio) url += `data_inicio=${dataInicio}&`;
        if (dataFim) url += `data_fim=${dataFim}&`;
        if (maquinaId) url += `maquina_id=${maquinaId}`;
        
        console.log('Carregando dados MTBF/MTTR de:', url);
        
        const response = await fetch(appendSetor(url));
        const result = await response.json();
        
        console.log('Resposta da API:', result);
        
        if (result.success) {
            dadosMTBF = result.data;
            console.log('Resumo recebido:', result.resumo);
            
            atualizarCards(result.resumo);
            renderizarTabela(result.data);
            renderizarGraficoMTBF(result.data);
            renderizarGraficoMTTR(result.data);
            renderizarGraficoDispersao(result.data);
            await carregarEvolucao(maquinaId);
        } else {
            showNotification('Erro ao carregar dados: ' + result.error, 'error');
        }
    } catch (error) {
        console.error('Erro ao carregar dados MTBF/MTTR:', error);
        showNotification('Erro ao carregar dados MTBF/MTTR', 'error');
    }
}

async function carregarEvolucao(maquinaId) {
    try {
        let url = '/api/relatorios/mtbf-mttr/evolucao?meses=6';
        if (maquinaId) url += `&maquina_id=${maquinaId}`;
        
        const response = await fetch(appendSetor(url));
        const result = await response.json();
        
        if (result.success) {
            renderizarGraficoEvolucao(result.data);
        }
    } catch (error) {
        console.error('Erro ao carregar evolução:', error);
    }
}

//  ATUALIZAÇÃO DE CARDS 
function atualizarCards(resumo) {
    try {
        if (!resumo) {
            console.warn('Resumo não fornecido');
            return;
        }
        
        // Atualiza valores principais
        document.getElementById('card-mtbf-medio').textContent = 
            (resumo.mtbf_medio && resumo.mtbf_medio > 0) ? `${resumo.mtbf_medio.toFixed(1)}h` : '--';
        
        document.getElementById('card-mttr-medio').textContent = 
            (resumo.mttr_medio && resumo.mttr_medio > 0) ? `${resumo.mttr_medio.toFixed(1)}h` : '--';
        
        document.getElementById('card-disponibilidade').textContent = 
            (resumo.disponibilidade_media && resumo.disponibilidade_media > 0) ? `${resumo.disponibilidade_media.toFixed(1)}%` : '--';
        
        document.getElementById('card-total-falhas').textContent = resumo.total_falhas || 0;
        
        document.getElementById('card-periodo-dias').textContent = `${resumo.periodo_dias || 0} dias`;
        
        // Atualiza tendências se disponível
        if (resumo.variacoes) {
            atualizarTendencias(resumo.variacoes);
        }
        
        // Atualiza detalhes nos cards
        atualizarDetalhesCards(resumo);
        
        // Atualiza insights
        if (resumo.insights) {
            renderizarInsights(resumo.insights);
        } else {
            // Se não houver insights, mostra mensagem padrão
            const container = document.getElementById('insights-grid');
            if (container) {
                container.innerHTML = '<div class="insight-placeholder">✓ Nenhum insight ou alerta no momento. Sistema operando normalmente.</div>';
            }
        }
        
        // Atualiza cards secundários
        atualizarCardsSecundarios(resumo);
        
    } catch (error) {
        console.error('Erro ao atualizar cards:', error);
        showNotification('Erro ao atualizar visualização dos cards', 'error');
    }
}

function atualizarTendencias(variacoes) {
    // Tendência MTBF
    const trendMTBF = document.getElementById('trend-mtbf');
    if (trendMTBF && variacoes.mtbf !== undefined) {
        const valor = variacoes.mtbf;
        const icone = valor > 0 ? '↑' : valor < 0 ? '↓' : '→';
        const classe = valor > 0 ? 'positive' : valor < 0 ? 'negative' : 'neutral';
        const texto = valor !== 0 ? `${Math.abs(valor).toFixed(1)}% vs período anterior` : 'Sem mudança';
        
        trendMTBF.className = `stat-trend ${classe}`;
        trendMTBF.innerHTML = `<span>${icone}</span><span>${texto}</span>`;
    }
    
    // Tendência MTTR
    const trendMTTR = document.getElementById('trend-mttr');
    if (trendMTTR && variacoes.mttr !== undefined) {
        const valor = variacoes.mttr;
        // Para MTTR, valores negativos são bons (menos tempo de reparo)
        const icone = valor < 0 ? '↓' : valor > 0 ? '↑' : '→';
        const classe = valor < 0 ? 'positive' : valor > 0 ? 'negative' : 'neutral';
        const texto = valor !== 0 ? `${Math.abs(valor).toFixed(1)}% vs período anterior` : 'Sem mudança';
        
        trendMTTR.className = `stat-trend ${classe}`;
        trendMTTR.innerHTML = `<span>${icone}</span><span>${texto}</span>`;
    }
    
    // Tendência Disponibilidade
    const trendDisp = document.getElementById('trend-disp');
    if (trendDisp && variacoes.disponibilidade !== undefined) {
        const valor = variacoes.disponibilidade;
        const icone = valor > 0 ? '↑' : valor < 0 ? '↓' : '→';
        const classe = valor > 0 ? 'positive' : valor < 0 ? 'negative' : 'neutral';
        const texto = valor !== 0 ? `${Math.abs(valor).toFixed(2)}% vs período anterior` : 'Sem mudança';
        
        trendDisp.className = `stat-trend ${classe}`;
        trendDisp.innerHTML = `<span>${icone}</span><span>${texto}</span>`;
    }
    
    // Tendência Falhas
    const trendFalhas = document.getElementById('trend-falhas');
    if (trendFalhas && variacoes.falhas !== undefined) {
        const valor = variacoes.falhas;
        // Para falhas, valores negativos são bons (menos falhas)
        const icone = valor < 0 ? '↓' : valor > 0 ? '↑' : '→';
        const classe = valor < 0 ? 'positive' : valor > 0 ? 'negative' : 'neutral';
        const texto = valor !== 0 ? `${Math.abs(valor).toFixed(1)}% vs período anterior` : 'Sem mudança';
        
        trendFalhas.className = `stat-trend ${classe}`;
        trendFalhas.innerHTML = `<span>${icone}</span><span>${texto}</span>`;
    }
}

function atualizarDetalhesCards(resumo) {
    // Detalhe MTBF
    const detailMTBF = document.getElementById('detail-mtbf');
    if (detailMTBF && resumo.periodo_anterior && resumo.periodo_anterior.mtbf_medio !== undefined) {
        const anterior = resumo.periodo_anterior.mtbf_medio || 0;
        detailMTBF.textContent = `Período anterior: ${anterior.toFixed(1)}h`;
    } else if (detailMTBF) {
        detailMTBF.textContent = 'Sem dados do período anterior';
    }
    
    // Detalhe MTTR
    const detailMTTR = document.getElementById('detail-mttr');
    if (detailMTTR && resumo.periodo_anterior && resumo.periodo_anterior.mttr_medio !== undefined) {
        const anterior = resumo.periodo_anterior.mttr_medio || 0;
        detailMTTR.textContent = `Período anterior: ${anterior.toFixed(1)}h`;
    } else if (detailMTTR) {
        detailMTTR.textContent = 'Sem dados do período anterior';
    }
    
    // Detalhe Disponibilidade
    const detailDisp = document.getElementById('detail-disp');
    if (detailDisp && resumo.maquinas_criticas !== undefined) {
        detailDisp.textContent = `${resumo.maquinas_criticas} máquina(s) crítica(s) (<90%)`;
    } else if (detailDisp) {
        detailDisp.textContent = 'Nenhuma máquina crítica';
    }
    
    // Detalhe Falhas
    const detailFalhas = document.getElementById('detail-falhas');
    if (detailFalhas && resumo.distribuicao_falhas && 
        resumo.distribuicao_falhas.manutencao_percent !== undefined && 
        resumo.distribuicao_falhas.quebra_percent !== undefined) {
        const dist = resumo.distribuicao_falhas;
        detailFalhas.textContent = `${dist.manutencao_percent.toFixed(0)}% Manutenção | ${dist.quebra_percent.toFixed(0)}% Quebras`;
    } else if (detailFalhas) {
        detailFalhas.textContent = 'Sem dados de distribuição';
    }
}

function renderizarInsights(insights) {
    const container = document.getElementById('insights-grid');
    if (!container) return;
    
    if (!insights || insights.length === 0) {
        container.innerHTML = '<div class="insight-placeholder">✓ Nenhum insight ou alerta no momento. Sistema operando normalmente.</div>';
        return;
    }
    
    container.innerHTML = insights.map(insight => {
        const icones = {
            'positivo': '✓',
            'sucesso': '★',
            'alerta': '⚠',
            'critico': '✖',
            'info': 'ℹ'
        };
        
        const icone = icones[insight.tipo] || 'ℹ';
        
        return `
            <div class="insight-card ${insight.tipo}">
                <div class="insight-header">
                    <div class="insight-icon">${icone}</div>
                    <h4 class="insight-title">${insight.titulo}</h4>
                </div>
                <p class="insight-description">${insight.descricao}</p>
                ${insight.recomendacao ? `<div class="insight-recommendation">${insight.recomendacao}</div>` : ''}
            </div>
        `;
    }).join('');
}

function atualizarCardsSecundarios(resumo) {
    // Máquinas Excelentes
    const excelentesEl = document.getElementById('maquinas-excelentes');
    if (excelentesEl) {
        excelentesEl.textContent = resumo.maquinas_excelentes !== undefined ? resumo.maquinas_excelentes : 0;
    }
    
    // Máquinas Críticas
    const criticasEl = document.getElementById('maquinas-criticas');
    if (criticasEl) {
        criticasEl.textContent = resumo.maquinas_criticas !== undefined ? resumo.maquinas_criticas : 0;
    }
    
    // Total de Quebras
    const quebrasEl = document.getElementById('quebras-total');
    if (quebrasEl) {
        if (resumo.distribuicao_falhas && resumo.distribuicao_falhas.quebras !== undefined) {
            quebrasEl.textContent = resumo.distribuicao_falhas.quebras;
        } else {
            quebrasEl.textContent = 0;
        }
    }
    
    // Total de Manutenções
    const manutencaoEl = document.getElementById('manutencao-total');
    if (manutencaoEl) {
        if (resumo.distribuicao_falhas && resumo.distribuicao_falhas.manutencao !== undefined) {
            manutencaoEl.textContent = resumo.distribuicao_falhas.manutencao;
        } else {
            manutencaoEl.textContent = 0;
        }
    }
}

// ==================== GRÁFICOS ====================
function renderizarGraficoMTBF(dados) {
    const ctx = document.getElementById('grafico-mtbf');
    if (!ctx) return;
    
    // Filtrar apenas máquinas com dados
    const dadosFiltrados = dados.filter(d => d.mtbf_horas !== null);
    
    if (dadosFiltrados.length === 0) {
        ctx.parentElement.innerHTML = '<p style="text-align:center; padding: 40px; color: #999;">Sem dados para exibir</p>';
        return;
    }
    
    const labels = dadosFiltrados.map(d => d.codigo);
    const values = dadosFiltrados.map(d => d.mtbf_horas);
    
    // Cores baseadas em limites
    const cores = values.map(v => {
        if (v > 200) return '#28a745';  // Verde - Excelente
        if (v > 120) return '#17a2b8';  // Azul - Bom
        if (v > 80) return '#ffc107';   // Amarelo - Médio
        return '#dc3545';                // Vermelho - Crítico
    });
    
    if (graficoMTBF) graficoMTBF.destroy();
    
    graficoMTBF = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'MTBF (horas)',
                data: values,
                backgroundColor: cores,
                borderColor: '#333',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    title: { 
                        display: true, 
                        text: 'Horas',
                        font: { size: 14 }
                    }
                }
            },
            plugins: {
                title: {
                    display: false
                },
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const index = context.dataIndex;
                            const dado = dadosFiltrados[index];
                            const valor = context.parsed.y;
                            
                            let status = 'Crítico';
                            let meta = '> 80h';
                            if (valor > 200) {
                                status = 'Excelente';
                                meta = '> 200h';
                            } else if (valor > 120) {
                                status = 'Bom';
                                meta = '> 120h';
                            } else if (valor > 80) {
                                status = 'Médio';
                                meta = '> 80h';
                            }
                            
                            return [
                                `MTBF: ${valor.toFixed(1)} horas`,
                                `Status: ${status}`,
                                `Meta: ${meta}`,
                                `Falhas: ${dado.num_falhas || 0}`,
                                dado.disponibilidade ? `Disponibilidade: ${dado.disponibilidade.toFixed(1)}%` : ''
                            ].filter(Boolean);
                        }
                    }
                }
            }
        }
    });
}

function renderizarGraficoMTTR(dados) {
    const ctx = document.getElementById('grafico-mttr');
    if (!ctx) return;
    
    const dadosFiltrados = dados.filter(d => d.mttr_horas !== null);
    
    if (dadosFiltrados.length === 0) {
        ctx.parentElement.innerHTML = '<p style="text-align:center; padding: 40px; color: #999;">Sem dados para exibir</p>';
        return;
    }
    
    const labels = dadosFiltrados.map(d => d.codigo);
    const values = dadosFiltrados.map(d => d.mttr_horas);
    
    // Cores inversas (menor é melhor)
    const cores = values.map(v => {
        if (v < 2) return '#28a745';     // Verde - Excelente
        if (v < 4) return '#17a2b8';     // Azul - Bom
        if (v < 6) return '#ffc107';     // Amarelo - Médio
        return '#dc3545';                 // Vermelho - Crítico
    });
    
    if (graficoMTTR) graficoMTTR.destroy();
    
    graficoMTTR = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'MTTR (horas)',
                data: values,
                backgroundColor: cores,
                borderColor: '#333',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    title: { 
                        display: true, 
                        text: 'Horas',
                        font: { size: 14 }
                    }
                }
            },
            plugins: {
                title: {
                    display: false
                },
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const index = context.dataIndex;
                            const dado = dadosFiltrados[index];
                            const valor = context.parsed.y;
                            
                            let status = 'Crítico (>6h)';
                            let avaliacao = 'Tempo de reparo muito alto';
                            if (valor < 2) {
                                status = 'Excelente (<2h)';
                                avaliacao = 'Reparos muito rápidos';
                            } else if (valor < 4) {
                                status = 'Bom (<4h)';
                                avaliacao = 'Reparos eficientes';
                            } else if (valor < 6) {
                                status = 'Médio (<6h)';
                                avaliacao = 'Reparos dentro da média';
                            }
                            
                            return [
                                `MTTR: ${valor.toFixed(2)} horas`,
                                `Status: ${status}`,
                                avaliacao,
                                `Total Paradas: ${dado.num_falhas || 0}`
                            ];
                        }
                    }
                }
            }
        }
    });
}

function renderizarGraficoDispersao(dados) {
    const ctx = document.getElementById('grafico-dispersao');
    if (!ctx) return;
    
    const dadosFiltrados = dados.filter(d => d.mtbf_horas && d.mttr_horas);
    
    if (dadosFiltrados.length === 0) {
        ctx.parentElement.innerHTML = '<p style="text-align:center; padding: 40px; color: #999;">Sem dados para exibir</p>';
        return;
    }
    
    const pontos = dadosFiltrados.map(d => ({
        x: d.mtbf_horas,
        y: d.mttr_horas,
        label: d.codigo,
        disponibilidade: d.disponibilidade_percentual,
        falhas: d.num_falhas
    }));
    
    if (graficoDispersao) graficoDispersao.destroy();
    
    graficoDispersao = new Chart(ctx, {
        type: 'scatter',
        data: {
            datasets: [{
                label: 'Máquinas',
                data: pontos,
                backgroundColor: pontos.map(p => {
                    if (p.disponibilidade >= 98) return '#28a745';
                    if (p.disponibilidade >= 95) return '#17a2b8';
                    if (p.disponibilidade >= 90) return '#ffc107';
                    return '#dc3545';
                }),
                borderColor: '#333',
                borderWidth: 1,
                pointRadius: 8,
                pointHoverRadius: 12
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                x: {
                    title: { 
                        display: true, 
                        text: 'MTBF (horas)',
                        font: { size: 14 }
                    },
                    beginAtZero: true
                },
                y: {
                    title: { 
                        display: true, 
                        text: 'MTTR (horas)',
                        font: { size: 14 }
                    },
                    beginAtZero: true
                }
            },
            plugins: {
                title: {
                    display: false
                },
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const ponto = context.raw;
                            const mtbf = ponto.x.toFixed(1);
                            const mttr = ponto.y.toFixed(2);
                            const disp = ponto.disponibilidade ? ponto.disponibilidade.toFixed(1) : 'N/A';
                            
                            let quadrante = '';
                            if (ponto.x > 120 && ponto.y < 4) {
                                quadrante = ' IDEAL: Alto MTBF + Baixo MTTR';
                            } else if (ponto.x > 120 && ponto.y >= 4) {
                                quadrante = ' Atenção: Bom MTBF mas MTTR alto';
                            } else if (ponto.x <= 120 && ponto.y < 4) {
                                quadrante = ' Atenção: Baixo MTBF mas MTTR bom';
                            } else {
                                quadrante = ' CRÍTICO: Baixo MTBF + Alto MTTR';
                            }
                            
                            return [
                                `Máquina: ${ponto.label}`,
                                `MTBF: ${mtbf}h`,
                                `MTTR: ${mttr}h`,
                                `Disponibilidade: ${disp}%`,
                                `Falhas: ${ponto.falhas || 0}`,
                                '',
                                quadrante
                            ];
                        }
                    }
                },
                annotation: {
                    annotations: {
                        line1: {
                            type: 'line',
                            xMin: 120,
                            xMax: 120,
                            borderColor: 'rgba(108, 117, 125, 0.3)',
                            borderWidth: 2,
                            borderDash: [5, 5],
                            label: {
                                enabled: true,
                                content: 'Meta MTBF (120h)',
                                position: 'start'
                            }
                        },
                        line2: {
                            type: 'line',
                            yMin: 4,
                            yMax: 4,
                            borderColor: 'rgba(108, 117, 125, 0.3)',
                            borderWidth: 2,
                            borderDash: [5, 5],
                            label: {
                                enabled: true,
                                content: 'Meta MTTR (4h)',
                                position: 'start'
                            }
                        }
                    }
                }
            }
        }
    });
}

function renderizarGraficoEvolucao(dados) {
    const ctx = document.getElementById('grafico-evolucao');
    if (!ctx) return;
    
    if (dados.length === 0) {
        ctx.parentElement.innerHTML = '<p style="text-align:center; padding: 40px; color: #999;">Sem dados para exibir</p>';
        return;
    }
    
    const labels = dados.map(d => {
        const [ano, mes] = d.periodo.split('-');
        const meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];
        return `${meses[parseInt(mes) - 1]}/${ano}`;
    });
    
    const mtbfValues = dados.map(d => d.mtbf_horas);
    const mttrValues = dados.map(d => d.mttr_horas);
    const dispValues = dados.map(d => d.disponibilidade);
    const falhasValues = dados.map(d => d.total_falhas);
    
    if (graficoEvolucao) graficoEvolucao.destroy();
    
    graficoEvolucao = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'MTBF (horas)',
                    data: mtbfValues,
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.1)',
                    yAxisID: 'y',
                    tension: 0.4,
                    borderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7
                },
                {
                    label: 'MTTR (horas)',
                    data: mttrValues,
                    borderColor: '#2196F3',
                    backgroundColor: 'rgba(33, 150, 243, 0.1)',
                    yAxisID: 'y',
                    tension: 0.4,
                    borderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7
                },
                {
                    label: 'Disponibilidade (%)',
                    data: dispValues,
                    borderColor: '#FF9800',
                    backgroundColor: 'rgba(255, 152, 0, 0.1)',
                    yAxisID: 'y1',
                    tension: 0.4,
                    borderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Horas (MTBF/MTTR)',
                        font: { size: 14 }
                    },
                    beginAtZero: true
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Disponibilidade (%)',
                        font: { size: 14 }
                    },
                    min: 0,
                    max: 100,
                    grid: {
                        drawOnChartArea: false
                    }
                }
            },
            plugins: {
                title: {
                    display: false
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        title: function(context) {
                            return `Período: ${context[0].label}`;
                        },
                        afterBody: function(context) {
                            const index = context[0].dataIndex;
                            const falhas = falhasValues[index];
                            const mtbf = mtbfValues[index];
                            const mttr = mttrValues[index];
                            const disp = dispValues[index];
                            
                            let tendencia = '';
                            if (index > 0) {
                                const mtbfAnterior = mtbfValues[index - 1];
                                const mttrAnterior = mttrValues[index - 1];
                                const varMTBF = ((mtbf - mtbfAnterior) / mtbfAnterior * 100).toFixed(1);
                                const varMTTR = ((mttr - mttrAnterior) / mttrAnterior * 100).toFixed(1);
                                
                                tendencia = `\n━━━━━━━━━━━━━━━━━━━━\nVariação vs mês anterior:\n` +
                                           `MTBF: ${varMTBF > 0 ? '+' : ''}${varMTBF}%\n` +
                                           `MTTR: ${varMTTR > 0 ? '+' : ''}${varMTTR}%`;
                            }
                            
                            let avaliacao = '';
                            if (disp >= 95) {
                                avaliacao = '\n✓ Performance Excelente';
                            } else if (disp >= 90) {
                                avaliacao = '\n⚠ Performance Aceitável';
                            } else {
                                avaliacao = '\n✖ Performance Crítica';
                            }
                            
                            return `\nTotal de falhas: ${falhas}${tendencia}${avaliacao}`;
                        }
                    }
                }
            }
        }
    });
}

// ==================== TABELA ====================
function renderizarTabela(dados) {
    const tbody = document.getElementById('tbody-ranking');
    
    if (dados.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="empty-row">
                    <i class="fas fa-inbox"></i>
                    Nenhum dado disponível para o período selecionado
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = dados.map((item, index) => {
        const badgeClass = `badge-${item.cor}`;
        const mtbf = item.mtbf_horas ? `${item.mtbf_horas}h` : '--';
        const mttr = item.mttr_horas ? `${item.mttr_horas}h` : '--';
        const disp = item.disponibilidade_percentual ? `${item.disponibilidade_percentual}%` : '--';
        
        // Emoji para ranking
        let rankIcon = '';
        if (index === 0) rankIcon = '🥇';
        else if (index === 1) rankIcon = '🥈';
        else if (index === 2) rankIcon = '🥉';
        
        return `
            <tr>
                <td><strong>${rankIcon} ${index + 1}</strong></td>
                <td>
                    <strong>${item.codigo}</strong><br>
                    <small>${item.nome}</small>
                </td>
                <td>${item.tipo_maquina}</td>
                <td><span class="badge badge-secondary">${item.numero_falhas}</span></td>
                <td><strong>${mtbf}</strong></td>
                <td><strong>${mttr}</strong></td>
                <td><strong>${disp}</strong></td>
                <td><span class="badge ${badgeClass}">${item.status_classificacao}</span></td>
            </tr>
        `;
    }).join('');
}

// ==================== FILTROS E AÇÕES ====================
function aplicarFiltros() {
    carregarDados();
}

function limparFiltros() {
    document.getElementById('filtro-maquina').value = '';
    definirDatasDefault();
    carregarDados();
}

function exportarDados() {
    if (dadosMTBF.length === 0) {
        showNotification('Não há dados para exportar', 'warning');
        return;
    }
    
    // Criar CSV
    let csv = 'Rank,Código,Nome,Tipo,Falhas,MTBF(h),MTTR(h),Disponibilidade(%),Status\n';
    
    dadosMTBF.forEach((item, index) => {
        csv += [
            index + 1,
            `"${item.codigo}"`,
            `"${item.nome}"`,
            item.tipo_maquina,
            item.numero_falhas,
            item.mtbf_horas || '--',
            item.mttr_horas || '--',
            item.disponibilidade_percentual || '--',
            item.status_classificacao
        ].join(',') + '\n';
    });
    
    // Download
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `mtbf_mttr_${new Date().toISOString().slice(0,10)}.csv`;
    link.click();
    
    showNotification('Dados exportados com sucesso', 'success');
}

// ==================== UTILITÁRIOS ====================
function formatarDataInput(data) {
    const ano = data.getFullYear();
    const mes = String(data.getMonth() + 1).padStart(2, '0');
    const dia = String(data.getDate()).padStart(2, '0');
    return `${ano}-${mes}-${dia}`;
}

function showNotification(message, type) {
    // Reutilizar função de notificação existente no sistema
    if (typeof window.showNotification === 'function') {
        window.showNotification(message, type);
    } else {
        showPopup(message, type, type === 'error' ? 'Erro' : type === 'success' ? 'Sucesso' : 'Informação');
    }
}
