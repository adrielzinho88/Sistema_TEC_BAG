// JavaScript para gerenciamento de metas de premiação
let metasData = [];
let editingMetaId = null;
let tiposTecidosList = [];

document.addEventListener('DOMContentLoaded', function() {
    initializeMetas();
});

function initializeMetas() {
    console.log('Inicializando página de metas...');
    
    setupEventListeners();
    loadTiposTecidosAtivos();
    loadMetas();
    loadRankingPremiacao();
    
    console.log('Página de metas inicializada!');
}

async function loadTiposTecidosAtivos() {
    try {
        const response = await apiRequest('/tipos-tecidos/ativos');
        const tipos = response && response.data ? response.data : [];
        tiposTecidosList = tipos;
        preencherTiposTecidosSelect();
    } catch (error) {
        console.error('Erro ao carregar tipos de tecidos:', error);
        tiposTecidosList = [];
        preencherTiposTecidosSelect();
    }
}

function preencherTiposTecidosSelect() {
    const select = document.getElementById('meta-tipo-tecido');
    if (!select) return;

    const valorAtual = select.value;
    select.innerHTML = '<option value="">Todos os tipos</option>';

    tiposTecidosList.forEach((tipo) => {
        if (!tipo || !tipo.nome) return;
        const option = document.createElement('option');
        option.value = tipo.nome;
        option.textContent = tipo.nome;
        select.appendChild(option);
    });

    if (valorAtual) {
        select.value = valorAtual;
    }
}

function setupEventListeners() {
    // Botões de ação
    const btnNovaMeta = document.getElementById('btn-nova-meta');
    const btnCancelarMeta = document.getElementById('btn-cancelar-meta');
    const btnCancelarForm = document.getElementById('btn-cancelar-form');
    const metaForm = document.getElementById('meta-form');
    
    if (btnNovaMeta) {
        btnNovaMeta.addEventListener('click', showMetaForm);
    }
    
    if (btnCancelarMeta) {
        btnCancelarMeta.addEventListener('click', hideMetaForm);
    }
    
    if (btnCancelarForm) {
        btnCancelarForm.addEventListener('click', hideMetaForm);
    }
    
    if (metaForm) {
        metaForm.addEventListener('submit', handleMetaSubmit);
    }
    
    // Filtros
    const filtroTipo = document.getElementById('filtro-tipo-meta');
    const filtroStatus = document.getElementById('filtro-status-meta');
    const filtroRanking = document.getElementById('filtro-ranking-tipo');
    
    if (filtroTipo) {
        filtroTipo.addEventListener('change', applyFilters);
    }
    
    if (filtroStatus) {
        filtroStatus.addEventListener('change', applyFilters);
    }
    
    if (filtroRanking) {
        filtroRanking.addEventListener('change', loadRankingPremiacao);
    }
}

function showMetaForm(meta = null) {
    const container = document.getElementById('form-meta-container');
    const formTitle = document.getElementById('form-title');
    const form = document.getElementById('meta-form');
    
    if (meta) {
        // Modo edição
        editingMetaId = meta.id;
        formTitle.innerHTML = '<i class=\"fas fa-edit\"></i> Editar Meta de Premiação';
        
        document.getElementById('meta-id').value = meta.id || '';
        document.getElementById('meta-nome').value = meta.nome || '';
        document.getElementById('meta-tipo').value = meta.tipo || '';
        
        // Marcar turnos selecionados
        document.querySelectorAll('.turno-checkbox').forEach(checkbox => {
            checkbox.checked = false;
        });
        if (meta.turno) {
            const turnos = meta.turno.split(',').map(t => t.trim());
            turnos.forEach(turno => {
                const checkbox = document.querySelector(`.turno-checkbox[value="${turno}"]`);
                if (checkbox) checkbox.checked = true;
            });
        }
        
        document.getElementById('meta-tipo-tecido').value = meta.tipo_tecido || '';
        
        // Marcar gramaturas selecionadas
        document.querySelectorAll('.gramatura-checkbox').forEach(checkbox => {
            checkbox.checked = false;
        });
        if (meta.gramatura) {
            const parseGramaturas = (raw) => {
                return raw
                    .toString()
                    .split(',')
                    .map(g => g.trim())
                    .filter(Boolean)
                    .map(g => Number.parseFloat(g.replace(',', '.')))
                    .filter(n => !Number.isNaN(n));
            };

            const gramaturas = parseGramaturas(meta.gramatura);
            const isMatch = (a, b) => Math.abs(a - b) <= 0.001;

            document.querySelectorAll('.gramatura-checkbox').forEach(checkbox => {
                const valor = Number.parseFloat(checkbox.value);
                checkbox.checked = gramaturas.some(g => isMatch(g, valor));
            });
        }
        
        document.getElementById('meta-metros').value = meta.meta_metros || '';
        document.getElementById('meta-percentual-minimo').value = meta.percentual_minimo || 100;
        document.getElementById('meta-percentual-maximo').value = meta.percentual_maximo || '';
        document.getElementById('meta-valor-premio').value = meta.valor_premio || '';
        document.getElementById('meta-valor-por-percentual').value = meta.valor_por_percentual || '';
        document.getElementById('meta-periodo').value = meta.periodo_avaliacao || '';
        document.getElementById('meta-status').value = (meta.ativo !== undefined ? meta.ativo : true).toString();
        document.getElementById('meta-descricao').value = meta.descricao || '';
    } else {
        // Modo criação
        editingMetaId = null;
        formTitle.innerHTML = '<i class=\"fas fa-plus-circle\"></i> Cadastrar Meta de Premiação';
        form.reset();
    }
    
    container.style.display = 'block';
    container.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function hideMetaForm() {
    const container = document.getElementById('form-meta-container');
    const form = document.getElementById('meta-form');
    
    container.style.display = 'none';
    form.reset();
    editingMetaId = null;
}

async function handleMetaSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    
    // Coletar turnos selecionados
    const turnosSelecionados = Array.from(document.querySelectorAll('.turno-checkbox:checked'))
        .map(cb => cb.value);
    
    // Coletar gramaturas selecionadas
    const gramaturasSelecionadas = Array.from(document.querySelectorAll('.gramatura-checkbox:checked'))
        .map(cb => cb.value);

    
    const data = {
        setor: (window.PAGE_SETOR || '').trim(),
        nome: formData.get('nome'),
        tipo: formData.get('tipo'),
        percentual_minimo: parseFloat(formData.get('percentual_minimo')),
        valor_premio: parseFloat(formData.get('valor_premio')),
        periodo_avaliacao: formData.get('periodo_avaliacao'),
        turno: turnosSelecionados.length > 0 ? turnosSelecionados.join(',') : null,
        tipo_tecido: formData.get('tipo_tecido') || null,
        gramatura: gramaturasSelecionadas.length > 0 ? gramaturasSelecionadas.join(',') : null,
        meta_metros: formData.get('meta_metros') ? parseFloat(formData.get('meta_metros')) : null,
        valor_por_percentual: formData.get('valor_por_percentual') ? parseFloat(formData.get('valor_por_percentual')) : null,
        percentual_maximo: formData.get('percentual_maximo') ? parseFloat(formData.get('percentual_maximo')) : null,
        ativo: formData.get('ativo') === 'true',
        descricao: formData.get('descricao'),
        observacoes: formData.get('observacoes')
    };
    
    console.log('Enviando meta:', data);
    
    try {
        let response;
        
        if (editingMetaId) {
            response = await apiRequest(`/metas/${editingMetaId}`, {
                method: 'PUT',
                body: JSON.stringify(data)
            });
        } else {
            response = await apiRequest('/metas', {
                method: 'POST',
                body: JSON.stringify(data)
            });
        }
        
        if (response.success) {
            showSuccess(editingMetaId ? 'Meta atualizada!' : 'Meta cadastrada!');
            hideMetaForm();
            loadMetas();
        } else {
            throw new Error(response.error || 'Erro ao salvar meta');
        }
        
    } catch (error) {
        console.error('Erro ao salvar meta:', error);
        showError(error.message);
    }
}

async function loadMetas() {
    console.log('Carregando metas...');
    
    try {
        const setor = (window.PAGE_SETOR || '').trim();
        const response = await apiRequest(setor ? `/metas?setor=${encodeURIComponent(setor)}` : '/metas');
        const metas = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        metasData = metas;
        displayMetas(metas);
        console.log('Metas carregadas:', metas.length);
    } catch (error) {
        console.error('Erro ao carregar metas:', error);
        displayMetas([]);
    }
}

function applyFilters() {
    const filtroTipo = document.getElementById('filtro-tipo-meta').value;
    const filtroStatus = document.getElementById('filtro-status-meta').value;
    
    let metasFiltradas = metasData;
    
    if (filtroTipo) {
        metasFiltradas = metasFiltradas.filter(m => m.tipo === filtroTipo);
    }
    
    if (filtroStatus) {
        const ativo = filtroStatus === 'true';
        metasFiltradas = metasFiltradas.filter(m => m.ativo === ativo);
    }
    
    displayMetas(metasFiltradas);
}

function displayMetas(metas) {
    const container = document.getElementById('metas-list');
    if (!container) return;
    
    if (metas.length === 0) {
        container.innerHTML = `
            <div class=\"empty-state\">
                <i class=\"fas fa-bullseye\"></i>
                <h3>Nenhuma meta cadastrada</h3>
                <p>Clique em \"Nova Meta\" para começar</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = metas.map(meta => `
        <div class=\"record-item ${meta.ativo ? '' : 'inactive'}\">
            <div class=\"record-header\">
                <div class=\"record-title\">
                    <i class=\"fas fa-trophy\"></i>
                    <span>${meta.nome}</span>
                    <span class=\"badge ${meta.ativo ? 'badge-success' : 'badge-danger'}\">
                        ${meta.ativo ? 'Ativa' : 'Inativa'}
                    </span>
                    <span class=\"badge badge-info\">${getTipoLabel(meta.tipo)}</span>
                </div>
                <div class=\"record-actions\">
                    <button class=\"btn btn-icon\" onclick=\"editMeta(${meta.id})\" title=\"Editar\">
                        <i class=\"fas fa-edit\"></i>
                    </button>
                    <button class=\"btn btn-icon btn-danger\" onclick=\"deleteMeta(${meta.id})\" title=\"Excluir\">
                        <i class=\"fas fa-trash\"></i>
                    </button>
                </div>
            </div>
            <div class=\"record-content\">
                <div class="record-data">
                    ${meta.turno ? `<div class="data-item">
                        <span class="data-label">Turno(s):</span>
                        <span class="data-value">${meta.turno.split(',').join(', ')}</span>
                    </div>` : ''}
                    ${meta.tipo_tecido ? `<div class="data-item">
                        <span class="data-label">Tipo de Tecido:</span>
                        <span class="data-value">${meta.tipo_tecido}</span>
                    </div>` : ''}
                    ${meta.gramatura ? `<div class="data-item">
                        <span class="data-label">Gramatura(s):</span>
                        <span class="data-value">${meta.gramatura.toString().split(',').join(', ')}</span>
                    </div>` : ''}
                    ${meta.meta_metros ? `<div class="data-item">
                        <span class="data-label">Meta Específica:</span>
                        <span class="data-value">${meta.meta_metros.toLocaleString('pt-BR')} metros</span>
                    </div>` : ''}
                    <div class="data-item">
                        <span class="data-label">Período:</span>
                        <span class="data-value">${getPeriodoLabel(meta.periodo_avaliacao)}</span>
                    </div>
                    ${meta.percentual_minimo ? `<div class="data-item">
                        <span class="data-label">Percentual Mínimo:</span>
                        <span class="data-value">${meta.percentual_minimo}%</span>
                    </div>` : ''}
                    ${meta.percentual_maximo ? `<div class="data-item">
                        <span class="data-label">Percentual Máximo:</span>
                        <span class="data-value">${meta.percentual_maximo}%</span>
                    </div>` : ''}
                    ${meta.metros && meta.metros.minimos ? `<div class="data-item">
                        <span class="data-label">Metros Mínimos:</span>
                        <span class="data-value">${meta.metros.minimos.toLocaleString('pt-BR')} metros</span>
                    </div>` : ''}
                    ${meta.valor_premio ? `<div class="data-item">
                        <span class="data-label">Valor do Prêmio Base:</span>
                        <span class="data-value success">R$ ${meta.valor_premio.toFixed(2)}</span>
                    </div >` : ''}
                    ${meta.valor_por_percentual ? `<div class="data-item">
                        <span class="data-label">Premiação Progressiva:</span>
                        <span class="data-value success">+R$ ${meta.valor_por_percentual.toFixed(2)} por 1%</span>
                    </div>` : ''}
                </div>
                ${meta.descricao ? `<div class=\"record-notes\"><strong>Descrição:</strong> ${meta.descricao}</div>` : ''}
            </div>
        </div>
    `).join('');
}

function getTipoLabel(tipo) {
    const labels = {
        'INDIVIDUAL': 'Individual',
        'EQUIPE': 'Equipe',
        'MAQUINA': 'Máquina'
    };
    return labels[tipo] || tipo;
}

function getPeriodoLabel(periodo) {
    const labels = {
        'DIARIO': 'Diário',
        'SEMANAL': 'Semanal',
        'MENSAL': 'Mensal'
    };
    return labels[periodo] || periodo;
}

function editMeta(id) {
    const meta = metasData.find(m => m.id === id);
    if (meta) {
        showMetaForm(meta);
    }
}

async function deleteMeta(id) {
    if (!confirm('Tem certeza que deseja excluir esta meta?')) {
        return;
    }
    
    try {
        const response = await apiRequest(`/metas/${id}`, {
            method: 'DELETE'
        });
        
        if (response.success) {
            showSuccess('Meta excluída!');
            loadMetas();
        } else {
            throw new Error(response.error || 'Erro ao excluir meta');
        }
        
    } catch (error) {
        console.error('Erro ao excluir meta:', error);
        showError(error.message);
    }
}

async function loadRankingPremiacao() {
    console.log('Carregando ranking...');
    
    const tipo = document.getElementById('filtro-ranking-tipo')?.value || 'INDIVIDUAL';
    const container = document.getElementById('ranking-premiacao');
    
    if (!container) return;
    
    try {
        const setor = (window.PAGE_SETOR || '').trim();
        const setorQuery = setor ? `&setor=${encodeURIComponent(setor)}` : '';
        const response = await apiRequest(`/metas/ranking?tipo=${tipo}${setorQuery}`);
        const ranking = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        
        if (ranking.length === 0) {
            container.innerHTML = `
                <div class=\"empty-state\">
                    <i class=\"fas fa-chart-bar\"></i>
                    <h3>Sem dados</h3>
                    <p>Ainda não há leituras suficientes</p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = `
            <table class=\"data-table\">
                <thead>
                    <tr>
                        <th>Posição</th>
                        <th>${tipo === 'INDIVIDUAL' ? 'Operador' : tipo === 'EQUIPE' ? 'Turno' : 'Máquina'}</th>
                        <th>Produção (m)</th>
                        <th>Meta (m)</th>
                        <th>Atingimento</th>
                        <th>Premiações</th>
                    </tr>
                </thead>
                <tbody>
                    ${ranking.map((item, index) => `
                        <tr class=\"${index < 3 ? 'highlight' : ''}\">
                            <td>
                                <strong>${index + 1}º</strong>
                                ${index === 0 ? '<i class=\"fas fa-trophy\" style=\"color: gold;\"></i>' : ''}
                                ${index === 1 ? '<i class=\"fas fa-trophy\" style=\"color: silver;\"></i>' : ''}
                                ${index === 2 ? '<i class=\"fas fa-trophy\" style=\"color: #cd7f32;\"></i>' : ''}
                            </td>
                            <td>${item.nome}</td>
                            <td>${(item.producao_total || 0).toLocaleString('pt-BR')}</td>
                            <td>${(item.meta_total || 0).toLocaleString('pt-BR')}</td>
                            <td>
                                <span class=\"badge ${item.percentual >= 100 ? 'badge-success' : item.percentual >= 80 ? 'badge-warning' : 'badge-danger'}\">
                                    ${item.percentual.toFixed(2)}%
                                </span>
                            </td>
                            <td>
                                ${item.premiacoes && item.premiacoes.length > 0 
                                    ? item.premiacoes.map(p => `<span class=\"badge badge-info\">${p.nome_meta}</span>`).join(' ')
                                    : '<span class=\"text-muted\">-</span>'
                                }
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        
        console.log('Ranking carregado:', ranking.length);
        
    } catch (error) {
        console.error('Erro ao carregar ranking:', error);
        container.innerHTML = `
            <div class=\"empty-state\">
                <i class=\"fas fa-exclamation-triangle\"></i>
                <h3>Erro ao carregar ranking</h3>
                <p>${error.message}</p>
            </div>
        `;
    }
}
