// ==================== ESTADO GLOBAL ====================

let epiIdAtual = null;
let isDrawing = false;
let canvasCtx = {};
let fotoBase64 = null;
let _registrosCache = [];
let _statusCache = null;

// ==================== INICIALIZAÇÃO ====================

document.addEventListener('DOMContentLoaded', function () {
    carregarSolicitacoes();
});

// ==================== CARREGAMENTO ====================

async function carregarSolicitacoes() {
    const lista = document.getElementById('lista-liberacao');
    const status = document.getElementById('filtro-status').value;

    // Re-fetch apenas quando o filtro de status mudou
    if (status !== _statusCache) {
        lista.innerHTML = '<div class="loading-state"><i class="fas fa-spinner fa-spin"></i> Carregando...</div>';
        const url = status ? `/api/epi?status=${encodeURIComponent(status)}` : '/api/epi';
        try {
            const resp = await fetch(url);
            const json = await resp.json();
            if (!json.success) {
                lista.innerHTML = '<div class="empty-state"><i class="fas fa-exclamation-circle"></i><p>Erro ao carregar solicitações</p></div>';
                return;
            }
            _registrosCache = json.data || [];
            _statusCache = status;
        } catch (err) {
            lista.innerHTML = `<div class="empty-state"><i class="fas fa-exclamation-circle"></i><p>Erro: ${err.message}</p></div>`;
            return;
        }
    }

    // Filtro de texto (colaborador e setor) aplicado client-side
    const termColaborador = (document.getElementById('filtro-colaborador')?.value || '').toLowerCase().trim();
    const termSetor = (document.getElementById('filtro-setor')?.value || '').toLowerCase().trim();

    let registros = _registrosCache;
    if (termColaborador) {
        registros = registros.filter(r => (r.colaborador || '').toLowerCase().includes(termColaborador));
    }
    if (termSetor) {
        registros = registros.filter(r => (r.setor || '').toLowerCase().includes(termSetor));
    }

    renderizarLista(registros, lista);
}

// ==================== RENDERIZAÇÃO ====================

function renderizarLista(registros, container) {
    if (!registros || registros.length === 0) {
        container.innerHTML = '<div class="empty-state"><i class="fas fa-inbox"></i><p>Nenhuma solicitação encontrada</p></div>';
        return;
    }

    container.innerHTML = registros.map(r => {
        const isPendente = r.status === 'Pendente';
        const isLiberado = r.status === 'Liberado';
        const acoes = (isPendente || isLiberado) ? `
            ${isPendente ? `
            <button class="btn btn-success btn-sm" onclick="abrirLiberar(${r.id})">
                <i class="fas fa-check"></i> Liberar
            </button>
            <button class="btn btn-danger btn-sm" onclick="abrirRecusar(${r.id})">
                <i class="fas fa-times"></i> Recusar
            </button>` : ''}
            ${isLiberado ? `
            <button class="btn btn-secondary btn-sm" onclick="window.open('/documento-epi/${r.id}','_blank')" title="Visualizar Ordem de Serviço">
                <i class="fas fa-eye"></i> Visualizar OS
            </button>` : ''}
        ` : '';

        return `
        <div class="epi-card status-${r.status.toLowerCase()}">
            <div class="epi-card-header">
                <span class="epi-card-numero"><i class="fas fa-hashtag"></i> Solicitação #${r.numero}</span>
                <span class="epi-status-badge status-${r.status.toLowerCase()}">${r.status}</span>
            </div>
            <div class="epi-card-body">
                <div class="epi-field full-width">
                    <span class="epi-field-label"><i class="fas fa-hard-hat"></i> EPI</span>
                    <span class="epi-field-value">${
                        (r.epis && r.epis.length > 0)
                            ? r.epis.map((e, i) => `<span>${i + 1}. ${esc(e)}</span>`).join('<br>')
                            : esc(r.epi_descricao)
                    }</span>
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
                    ${r.assinatura ? ' <i class="fas fa-signature" title="Assinatura registrada" style="color:#4CAF50;margin-left:0.3rem;"></i>' : ''}
                    ${r.observacoes_liberacao ? `<br><em>${esc(r.observacoes_liberacao)}</em>` : ''}
                </div>` : ''}
                ${r.status === 'Recusado' ? `
                <div class="epi-recusa-info full-width">
                    <strong><i class="fas fa-times-circle" style="color:#f44336"></i> Recusado</strong>
                    por <strong>${esc(r.liberado_por)}</strong> em ${r.data_liberacao}
                    ${r.observacoes_liberacao ? `<br><em>Motivo: ${esc(r.observacoes_liberacao)}</em>` : ''}
                </div>` : ''}
            </div>
            ${acoes ? `<div class="epi-card-actions">${acoes}</div>` : ''}
        </div>`;
    }).join('');
}

// ==================== MODAL LIBERAR ====================

function abrirLiberar(id) {
    epiIdAtual = id;

    // Limpar campos
    document.getElementById('liberar-obs').value = '';
    const termoCheckbox = document.getElementById('termo-concordo');
    if (termoCheckbox) {
        termoCheckbox.checked = false;
        termoCheckbox.disabled = true;
    }
    limparCanvas('canvas-liberar', 'canvas-box-liberar', 'placeholder-liberar');
    removerFoto();

    // Preencher info no modal (buscar do DOM já carregado)
    const card = encontrarCardPorId(id);
    if (card) {
        const epi = card.querySelector('.epi-field-value')?.textContent || '';
        document.getElementById('liberar-info').innerHTML = `
            <strong>EPI:</strong> ${esc(epi)}<br>
            <strong>Solicitação:</strong> #${id}
        `;
    }

    const termoLink = document.getElementById('termo-os-link');
    const termoPreview = document.getElementById('termo-preview-container');
    if (termoLink) {
        termoLink.href = 'javascript:void(0)';
        termoLink.dataset.previewUrl = `/documento-epi/${id}?preview=1`;
    }
    if (termoPreview) {
        termoPreview.classList.add('hidden');
    }

    document.getElementById('modal-liberar').classList.add('ativo');
    setTimeout(() => setupCanvas('canvas-liberar', 'canvas-box-liberar', 'placeholder-liberar'), 50);
}

function abrirTermoPreview(event) {
    event.preventDefault();
    const termoLink = document.getElementById('termo-os-link');
    const termoCheckbox = document.getElementById('termo-concordo');
    const termoPreview = document.getElementById('termo-preview-container');
    const termoPreviewBody = document.querySelector('#termo-preview-container .termo-preview-body');

    if (!termoLink || !termoPreview || !termoPreviewBody) {
        return;
    }

    const url = termoLink.dataset.previewUrl || termoLink.href;
    termoPreviewBody.innerHTML = '<div class="termo-preview-loading">Carregando termo...</div>';
    termoPreview.classList.remove('hidden');

    fetch(url, { credentials: 'same-origin' })
        .then(resp => {
            if (!resp.ok) throw new Error('Erro ao carregar o termo.');
            return resp.text();
        })
        .then(html => {
            const parser = new DOMParser();
            const doc = parser.parseFromString(html, 'text/html');
            const osPage = doc.querySelector('.os-page');
            if (!osPage) {
                termoPreviewBody.innerHTML = '<div class="termo-preview-error">Conteúdo do termo não encontrado.</div>';
                return;
            }
            termoPreviewBody.innerHTML = '';
            const fragment = document.createElement('div');
            fragment.className = 'modal-os-page';
            fragment.innerHTML = osPage.innerHTML;
            termoPreviewBody.appendChild(fragment);
            if (termoCheckbox) {
                termoCheckbox.disabled = false;
            }
        })
        .catch(err => {
            termoPreviewBody.innerHTML = `<div class="termo-preview-error">${err.message}</div>`;
        });
}

async function confirmarLiberar() {
    const termoConcordo = document.getElementById('termo-concordo');
    const termoLabel = document.querySelector('.termo-checkbox-group label');

    if (!termoConcordo?.checked) {
        showNotification('Você deve concordar com os termos e medidas descritos na Ordem de Serviço.', 'error');
        if (termoLabel) {
            termoLabel.style.color = '#f44336';
            setTimeout(() => { termoLabel.style.color = ''; }, 2000);
        }
        return;
    }

    const canvas = document.getElementById('canvas-liberar');
    const canvasBox = document.getElementById('canvas-box-liberar');

    if (!canvasPreenchido(canvas)) {
        showNotification('A assinatura é obrigatória para liberar.', 'error');
        canvasBox.style.borderColor = '#f44336';
        setTimeout(() => { canvasBox.style.borderColor = ''; }, 2000);
        return;
    }

    if (!fotoPreenchida()) {
        const fotoBox = document.getElementById('foto-preview-box');
        showNotification('A foto é obrigatória para liberar.', 'error');
        if (fotoBox) {
            fotoBox.style.borderColor = '#f44336';
            setTimeout(() => { fotoBox.style.borderColor = ''; }, 2000);
        }
        return;
    }

    const assinatura = canvas.toDataURL('image/png');
    const obs = document.getElementById('liberar-obs').value.trim();

    const btn = document.getElementById('btn-confirmar-liberar');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Liberando...';

    try {
        const resp = await fetch(`/api/epi/${epiIdAtual}/liberar`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ assinatura, observacoes_liberacao: obs, foto: fotoBase64 }),
        });
        const json = await resp.json();

        if (json.success) {
            fecharModal('modal-liberar');
            showNotification(json.message || 'EPI liberado com sucesso!', 'success');
            _statusCache = null;
            carregarSolicitacoes();
        } else {
            showNotification(json.error || 'Erro ao liberar.', 'error');
        }
    } catch (err) {
        showNotification('Erro de comunicação: ' + err.message, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-check"></i> Confirmar Liberação';
    }
}

// ==================== MODAL RECUSAR ====================

function abrirRecusar(id) {
    epiIdAtual = id;
    document.getElementById('recusar-obs').value = '';

    const card = encontrarCardPorId(id);
    if (card) {
        const epi = card.querySelector('.epi-field-value')?.textContent || '';
        document.getElementById('recusar-info').innerHTML = `
            <strong>EPI:</strong> ${esc(epi)}<br>
            <strong>Solicitação:</strong> #${id}
        `;
    }

    document.getElementById('modal-recusar').classList.add('ativo');
}

async function confirmarRecusar() {
    const obs = document.getElementById('recusar-obs').value.trim();
    if (!obs) {
        showNotification('Informe o motivo da recusa.', 'error');
        return;
    }

    const btn = document.getElementById('btn-confirmar-recusar');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Recusando...';

    try {
        const resp = await fetch(`/api/epi/${epiIdAtual}/recusar`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ observacoes_liberacao: obs }),
        });
        const json = await resp.json();

        if (json.success) {
            fecharModal('modal-recusar');
            showNotification(json.message || 'Solicitação recusada.', 'success');
            _statusCache = null;
            carregarSolicitacoes();
        } else {
            showNotification(json.error || 'Erro ao recusar.', 'error');
        }
    } catch (err) {
        showNotification('Erro de comunicação: ' + err.message, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-times-circle"></i> Confirmar Recusa';
    }
}

// ==================== FOTO ====================

function carregarFoto(input) {
    const file = input.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = function (e) {
        fotoBase64 = e.target.result;
        const preview = document.getElementById('foto-preview');
        const placeholder = document.getElementById('foto-placeholder');
        const box = document.getElementById('foto-preview-box');
        const btnRemover = document.getElementById('btn-remover-foto');

        preview.src = fotoBase64;
        preview.style.display = 'block';
        placeholder.style.display = 'none';
        box.classList.add('tem-foto');
        if (btnRemover) btnRemover.style.display = '';
    };
    reader.readAsDataURL(file);
}

function removerFoto() {
    fotoBase64 = null;
    const input = document.getElementById('foto-input');
    const preview = document.getElementById('foto-preview');
    const placeholder = document.getElementById('foto-placeholder');
    const box = document.getElementById('foto-preview-box');
    const btnRemover = document.getElementById('btn-remover-foto');

    if (input) input.value = '';
    if (preview) { preview.src = ''; preview.style.display = 'none'; }
    if (placeholder) placeholder.style.display = '';
    if (box) box.classList.remove('tem-foto');
    if (btnRemover) btnRemover.style.display = 'none';
}

function fotoPreenchida() {
    return !!fotoBase64;
}

// ==================== CANVAS ASSINATURA ====================

function setupCanvas(canvasId, boxId, placeholderId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    // Ajustar tamanho ao container
    const box = document.getElementById(boxId);
    if (box) {
        canvas.width = box.clientWidth || 480;
    }
    canvas.height = 140;

    const ctx = canvas.getContext('2d');
    ctx.lineWidth = 2.5;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.strokeStyle = '#1a1a2e';
    canvasCtx[canvasId] = ctx;

    // Remover listeners anteriores clonando o elemento
    const novoCanvas = canvas.cloneNode(true);
    canvas.parentNode.replaceChild(novoCanvas, canvas);
    const c = document.getElementById(canvasId);
    const newCtx = c.getContext('2d');
    newCtx.lineWidth = 2.5;
    newCtx.lineCap = 'round';
    newCtx.lineJoin = 'round';
    newCtx.strokeStyle = '#1a1a2e';
    canvasCtx[canvasId] = newCtx;

    const placeholder = document.getElementById(placeholderId);

    function esconderPlaceholder() {
        if (placeholder) placeholder.style.display = 'none';
        const box = document.getElementById(boxId);
        if (box) box.classList.add('preenchido');
    }

    // Mouse
    c.addEventListener('mousedown', (e) => {
        isDrawing = true;
        const r = c.getBoundingClientRect();
        const scaleX = c.width / r.width;
        const scaleY = c.height / r.height;
        newCtx.beginPath();
        newCtx.moveTo((e.clientX - r.left) * scaleX, (e.clientY - r.top) * scaleY);
        esconderPlaceholder();
    });

    c.addEventListener('mousemove', (e) => {
        if (!isDrawing) return;
        const r = c.getBoundingClientRect();
        const scaleX = c.width / r.width;
        const scaleY = c.height / r.height;
        newCtx.lineTo((e.clientX - r.left) * scaleX, (e.clientY - r.top) * scaleY);
        newCtx.stroke();
    });

    c.addEventListener('mouseup', () => { isDrawing = false; });
    c.addEventListener('mouseleave', () => { isDrawing = false; });

    // Touch
    c.addEventListener('touchstart', (e) => {
        e.preventDefault();
        isDrawing = true;
        const r = c.getBoundingClientRect();
        const scaleX = c.width / r.width;
        const scaleY = c.height / r.height;
        const t = e.touches[0];
        newCtx.beginPath();
        newCtx.moveTo((t.clientX - r.left) * scaleX, (t.clientY - r.top) * scaleY);
        esconderPlaceholder();
    }, { passive: false });

    c.addEventListener('touchmove', (e) => {
        e.preventDefault();
        if (!isDrawing) return;
        const r = c.getBoundingClientRect();
        const scaleX = c.width / r.width;
        const scaleY = c.height / r.height;
        const t = e.touches[0];
        newCtx.lineTo((t.clientX - r.left) * scaleX, (t.clientY - r.top) * scaleY);
        newCtx.stroke();
    }, { passive: false });

    c.addEventListener('touchend', (e) => {
        e.preventDefault();
        isDrawing = false;
    }, { passive: false });
}

function limparCanvas(canvasId, boxId, placeholderId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const box = document.getElementById(boxId);
    if (box) box.classList.remove('preenchido');

    const placeholder = document.getElementById(placeholderId);
    if (placeholder) placeholder.style.display = '';
}

function canvasPreenchido(canvas) {
    if (!canvas) return false;
    const ctx = canvas.getContext('2d');
    const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    for (let i = 3; i < data.length; i += 4) {
        if (data[i] > 0) return true;
    }
    return false;
}

// ==================== UTILITÁRIOS ====================

function fecharModal(id) {
    document.getElementById(id).classList.remove('ativo');
    epiIdAtual = null;
}

function encontrarCardPorId(id) {
    // Percorre os cards e encontra pelo botão que referencia o id
    const botoes = document.querySelectorAll(`[onclick="abrirLiberar(${id})"], [onclick="abrirRecusar(${id})"]`);
    if (botoes.length > 0) return botoes[0].closest('.epi-card');
    return null;
}

function esc(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}
