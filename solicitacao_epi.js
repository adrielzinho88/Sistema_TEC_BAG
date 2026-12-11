// ==================== INICIALIZAÇÃO ====================

document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('form-solicitacao');
    form.addEventListener('submit', enviarSolicitacao);
    carregarCatalogo();
    carregarSolicitacoes();
});

// ==================== CATÁLOGO DE EPIs ====================

let _opcoesEPI = [];

async function carregarCatalogo() {
    try {
        const resp = await fetch('/api/cadastro-epi?ativos=1');
        const json = await resp.json();
        if (!json.success) return;

        _opcoesEPI = json.data || [];

        if (_opcoesEPI.length === 0) {
            showNotification('Nenhum EPI cadastrado. Cadastre EPIs antes de solicitar.', 'warning');
        }

        _preencherSelects();
    } catch (_) {}
}

function _opcoesHtml() {
    if (_opcoesEPI.length === 0) {
        return '<option value="">— Nenhum EPI cadastrado —</option>';
    }
    const placeholder = '<option value="">— Selecione um EPI cadastrado —</option>';
    return placeholder + _opcoesEPI.map(function (e) {
        const label = [e.nome, e.marca ? '(' + e.marca + ')' : ''].filter(Boolean).join(' ');
        return `<option value="${esc(e.nome)}">${esc(label)}</option>`;
    }).join('');
}

function _preencherSelects() {
    document.querySelectorAll('#epi-lista-form .epi-input-item').forEach(function (sel) {
        const val = sel.value;
        sel.innerHTML = _opcoesHtml();
        if (val) sel.value = val;
        if (!sel.dataset.changeListened) {
            sel.addEventListener('change', function () { _onEPIChange(this); });
            sel.dataset.changeListened = '1';
        }
    });
}

// ==================== LISTA DINÂMICA DE EPIS ====================

function _tamanhoSelectHtml(tamanhos) {
    if (!tamanhos || tamanhos.length === 0) return '';
    const opts = tamanhos.map(t => `<option value="${esc(t)}">${esc(t)}</option>`).join('');
    return `<select class="epi-tamanho-item" title="Tamanho">
                <option value="">Tamanho...</option>${opts}
            </select>`;
}

function _onEPIChange(sel) {
    const linha = sel.closest('.epi-linha');
    const nomeEPI = sel.value;
    const epi = _opcoesEPI.find(e => e.nome === nomeEPI);
    const tamanhos = epi ? (epi.tamanhos || []) : [];

    let selectTam = linha.querySelector('.epi-tamanho-item');
    if (tamanhos.length > 0) {
        if (!selectTam) {
            selectTam = document.createElement('select');
            selectTam.className = 'epi-tamanho-item';
            sel.after(selectTam);
        }
        selectTam.innerHTML = `<option value="">Tamanho...</option>` +
            tamanhos.map(t => `<option value="${esc(t)}">${esc(t)}</option>`).join('');
    } else {
        if (selectTam) selectTam.remove();
    }
}

function adicionarLinhaEPI() {
    const container = document.getElementById('epi-lista-form');
    const div = document.createElement('div');
    div.className = 'epi-linha';
    const sel = document.createElement('select');
    sel.className = 'epi-input-item';
    sel.innerHTML = _opcoesHtml();
    sel.addEventListener('change', function () { _onEPIChange(this); });
    const btnRemover = document.createElement('button');
    btnRemover.type = 'button';
    btnRemover.className = 'btn-remover-epi';
    btnRemover.title = 'Remover';
    btnRemover.innerHTML = '<i class="fas fa-times"></i>';
    btnRemover.onclick = function () { removerLinhaEPI(this); };
    div.appendChild(sel);
    div.appendChild(btnRemover);
    container.appendChild(div);
    atualizarBotoesRemover();
    sel.focus();
}

function removerLinhaEPI(btn) {
    btn.closest('.epi-linha').remove();
    atualizarBotoesRemover();
}

function atualizarBotoesRemover() {
    const linhas = document.querySelectorAll('#epi-lista-form .epi-linha');
    linhas.forEach(function (linha) {
        const btn = linha.querySelector('.btn-remover-epi');
        if (btn) btn.style.display = linhas.length > 1 ? '' : 'none';
    });
}

function resetarListaEPI() {
    const container = document.getElementById('epi-lista-form');
    container.innerHTML = '';
    const div = document.createElement('div');
    div.className = 'epi-linha';
    const sel = document.createElement('select');
    sel.className = 'epi-input-item';
    sel.innerHTML = _opcoesHtml();
    sel.addEventListener('change', function () { _onEPIChange(this); });
    const btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'btn-remover-epi'; btn.style.display = 'none';
    btn.title = 'Remover'; btn.innerHTML = '<i class="fas fa-times"></i>';
    btn.onclick = function () { removerLinhaEPI(this); };
    div.appendChild(sel); div.appendChild(btn);
    container.appendChild(div);
}

// ==================== ENVIO DE SOLICITAÇÃO ====================

async function enviarSolicitacao(e) {
    e.preventDefault();

    const page = document.getElementById('solicitacao-epi-page');
    const solicitante = page ? page.dataset.userNome : '';

    const epiLinhas = document.querySelectorAll('#epi-lista-form .epi-linha');
    const epis = Array.from(epiLinhas).map(function (linha) {
        const nome = (linha.querySelector('.epi-input-item')?.value || '').trim();
        const tamanho = (linha.querySelector('.epi-tamanho-item')?.value || '').trim();
        if (!nome) return null;
        return tamanho ? `${nome} (${tamanho})` : nome;
    }).filter(Boolean);

    if (epis.length === 0) {
        showNotification('Informe ao menos um EPI a ser solicitado.', 'error');
        return;
    }

    const dados = {
        solicitante: solicitante,
        colaborador: document.getElementById('colaborador').value.trim(),
        epi_descricao: JSON.stringify(epis),
        setor: document.getElementById('sol-setor').value.trim(),
        observacoes: document.getElementById('sol-observacoes').value.trim(),
    };

    const btn = document.getElementById('btn-solicitar');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Enviando...';

    try {
        const resp = await fetch('/api/epi', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dados),
        });
        const json = await resp.json();

        if (json.success) {
            showNotification(json.message || 'Solicitação criada com sucesso!', 'success');
            document.getElementById('form-solicitacao').reset();
            resetarListaEPI();
            carregarSolicitacoes();
        } else {
            showNotification(json.error || 'Erro ao criar solicitação.', 'error');
        }
    } catch (err) {
        showNotification('Erro de comunicação: ' + err.message, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-paper-plane"></i> Solicitar';
    }
}

// ==================== CARREGAMENTO ====================

async function carregarSolicitacoes() {
    const lista = document.getElementById('lista-solicitacoes');
    lista.innerHTML = '<div class="loading-state"><i class="fas fa-spinner fa-spin"></i> Carregando...</div>';

    try {
        const resp = await fetch('/api/epi');
        const json = await resp.json();

        if (!json.success) {
            lista.innerHTML = '<div class="empty-state"><i class="fas fa-exclamation-circle"></i><p>Erro ao carregar solicitações</p></div>';
            return;
        }

        renderizarLista(json.data, lista);
    } catch (err) {
        lista.innerHTML = `<div class="empty-state"><i class="fas fa-exclamation-circle"></i><p>Erro: ${err.message}</p></div>`;
    }
}

// ==================== RENDERIZAÇÃO ====================

function renderizarLista(registros, container) {
    if (!registros || registros.length === 0) {
        container.innerHTML = '<div class="empty-state"><i class="fas fa-inbox"></i><p>Nenhuma solicitação encontrada</p></div>';
        return;
    }

    container.innerHTML = registros.map(r => {
        const episHtml = (r.epis && r.epis.length > 0)
            ? r.epis.map((e, i) => `<span>${i + 1}. ${esc(e)}</span>`).join('<br>')
            : esc(r.epi_descricao);
        return `
        <div class="epi-card status-${r.status.toLowerCase()}">
            <div class="epi-card-header">
                <span class="epi-card-numero"><i class="fas fa-hashtag"></i> Solicitação #${r.numero}</span>
                <span class="epi-status-badge status-${r.status.toLowerCase()}">${r.status}</span>
            </div>
            <div class="epi-card-body">
                <div class="epi-field full-width">
                    <span class="epi-field-label"><i class="fas fa-hard-hat"></i> EPI</span>
                    <span class="epi-field-value">${episHtml}</span>
                </div>
                <div class="epi-field">
                    <span class="epi-field-label"><i class="fas fa-user"></i> Solicitante</span>
                    <span class="epi-field-value">${esc(r.solicitante)}</span>
                </div>
                ${r.colaborador ? `<div class="epi-field"><span class="epi-field-label"><i class="fas fa-users"></i> Colaborador</span><span class="epi-field-value">${esc(r.colaborador)}</span></div>` : ''}
                <div class="epi-field">
                    <span class="epi-field-label"><i class="fas fa-building"></i> Setor</span>
                    <span class="epi-field-value">${esc(r.setor) || '—'}</span>
                </div>
                <div class="epi-field">
                    <span class="epi-field-label"><i class="fas fa-calendar"></i> Data</span>
                    <span class="epi-field-value">${r.data} ${r.hora_solicitacao}</span>
                </div>
                ${r.observacoes ? `
                <div class="epi-field full-width">
                    <span class="epi-field-label"><i class="fas fa-sticky-note"></i> Observações</span>
                    <span class="epi-field-value">${esc(r.observacoes)}</span>
                </div>` : ''}
                ${r.status === 'Liberado' ? `
                <div class="epi-liberacao-info full-width">
                    <strong><i class="fas fa-check-circle" style="color:#4CAF50"></i> Liberado</strong>
                    por <strong>${esc(r.liberado_por)}</strong> em ${r.data_liberacao} às ${r.hora_liberacao}
                    ${r.observacoes_liberacao ? `<br><em>${esc(r.observacoes_liberacao)}</em>` : ''}
                </div>` : ''}
                ${r.status === 'Recusado' ? `
                <div class="epi-recusa-info full-width">
                    <strong><i class="fas fa-times-circle" style="color:#f44336"></i> Recusado</strong>
                    por <strong>${esc(r.liberado_por)}</strong> em ${r.data_liberacao}
                    ${r.observacoes_liberacao ? `<br><em>Motivo: ${esc(r.observacoes_liberacao)}</em>` : ''}
                </div>` : ''}
            </div>
        </div>`;
    }).join('');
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
