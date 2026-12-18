// ==================== ESTADO GLOBAL ====================

let _todosEPIs = [];
let _tamanhosList = [];

// ==================== INICIALIZAÇÃO ====================

document.addEventListener('DOMContentLoaded', function () {
    document.getElementById('form-cadastro').addEventListener('submit', salvarEPI);
    _renderTamanhoTags();
    carregarEPIs();
});

// ==================== CARREGAMENTO ====================

async function carregarEPIs() {
    const lista = document.getElementById('lista-cadastro');
    lista.innerHTML = '<div class="loading-state"><i class="fas fa-spinner fa-spin"></i> Carregando...</div>';

    try {
        const resp = await fetch('/api/cadastro-epi');
        const json = await resp.json();

        if (!json.success) {
            lista.innerHTML = '<div class="empty-state"><i class="fas fa-exclamation-circle"></i><p>Erro ao carregar EPIs</p></div>';
            return;
        }

        _todosEPIs = json.data || [];
        filtrarLista();
    } catch (err) {
        lista.innerHTML = `<div class="empty-state"><i class="fas fa-exclamation-circle"></i><p>Erro: ${err.message}</p></div>`;
    }
}

// ==================== FILTRO ====================

function filtrarLista() {
    const busca = (document.getElementById('filtro-busca').value || '').toLowerCase().trim();
    const ativoFiltro = document.getElementById('filtro-ativo').value;

    let registros = _todosEPIs;

    if (ativoFiltro === '1') registros = registros.filter(r => r.ativo);
    if (ativoFiltro === '0') registros = registros.filter(r => !r.ativo);
    if (busca) {
        registros = registros.filter(r =>
            r.nome.toLowerCase().includes(busca) ||
            (r.marca || '').toLowerCase().includes(busca) ||
            (r.numero_ca || '').toLowerCase().includes(busca) ||
            (r.codigo_interno || '').toLowerCase().includes(busca)
        );
    }

    renderizarLista(registros, document.getElementById('lista-cadastro'));
}

// ==================== RENDERIZAÇÃO ====================

function renderizarLista(registros, container) {
    if (!registros || registros.length === 0) {
        container.innerHTML = '<div class="empty-state"><i class="fas fa-inbox"></i><p>Nenhum EPI encontrado</p></div>';
        return;
    }

    container.innerHTML = registros.map(r => `
        <div class="epi-card" style="opacity:${r.ativo ? '1' : '0.6'}; border-left-color:${r.ativo ? '#4CAF50' : '#f44336'}">
            <div class="epi-card-header">
                <span class="epi-card-numero"><i class="fas fa-hard-hat"></i> ${esc(r.nome)}</span>
                <div style="display:flex;gap:0.4rem;align-items:center;flex-wrap:wrap;">
                    ${r.numero_ca ? `<span style="font-size:0.78rem;background:#e3f2fd;color:#1565C0;padding:2px 8px;border-radius:12px;border:1px solid #90caf9;">CA: ${esc(r.numero_ca)}</span>` : ''}
                    <span class="epi-status-badge ${r.ativo ? 'status-liberado' : 'status-recusado'}">${r.ativo ? 'Ativo' : 'Inativo'}</span>
                </div>
            </div>
            <div class="epi-card-body">
                ${r.marca ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-industry"></i> Marca</span><span class="epi-field-value">${esc(r.marca)}</span></div>` : ''}
                ${r.modelo ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-cogs"></i> Modelo</span><span class="epi-field-value">${esc(r.modelo)}</span></div>` : ''}
                ${r.tamanho ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-ruler"></i> Tamanho</span><span class="epi-field-value">${esc(r.tamanho)}</span></div>` : ''}
                ${r.ca_validade_fmt ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-calendar-times"></i> Val. CA</span><span class="epi-field-value">${esc(r.ca_validade_fmt)}</span></div>` : ''}
                ${r.codigo_interno ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-id-badge"></i> Cód. Interno</span><span class="epi-field-value">${esc(r.codigo_interno)}</span></div>` : ''}
                ${r.data_aquisicao ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-calendar-alt"></i> Aquisição</span><span class="epi-field-value">${esc(r.data_aquisicao)}</span></div>` : ''}
                ${r.vida_util ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-hourglass-half"></i> Vida útil</span><span class="epi-field-value">${r.vida_util} dias</span></div>` : ''}
                ${r.descricao ? `<div class="epi-field full-width"><span class="epi-field-label"><i class="fas fa-align-left"></i> Descrição</span><span class="epi-field-value">${esc(r.descricao)}</span></div>` : ''}
            </div>
            <div class="epi-card-actions">
                <button class="btn btn-secondary btn-sm" onclick="editarEPI(${r.id})">
                    <i class="fas fa-edit"></i> Editar
                </button>
                <button class="btn btn-sm ${r.ativo ? 'btn-warning' : 'btn-success'}"
                        onclick="toggleAtivo(${r.id}, ${r.ativo})">
                    <i class="fas fa-${r.ativo ? 'ban' : 'check'}"></i>
                    ${r.ativo ? 'Desativar' : 'Ativar'}
                </button>
                <button class="btn btn-danger btn-sm" onclick="excluirEPI(${r.id}, '${esc(r.nome)}')">
                    <i class="fas fa-trash"></i> Excluir
                </button>
            </div>
        </div>
    `).join('');
}

// ==================== SALVAR (CRIAR / EDITAR) ====================

async function salvarEPI(e) {
    e.preventDefault();

    const id = document.getElementById('epi-id-edit').value;
    const dados = {
        nome: document.getElementById('cad-nome').value.trim(),
        marca: document.getElementById('cad-marca').value.trim(),
        modelo: document.getElementById('cad-modelo').value.trim(),
        tamanho: _tamanhosList.join(','),
        numero_ca: document.getElementById('cad-ca').value.trim(),
        ca_validade: document.getElementById('cad-ca-validade').value,
        codigo_interno: document.getElementById('cad-codigo').value.trim(),
        data_aquisicao: document.getElementById('cad-data-aquisicao').value,
        vida_util: document.getElementById('cad-vida-util').value,
        descricao: document.getElementById('cad-descricao').value.trim(),
    };

    if (!dados.nome) {
        showNotification('Informe o nome do EPI.', 'error');
        return;
    }

    const btn = document.getElementById('btn-salvar');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Salvando...';

    try {
        const url = id ? `/api/cadastro-epi/${id}` : '/api/cadastro-epi';
        const method = id ? 'PUT' : 'POST';

        const resp = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dados),
        });
        const json = await resp.json();

        if (json.success) {
            showNotification(json.message || 'EPI salvo com sucesso!', 'success');
            cancelarEdicao();
            carregarEPIs();
        } else {
            showNotification(json.error || 'Erro ao salvar EPI.', 'error');
        }
    } catch (err) {
        showNotification('Erro de comunicação: ' + err.message, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-save"></i> Salvar';
    }
}

// ==================== EDITAR ====================

function editarEPI(id) {
    const epi = _todosEPIs.find(r => r.id === id);
    if (!epi) return;

    document.getElementById('epi-id-edit').value = epi.id;
    document.getElementById('cad-nome').value = epi.nome;
    document.getElementById('cad-marca').value = epi.marca || '';
    document.getElementById('cad-modelo').value = epi.modelo || '';
    _tamanhosList = epi.tamanhos && epi.tamanhos.length ? [...epi.tamanhos] : (epi.tamanho ? [epi.tamanho] : []);
    _renderTamanhoTags();
    document.getElementById('cad-ca').value = epi.numero_ca || '';
    document.getElementById('cad-ca-validade').value = epi.ca_validade || '';
    document.getElementById('cad-codigo').value = epi.codigo_interno || '';
    document.getElementById('cad-data-aquisicao').value = '';
    document.getElementById('cad-vida-util').value = epi.vida_util || '';
    document.getElementById('cad-descricao').value = epi.descricao || '';

    document.getElementById('form-titulo').innerHTML = '<i class="fas fa-edit"></i> Editar EPI';
    document.getElementById('btn-cancelar-edit').style.display = '';
    document.getElementById('btn-salvar').innerHTML = '<i class="fas fa-save"></i> Salvar Alterações';

    document.getElementById('form-cadastro').scrollIntoView({ behavior: 'smooth', block: 'start' });
    document.getElementById('cad-nome').focus();
}

function cancelarEdicao() {
    document.getElementById('epi-id-edit').value = '';
    document.getElementById('form-cadastro').reset();
    document.getElementById('form-titulo').innerHTML = '<i class="fas fa-plus-circle"></i> Novo EPI';
    document.getElementById('btn-cancelar-edit').style.display = 'none';
    document.getElementById('btn-salvar').innerHTML = '<i class="fas fa-save"></i> Salvar';
    _tamanhosList = [];
    _renderTamanhoTags();
}

// ==================== TAG INPUT TAMANHOS ====================

function _renderTamanhoTags() {
    const box = document.getElementById('tamanho-tags-box');
    if (!box) return;
    if (_tamanhosList.length === 0) {
        box.innerHTML = '<span class="tamanho-sem-tamanho">Nenhum tamanho adicionado</span>';
        document.getElementById('cad-tamanho').value = '';
        return;
    }
    box.innerHTML = _tamanhosList.map(t =>
        `<span class="tamanho-tag">${esc(t)}<button type="button" onclick="removerTamanho('${esc(t)}')" title="Remover">&times;</button></span>`
    ).join('');
    document.getElementById('cad-tamanho').value = _tamanhosList.join(',');
}

function adicionarTamanho(val) {
    val = (val || '').trim();
    if (!val || _tamanhosList.includes(val)) return;
    _tamanhosList.push(val);
    _renderTamanhoTags();
}

function adicionarTamanhoCustom() {
    const input = document.getElementById('tamanho-custom-input');
    adicionarTamanho(input.value);
    input.value = '';
    input.focus();
}

function removerTamanho(val) {
    _tamanhosList = _tamanhosList.filter(t => t !== val);
    _renderTamanhoTags();
}

// ==================== TOGGLE ATIVO ====================

async function toggleAtivo(id, ativoAtual) {
    const epi = _todosEPIs.find(r => r.id === id);
    if (!epi) return;
    try {
        const resp = await fetch(`/api/cadastro-epi/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ...epi, ca_validade: epi.ca_validade || '', data_aquisicao: '', ativo: !ativoAtual }),
        });
        const json = await resp.json();
        if (json.success) {
            showNotification(json.message, 'success');
            carregarEPIs();
        } else {
            showNotification(json.error || 'Erro ao atualizar.', 'error');
        }
    } catch (err) {
        showNotification('Erro de comunicação: ' + err.message, 'error');
    }
}

// ==================== EXCLUIR ====================

async function excluirEPI(id, nome) {
    if (!confirm(`Excluir o EPI "${nome}"? Esta ação não pode ser desfeita.`)) return;

    try {
        const resp = await fetch(`/api/cadastro-epi/${id}`, { method: 'DELETE' });
        const json = await resp.json();
        if (json.success) {
            showNotification(json.message, 'success');
            carregarEPIs();
        } else {
            showNotification(json.error || 'Erro ao excluir.', 'error');
        }
    } catch (err) {
        showNotification('Erro de comunicação: ' + err.message, 'error');
    }
}

// ==================== UTILITÁRIOS ====================

function esc(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}
