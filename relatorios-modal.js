// Funções auxiliares para modais de produção

// Funções para o modal de produção
function createProdDiariaChart(dados, options = {}) {
    const ctx = document.getElementById('chart-prod-diaria');
    if (!ctx) return;
    const unidade = options.unidade === 'kg' ? 'kg' : 'm';

    const dadosOrdenados = [...(dados || [])].sort((a, b) => {
        const dataA = new Date(`${a.data}T00:00:00`);
        const dataB = new Date(`${b.data}T00:00:00`);
        return dataA - dataB;
    });
    
    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();
    
    const labels = dadosOrdenados.map(d => {
        const date = new Date(d.data + 'T00:00:00');
        return date.toLocaleDateString('pt-BR');
    });
    const valores = dadosOrdenados.map(d => Number(d.total || 0));
    const valoresKg = dadosOrdenados.map(d => Number(d.total_kg || 0));
    const possuiKg = valoresKg.some(v => v > 0);

    const datasets = [{
        label: 'Produção (m)',
        data: valores,
        borderColor: 'rgb(33, 150, 243)',
        backgroundColor: 'rgba(33, 150, 243, 0.1)',
        borderWidth: 2,
        fill: true,
        tension: 0.4,
        yAxisID: 'y'
    }];

    if (possuiKg) {
        datasets.push({
            label: 'Produção (kg)',
            data: valoresKg,
            borderColor: 'rgb(76, 175, 80)',
            backgroundColor: 'rgba(76, 175, 80, 0.12)',
            borderWidth: 2,
            fill: false,
            tension: 0.35,
            yAxisID: 'y1'
        });
    }
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: possuiKg },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.dataset.label || 'Produção';
                            return `${label}: ${context.parsed.y.toLocaleString('pt-BR')}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Metros' },
                    ticks: {
                        callback: function(value) {
                            return `${value.toLocaleString('pt-BR')} m`;
                        }
                    }
                },
                y1: {
                    beginAtZero: true,
                    display: possuiKg,
                    position: 'right',
                    title: { display: true, text: 'Quilos' },
                    grid: {
                        drawOnChartArea: false
                    },
                    ticks: {
                        callback: function(value) {
                            return `${value.toLocaleString('pt-BR')} kg`;
                        }
                    }
                }
            }
        }
    });
}

function createProdMaquinasChart(dados, options = {}) {
    const ctx = document.getElementById('chart-prod-maquinas');
    if (!ctx) return;
    const unidade = options.unidade === 'kg' ? 'kg' : 'm';
    
    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();
    
    // Top 5 máquinas
    const top5 = dados.slice(0, 5);
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: top5.map(m => m.maquina),
            datasets: [{
                label: `Produção (${unidade})`,
                data: top5.map(m => m.total),
                backgroundColor: 'rgba(76, 175, 80, 0.7)',
                borderColor: 'rgb(76, 175, 80)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Produção: ${context.parsed.y.toLocaleString('pt-BR')} ${unidade}`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: unidade === 'kg' ? 'Quilos' : 'Metros' },
                    ticks: {
                        callback: function(value) {
                            return `${value.toLocaleString('pt-BR')} ${unidade}`;
                        }
                    }
                }
            }
        }
    });
}

function createProdTurnosChart(dados, options = {}) {
    const ctx = document.getElementById('chart-prod-turnos');
    if (!ctx) return;
    const unidade = options.unidade === 'kg' ? 'kg' : 'm';
    
    const existingChart = Chart.getChart(ctx);
    if (existingChart) existingChart.destroy();
    
    const temDetalheDiaTurno = Array.isArray(dados) && dados.some(item => item && item.data);

    if (temDetalheDiaTurno) {
        const normalizarData = (valor) => {
            const date = new Date(`${valor}T00:00:00`);
            return date.toLocaleDateString('pt-BR');
        };

        const dias = [...new Set(dados.map(item => item.data))].sort((a, b) => new Date(a) - new Date(b));
        const labels = dias.map(normalizarData);
        const turnos = ['Turno A', 'Turno B', 'Turno C'];
        const cores = {
            'Turno A': { bg: 'rgba(33, 150, 243, 0.7)', border: 'rgb(33, 150, 243)' },
            'Turno B': { bg: 'rgba(76, 175, 80, 0.7)', border: 'rgb(76, 175, 80)' },
            'Turno C': { bg: 'rgba(255, 193, 7, 0.75)', border: 'rgb(255, 193, 7)' }
        };

        const mapaPorDiaTurno = new Map();
        dados.forEach(item => {
            mapaPorDiaTurno.set(`${item.data}|${item.turno}`, {
                total: Number(item.total || 0),
                totalKg: Number(item.total_kg || 0)
            });
        });

        const datasets = turnos.map(turno => {
            const serie = dias.map(dia => mapaPorDiaTurno.get(`${dia}|${turno}`)?.total || 0);
            const serieKg = dias.map(dia => mapaPorDiaTurno.get(`${dia}|${turno}`)?.totalKg || 0);
            return {
                label: turno,
                data: serie,
                kgData: serieKg,
                backgroundColor: cores[turno].bg,
                borderColor: cores[turno].border,
                borderWidth: 1
            };
        });

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels,
                datasets
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom' },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const metros = Number(context.parsed.y || 0);
                                const kg = Number(context.dataset.kgData?.[context.dataIndex] || 0);
                                return `${context.dataset.label}: ${metros.toLocaleString('pt-BR')} m | ${kg.toLocaleString('pt-BR')} kg`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: { display: true, text: 'Data' }
                    },
                    y: {
                        beginAtZero: true,
                        title: { display: true, text: 'Produção (m)' },
                        ticks: {
                            callback: function(value) {
                                return `${value.toLocaleString('pt-BR')} m`;
                            }
                        }
                    }
                }
            }
        });
        return;
    }

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: dados.map(t => t.turno),
            datasets: [{
                data: dados.map(t => t.total),
                backgroundColor: [
                    'rgba(33, 150, 243, 0.7)',
                    'rgba(76, 175, 80, 0.7)',
                    'rgba(255, 193, 7, 0.7)'
                ],
                borderColor: [
                    'rgb(33, 150, 243)',
                    'rgb(76, 175, 80)',
                    'rgb(255, 193, 7)'
                ],
                borderWidth: 2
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
                            return `${context.label}: ${context.parsed.toLocaleString('pt-BR')} ${unidade} (${percent}%)`;
                        }
                    }
                }
            }
        }
    });
}

function renderTabelaProducao(data, tipoOrOptions) {
    const container = document.getElementById('producao-tabela');
    if (!container) return;

    const options = (typeof tipoOrOptions === 'string')
        ? { tipo: tipoOrOptions }
        : (tipoOrOptions || {});

    const tipo = String(options.tipo || 'total');
    const unidade = options.unidade === 'kg' ? 'kg' : 'm';

    const producaoTotalM = Number(data?.producao_total || 0);
    const producaoTotalKg = Number(data?.producao_total_kg || 0);
    const fatorConversao = Number.isFinite(options.fatorConversao)
        ? Number(options.fatorConversao)
        : (unidade === 'kg' && producaoTotalM > 0 ? producaoTotalKg / producaoTotalM : 1);
    
    // Determinar quais dados mostrar baseado no tipo
    let dadosTabela = [];
    let colunas = [];
    
    if (tipo.includes('corpo') || tipo.includes('fundo')) {
        // Filtrar dados por tipo de tecido
        dadosTabela = (data.por_maquina || data.producao_por_maquina || []).filter(m => {
            if (tipo.includes('corpo')) {
                return m.tipo_maquina && m.tipo_maquina.toLowerCase().includes('corpo');
            } else {
                return m.tipo_maquina && m.tipo_maquina.toLowerCase().includes('fundo');
            }
        });
        colunas = ['Máquina', 'Tipo', `Produção (${unidade})`, 'Meta (m)', 'Eficiência'];
    } else {
        dadosTabela = data.por_maquina || data.producao_por_maquina || [];
        colunas = ['Máquina', 'Tipo', `Produção (${unidade})`, 'Meta (m)', 'Eficiência'];
    }
    
    let html = `
        <div class="table-responsive">
            <h4><i class="fas fa-table"></i> Detalhamento por Máquina</h4>
            <table class="efficiency-table">
                <thead>
                    <tr>
                        ${colunas.map(col => `<th>${col}</th>`).join('')}
                    </tr>
                </thead>
                <tbody>
    `;
    
    dadosTabela.forEach(item => {
        const totalBase = Number(item.total || 0);
        const totalExibicao = unidade === 'kg' ? (totalBase * fatorConversao) : totalBase;
        const eficiencia = item.meta_total > 0 ? (Number(item.total || 0) / item.meta_total * 100) : 0;
        const efClass = eficiencia >= 100 ? 'success' : eficiencia >= 80 ? 'warning' : 'danger';
        
        html += `
            <tr>
                <td><strong>${item.maquina}</strong></td>
                <td>${item.tipo_maquina || '-'}</td>
                <td class="text-right">${totalExibicao.toFixed(unidade === 'kg' ? 2 : 0)} ${unidade}</td>
                <td class="text-right">${item.meta_total ? item.meta_total.toFixed(0) : '-'} m</td>
                <td class="text-right">
                    <span class="badge badge-${efClass}">${eficiencia.toFixed(2)}%</span>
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

function exportarProducao() {
    showInfo('Funcionalidade de exportação em desenvolvimento');
}
