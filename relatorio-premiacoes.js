// JavaScript para Relatório de Premiações

let dadosRelatorio = [];
let dadosFiltrados = [];
let modalColaboradorId = null; // ID do colaborador cujo modal está aberto

document.addEventListener('DOMContentLoaded', function() {
    initializeRelatorioPremiacao();
});

function initializeRelatorioPremiacao() {
    console.log('Inicializando relatório de premiações...');
    
    // Carregar tipos de tecido disponíveis
    carregarTiposTecido();
    
    // Carregar dados
    carregarRelatorioPremiacao();
    
    // Setup event listeners
    setupEventListeners();
    
    console.log('Relatório de premiações inicializado!');
}

function setupEventListeners() {
    // Filtro de período
    const periodoSelect = document.getElementById('periodo-premiacao');
    if (periodoSelect) {
        periodoSelect.addEventListener('change', function() {
            togglePeriodoPersonalizado(this.value);
        });
    }
    
    // Busca de colaborador
    const searchInput = document.getElementById('search-colaborador');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            filtrarPorNome(this.value);
        });
    }
    
    // Configurar datas padrão
    const hoje = dataLocalISO();
    const primeiroDiaMes = dataLocalISO(new Date(new Date().getFullYear(), new Date().getMonth(), 1));
    
    const dataInicio = document.getElementById('data-inicio');
    const dataFim = document.getElementById('data-fim');
    
    if (dataInicio) dataInicio.value = primeiroDiaMes;
    if (dataFim) dataFim.value = hoje;
}

async function carregarTiposTecido() {
    try {
        const response = await apiRequest('/tipos-tecidos/ativos');
        
        if (response.success && response.data) {
            const select = document.getElementById('filtro-tipo-tecido');
            if (select) {
                // Manter a opção "Todos"
                select.innerHTML = '<option value="">Todos</option>';
                
                // Adicionar tipos de tecido cadastrados
                response.data.forEach(tipo => {
                    const option = document.createElement('option');
                    option.value = tipo.nome;
                    option.textContent = tipo.nome;
                    select.appendChild(option);
                });
            }
        }
    } catch (error) {
        console.error('Erro ao carregar tipos de tecido:', error);
        // Manter apenas "Todos" em caso de erro
    }
}

function togglePeriodoPersonalizado(periodo) {
    const filtroDataInicio = document.getElementById('filtro-data-inicio');
    const filtroDataFim = document.getElementById('filtro-data-fim');
    
    if (periodo === 'personalizado') {
        if (filtroDataInicio) filtroDataInicio.style.display = 'block';
        if (filtroDataFim) filtroDataFim.style.display = 'block';
    } else {
        if (filtroDataInicio) filtroDataInicio.style.display = 'none';
        if (filtroDataFim) filtroDataFim.style.display = 'none';
        aplicarFiltros();
    }
}

async function aplicarFiltros() {
    const periodo = document.getElementById('periodo-premiacao').value;
    const turno = document.getElementById('filtro-turno').value;
    
    let dataInicio = null;
    let dataFim = null;
    
    if (periodo === 'personalizado') {
        dataInicio = document.getElementById('data-inicio').value;
        dataFim = document.getElementById('data-fim').value;
        
        if (!dataInicio || !dataFim) {
            showError('Por favor, selecione as datas de início e fim');
            return;
        }
        
        if (new Date(dataInicio) > new Date(dataFim)) {
            showError('A data de início deve ser anterior à data de fim');
            return;
        }
    }
    
    await carregarRelatorioPremiacao(periodo, turno, dataInicio, dataFim);
    
    // Se houver um modal aberto, atualizar seus dados
    if (modalColaboradorId) {
        await verDetalhes(modalColaboradorId);
    }
}

async function carregarRelatorioPremiacao(periodo = 'mes_atual', turno = '', dataInicio = null, dataFim = null) {
    const loadingEl = document.getElementById('loading-premiacao');
    const containerEl = document.getElementById('relatorio-premiacao-container');
    
    if (loadingEl) loadingEl.style.display = 'flex';
    if (containerEl) containerEl.innerHTML = '';
    
    try {
        let url = `/metas/relatorio-premiacao?periodo=${periodo}`;
        
        if (periodo === 'personalizado' && dataInicio && dataFim) {
            url += `&data_inicio=${dataInicio}&data_fim=${dataFim}`;
        }
        
        if (turno) {
            url += `&turno=${turno}`;
        }

        const pageSetor = (window.PAGE_SETOR || '').trim();
        if (pageSetor) {
            url += `&setor=${encodeURIComponent(pageSetor)}`;
        }
        
        const response = await apiRequest(url);
        
        if (response.success) {
            dadosRelatorio = response.data;
            dadosFiltrados = [...dadosRelatorio];
            
            exibirRelatorioPremiacao(dadosFiltrados, response.resumo);
            atualizarPeriodoDescricao(response.resumo);
        } else {
            throw new Error(response.error || 'Erro ao carregar relatório');
        }
    } catch (error) {
        console.error('Erro ao carregar relatório de premiações:', error);
        if (containerEl) {
            containerEl.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-exclamation-circle"></i>
                    <h3>Erro ao carregar relatório</h3>
                    <p>${error.message}</p>
                    <button class="btn btn-primary" onclick="aplicarFiltros()">
                        <i class="fas fa-sync"></i>
                        Tentar novamente
                    </button>
                </div>
            `;
        }
        showError('Erro ao carregar relatório de premiações');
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
        
        atualizarResumo(0, 0, 0, 0);
        return;
    }
    
    // Criar tabela
    let html = `
        <div class="table-responsive">
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th width="60" class="text-center" style="text-align: center;">Pos.</th>
                        <th width="250"class="text-center" style="text-align: center;">Colaborador</th>
                        <th width="80" class="text-center" style="text-align: center;">Turno</th>
                        <th width="100"class="text-center" style="text-align: center;">Produção</th>
                        <th width="100"class="text-center" style="text-align: center;">Meta</th>
                        <th width="90" class="text-center" title="Eficiência geral" style="text-align: center;">
                            Eficiência
                            <i class="fas fa-info-circle" style="text-align: center; font-size: 0.8em; color: var(--info-color);"></i>
                        </th>
                        <th width="80" class="text-center" style="text-align: center;">Leituras</th>
                        <th width="200" style="text-align: center;">Metas Conquistadas</th>
                        <th width="120" class="text-center" style="text-align: center;">Média de Atingimento</th>
                        <th width="120" class="text-center" style="text-align: center;">Valor a Pagar</th>
                        <th width="60" class="text-center" style="text-align: center;">Ações</th>
                    </tr>
                </thead>
                <tbody>
    `;
    
    dados.forEach((colaborador, index) => {
        const posicao = index + 1;
        let medalha = '';
        let posicaoClass = '';
        
        if (posicao === 1) {
            medalha = '';
            posicaoClass = 'primeiro-lugar';
        } else if (posicao === 2) {
            medalha = '';
            posicaoClass = 'segundo-lugar';
        } else if (posicao === 3) {
            medalha = '';
            posicaoClass = 'terceiro-lugar';
        }
        
        const percentualClass = colaborador.percentual >= 100 ? 'success' : 
                                colaborador.percentual >= 85 ? 'warning' : 'danger';
        const mediaAtingimento = Number(colaborador.media_atingimento);
        const mediaAtingimentoValor = Number.isFinite(mediaAtingimento) ? mediaAtingimento : Number(colaborador.percentual || 0);
        const mediaAtingimentoClass = mediaAtingimentoValor >= 100 ? 'success' :
                        mediaAtingimentoValor >= 85 ? 'warning' : 'danger';
        
        const numMetas = colaborador.premiacoes.length;
        const metasHtml = numMetas > 0 
            ? `
                <div class="metas-resumo-celula">
                    <div class="metas-contador">
                        <i class="fas fa-trophy text-success"></i>
                        <strong>${numMetas} ${numMetas === 1 ? 'meta conquistada' : 'metas conquistadas'}</strong>
                    </div>
                    <div class="metas-lista-badges">
                        ${colaborador.premiacoes.map(p => `
                            <div class="premiacao-badge">
                                <span class="badge badge-success">${p.nome_meta}</span>
                                <small>R$ ${p.valor_total.toFixed(2)}</small>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `
            : '<span class="text-muted">Nenhuma meta atingida</span>';
        
        const valorDestaque = colaborador.valor_total > 0 ? 'valor-positivo' : 'valor-zero';
        const podeVerDetalhes = !colaborador.tipo || colaborador.tipo === 'OPERADOR' || colaborador.tipo === 'URDUMEIRO' || colaborador.tipo === 'TECELAO' || colaborador.tipo === 'CORINGA';
        
        html += `
            <tr class="${posicaoClass}">
                <td class="text-center">
                    <div class="posicao-badge">
                        <span class="medalha">${medalha}</span>
                        <strong>${posicao}º</strong>
                    </div>
                </td>
                <td>
                    <div class="colaborador-info">
                        <strong>${colaborador.nome}</strong>
                    </div>
                </td>
                <td class="text-center">
                    ${colaborador.turno ? `<span class="badge badge-primary">${colaborador.turno}</span>` : '<span class="text-muted">-</span>'}
                </td>
                <td class="text-center">
                    <strong>${colaborador.producao_total.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m</strong>
                </td>
                <td class="text-center">
                    ${colaborador.meta_total.toLocaleString('pt-BR', {maximumFractionDigits: 0})} m
                </td>
                <td class="text-center">
                    <span class="badge badge-${percentualClass}">
                        ${colaborador.percentual.toFixed(2)}%
                    </span>
                </td>
                <td class="text-center">
                    <span class="text-muted">${colaborador.total_leituras}</span>
                </td>
                <td>
                    <div class="metas-lista">
                        ${metasHtml}
                    </div>
                </td>
                <td class="text-center">
                    <span class="badge badge-${mediaAtingimentoClass}">
                        ${mediaAtingimentoValor.toFixed(2)}%
                    </span>
                </td>
                <td class="text-right">
                    <strong class="${valorDestaque}">
                        R$ ${colaborador.valor_total.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}
                    </strong>
                </td>
                <td class="text-center">
                    ${podeVerDetalhes
                        ? `<button class="btn btn-icon btn-sm" onclick="verDetalhes('${colaborador.id}')" title="Ver detalhes">
                               <i class="fas fa-eye"></i>
                           </button>`
                        : '<span class="text-muted">-</span>'}
                </td>
            </tr>
        `;
    });
    
    html += `
                </tbody>
                <tfoot>
                    <tr class="total-row">
                        <td colspan="8" class="text-right"><strong>TOTAL A PAGAR:</strong></td>
                        <td></td>
                        <td class="text-right">
                            <strong class="total-valor">
                                R$ ${resumo.total_a_pagar.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}
                            </strong>
                        </td>
                        <td></td>
                    </tr>
                </tfoot>
            </table>
        </div>
    `;
    
    container.innerHTML = html;
    
    // Atualizar resumo
    const mediaPorColaborador = resumo.colaboradores_premiados > 0 
        ? resumo.total_a_pagar / resumo.colaboradores_premiados 
        : 0;
    
    atualizarResumo(
        resumo.total_colaboradores,
        resumo.colaboradores_premiados,
        resumo.total_a_pagar,
        mediaPorColaborador
    );
}

function atualizarResumo(total, premiados, totalPagar, media) {
    document.getElementById('total-colaboradores').textContent = total;
    document.getElementById('colaboradores-premiados').textContent = premiados;
    document.getElementById('total-pagar').textContent = 
        'R$ ' + totalPagar.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
    document.getElementById('media-premio').textContent = 
        'R$ ' + media.toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
}

function atualizarPeriodoDescricao(resumo) {
    const periodoEl = document.getElementById('periodo-descricao');
    if (periodoEl && resumo) {
        const dataInicio = new Date(resumo.data_inicio + 'T00:00:00').toLocaleDateString('pt-BR');
        const dataFim = new Date(resumo.data_fim + 'T00:00:00').toLocaleDateString('pt-BR');
        
        const periodo = document.getElementById('periodo-premiacao').value;
        let descricaoPeriodo = '';
        
        switch(periodo) {
            case 'mes_atual': {
                const hoje = new Date();
                const mesPassado = new Date(hoje.getFullYear(), hoje.getMonth() - 1, 20);
                const diaFim = new Date(hoje.getFullYear(), hoje.getMonth(), 21);
                descricaoPeriodo = `Mês Atual: ${mesPassado.toLocaleDateString('pt-BR')} a ${diaFim.toLocaleDateString('pt-BR')}`;
                break;
            }
            case 'mes_passado': {
                const hoje2 = new Date();
                const inicioMP = new Date(hoje2.getFullYear(), hoje2.getMonth() - 2, 20);
                const fimMP = new Date(hoje2.getFullYear(), hoje2.getMonth() - 1, 21);
                descricaoPeriodo = `Mês Passado: ${inicioMP.toLocaleDateString('pt-BR')} a ${fimMP.toLocaleDateString('pt-BR')}`;
                break;
            }
            case 'semana_atual':
                descricaoPeriodo = 'Semana Atual';
                break;
            case 'semana_passada':
                descricaoPeriodo = 'Semana Passada';
                break;
            case 'ultimos_7':
                descricaoPeriodo = 'Últimos 7 dias';
                break;
            case 'ultimos_15':
                descricaoPeriodo = 'Últimos 15 dias';
                break;
            case 'ultimos_30':
                descricaoPeriodo = 'Últimos 30 dias';
                break;
            case 'personalizado':
                descricaoPeriodo = 'Período Personalizado';
                break;
            default:
                descricaoPeriodo = 'Período';
        }
        
        const periodosComDataFixa = ['mes_atual', 'mes_passado'];
        if (periodosComDataFixa.includes(periodo)) {
            periodoEl.textContent = descricaoPeriodo;
        } else {
            periodoEl.textContent = `${descricaoPeriodo}: ${dataInicio} a ${dataFim}`;
        }
    }
}

function filtrarPorNome(termo) {
    if (!termo) {
        dadosFiltrados = [...dadosRelatorio];
    } else {
        termo = termo.toLowerCase();
        dadosFiltrados = dadosRelatorio.filter(c => 
            c.nome.toLowerCase().includes(termo)
        );
    }
    
    // Recalcular resumo
    const premiados = dadosFiltrados.filter(c => c.valor_total > 0).length;
    const totalPagar = dadosFiltrados.reduce((sum, c) => sum + c.valor_total, 0);
    const media = premiados > 0 ? totalPagar / premiados : 0;
    
    const resumo = {
        total_colaboradores: dadosFiltrados.length,
        colaboradores_premiados: premiados,
        total_a_pagar: totalPagar
    };
    
    exibirRelatorioPremiacao(dadosFiltrados, resumo);
}

async function verDetalhes(colaboradorId) {
    // Armazenar o ID do colaborador para atualizar o modal quando os filtros mudarem
    modalColaboradorId = colaboradorId;
    
    const colaborador = dadosRelatorio.find(c => c.id === colaboradorId);
    
    if (!colaborador) {
        showError('Colaborador não encontrado');
        return;
    }
    
    const modalBody = document.getElementById('modal-detalhes-body');
    
    // Mostrar loading
    modalBody.innerHTML = '<div class="loading">Carregando detalhes...</div>';
    document.getElementById('modal-detalhes').style.display = 'flex';
    
    try {
        // Buscar leituras detalhadas do funcionário
        const periodoSelect = document.getElementById('periodo-premiacao');
        const turnoSelect = document.getElementById('filtro-turno');
        const tipoTecidoSelect = document.getElementById('filtro-tipo-tecido');
        const periodo = periodoSelect ? periodoSelect.value : 'mes_atual';
        const turno = turnoSelect ? turnoSelect.value : '';
        const tipoTecido = tipoTecidoSelect ? tipoTecidoSelect.value : '';
        
        let url = `/metas/funcionario/${colaboradorId}/detalhes?periodo=${periodo}`;
        if (turno) url += `&turno=${encodeURIComponent(turno)}`;
        if (tipoTecido) url += `&tipo_tecido=${encodeURIComponent(tipoTecido)}`;
        
        // Se período personalizado, adicionar datas
        if (periodo === 'personalizado') {
            const dataInicio = document.getElementById('data-inicio')?.value;
            const dataFim = document.getElementById('data-fim')?.value;
            if (dataInicio && dataFim) {
                url += `&data_inicio=${dataInicio}&data_fim=${dataFim}`;
            }
        }
        
        const response = await apiRequest(url);
        const leituras = response.data || [];
        // Calcular dias distintos de treinamento
        // Filtrar apenas datas válidas (data_leitura)
        const diasTreinamento = new Set(
            leituras
                .map(l => l.data)
                .filter(data => !!data && !isNaN(new Date(data)))
        ).size;
        const resumo = response.resumo || {};
        
        // Usar dados do resumo da API (já filtrados) - nomes corretos da API
        const producaoTotal = Number(resumo.total_producao || 0);
        const metaTotal = Number(resumo.total_meta || 0);
        const totalLeituras = Number(resumo.total_leituras || leituras.length);
        const percentualEficiencia = metaTotal > 0 ? (producaoTotal / metaTotal * 100) : 0;
        const mediaAtingimento = Number(resumo.media_percentual);
        const mediaAtingimentoValor = Number.isFinite(mediaAtingimento) ? mediaAtingimento : 0;
        
        const eficienciaClassExibicao = percentualEficiencia >= 100 ? 'success' : 'warning';
        const mediaAtingimentoClassExibicao = mediaAtingimentoValor >= 100 ? 'success' : 'warning';
        
        let html = `
            <div class="detalhes-colaborador">
                <h4>${colaborador.nome}</h4>
                
                <div class="detalhes-grid">
                    <div class="detalhe-item">
                        <label>Produção Total:</label>
                        <strong>${producaoTotal.toLocaleString('pt-BR', {maximumFractionDigits: 0})} metros</strong>
                    </div>
                    <div class="detalhe-item">
                        <label>Meta Total:</label>
                        <strong>${metaTotal.toLocaleString('pt-BR', {maximumFractionDigits: 0})} metros</strong>
                    </div>
                    <div class="detalhe-item">
                        <label>Eficiência:</label>
                        <strong class="text-${eficienciaClassExibicao}">
                            ${percentualEficiencia.toFixed(2)}%
                        </strong>
                        <small style="color: var(--text-muted); font-size: 0.8em;">
                            <i class="fas fa-info-circle"></i> Eficiência geral
                        </small>
                    </div>
                    <div class="detalhe-item">
                        <label>Média de Atingimento:</label>
                        <strong class="text-${mediaAtingimentoClassExibicao}">
                            ${mediaAtingimentoValor.toFixed(2)}%
                        </strong>
                    </div>
                    <div class="detalhe-item">
                        <label>Total de Leituras:</label>
                        <strong>${totalLeituras}</strong>
                    </div>
                    <div class="detalhe-item">
                        <label>Dias em Treinamento:</label>
                        <strong>${diasTreinamento}</strong>
                    </div>
                </div>
                
                <h5 class="mt-3">Leituras do Período:</h5>
        `;
        
        // Tabela de leituras
        if (leituras.length > 0) {
            html += `
                <div class="table-responsive" style="max-height: 300px; overflow-y: auto;">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>Data</th>
                                <th>Turno</th>
                                <th>Máquina</th>
                                <th>Tipo</th>
                                <th class="text-right">Produção</th>
                                <th class="text-right">Meta</th>
                                <th class="text-right">%</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            
            leituras.forEach(leitura => {
                const percentualClass = leitura.percentual >= 100 ? 'text-success' : 'text-warning';
                const icon = leitura.atingiu_meta ? '<i class="fas fa-check-circle text-success"></i>' : '<i class="fas fa-times-circle text-warning"></i>';
                
                html += `
                    <tr>
                        <td>${leitura.data}</td>
                        <td>${leitura.turno}</td>
                        <td>${leitura.maquina}</td>
                        <td><small>${leitura.tipo_maquina || '-'}</small></td>
                        <td class="text-right">${leitura.producao_metros.toLocaleString('pt-BR', {maximumFractionDigits: 0})}m</td>
                        <td class="text-right">${leitura.meta_metros.toLocaleString('pt-BR', {maximumFractionDigits: 0})}m</td>
                        <td class="text-right ${percentualClass}">
                            ${icon} ${leitura.percentual.toFixed(2)}%
                        </td>
                    </tr>
                `;
            });
            
            html += `
                        </tbody>
                    </table>
                </div>
            `;
            
            // Resumo das leituras
            html += `
                <div class="leituras-resumo mt-3">
                    <div class="resumo-item">
                        <small>Média de Atingimento:</small>
                        <strong class="text-${mediaAtingimentoClassExibicao}">
                            ${mediaAtingimentoValor.toFixed(2)}%
                        </strong>
                    </div>
                </div>
            `;
        } else {
            html += '<p class="text-muted">Nenhuma leitura encontrada para o período.</p>';
        }
        
        html += '<h5 class="mt-4">Metas Conquistadas:</h5>';
        
        // Usar premiações do resumo da API (filtradas) se disponível, senão usar do colaborador
        const premiacoes = resumo.premiacoes || colaborador.premiacoes || [];
        const valorTotal = Number(resumo.valor_total || colaborador.valor_total || 0);
        
        if (premiacoes.length > 0) {
            html += '<div class="metas-detalhadas">';
            premiacoes.forEach(meta => {
                html += `
                    <div class="meta-detalhada">
                        <div class="meta-nome">
                            <i class="fas fa-trophy text-success"></i>
                            <strong>${meta.nome_meta}</strong>
                        </div>
                        <div class="meta-valores">
                            <div class="valor-item">
                                <small>Percentual Mínimo:</small>
                                <span>${meta.percentual_minimo}%</span>
                            </div>
                            <div class="valor-item">
                                <small>Valor Base:</small>
                                <span>R$ ${meta.valor_base.toFixed(2)}</span>
                            </div>
                            <div class="valor-item">
                                <small>Valor Total:</small>
                                <strong class="text-success">R$ ${meta.valor_total.toFixed(2)}</strong>
                            </div>
                        </div>
                    </div>
                `;
            });
            html += '</div>';
            
            html += `
                <div class="total-premiacao">
                    <strong>Total a Receber:</strong>
                    <span class="valor-total">R$ ${valorTotal.toLocaleString('pt-BR', {minimumFractionDigits: 2})}</span>
                </div>
            `;
        } else {
            html += '<p class="text-muted">Nenhuma meta foi conquistada neste período.</p>';
        }
        
        html += '</div>';
        
        modalBody.innerHTML = html;
        
    } catch (error) {
        console.error('Erro ao carregar detalhes:', error);
        modalBody.innerHTML = `
            <div class="detalhes-colaborador">
                <h4>${colaborador.nome}</h4>
                <div class="alert alert-danger">
                    Erro ao carregar leituras detalhadas: ${error.message || 'Erro desconhecido'}
                </div>
            </div>
        `;
    }
}


function fecharModalDetalhes() {
    document.getElementById('modal-detalhes').style.display = 'none';
    modalColaboradorId = null; // Limpar o ID ao fechar o modal
}

function exportarRelatorioPremiacao() {
    const periodo = document.getElementById('periodo-premiacao').value;
    const turno = document.getElementById('filtro-turno').value;
    
    let url = `/api/metas/relatorio-premiacao?periodo=${periodo}&formato=xlsx`;
    
    if (periodo === 'personalizado') {
        const dataInicio = document.getElementById('data-inicio').value;
        const dataFim = document.getElementById('data-fim').value;
        
        if (!dataInicio || !dataFim) {
            showError('Por favor, selecione as datas de início e fim');
            return;
        }
        
        url += `&data_inicio=${dataInicio}&data_fim=${dataFim}`;
    }
    
    if (turno) {
        url += `&turno=${turno}`;
    }
    
    const link = document.createElement('a');
    link.href = url;
    link.download = 'relatorio_premiacoes.xlsx';
    document.body.appendChild(link);
    link.click();
    link.remove();
    showSuccess('Exportação iniciada! O arquivo será baixado em instantes.');
}

function imprimirRelatorio() {
    window.print();
}

// Fechar modal ao clicar fora
window.onclick = function(event) {
    const modal = document.getElementById('modal-detalhes');
    if (event.target === modal) {
        fecharModalDetalhes();
    }
}
