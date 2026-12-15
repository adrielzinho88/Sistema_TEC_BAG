// ==================== UTILITÁRIOS ====================

function getDataHoje() {
    const hoje = new Date();
    const ano = hoje.getFullYear();
    const mes = String(hoje.getMonth() + 1).padStart(2, '0');
    const dia = String(hoje.getDate()).padStart(2, '0');
    return `${ano}-${mes}-${dia}`;
}

// ==================== CANVAS ====================

const _cs = {};
const _ci = new Set(); // canvases que já tiveram listeners attachados

function inicializarCanvas(id) {
    const c = document.getElementById(id); if (!c) return;

    // Redimensionar sempre que chamado (garante width correto quando modal está visível)
    const w = c.offsetWidth;
    if (w > 0) c.width = w;
    else if (!_ci.has(id)) c.width = 800; // primeira init com modal oculto

    const ctx = c.getContext('2d');
    ctx.strokeStyle = '#1a365d'; ctx.lineWidth = 1.5; ctx.lineCap = 'round'; ctx.lineJoin = 'round';

    // Listeners apenas na primeira vez para não duplicar
    if (_ci.has(id)) return;
    _ci.add(id);

    const s = { on: false, lx: 0, ly: 0, pts: [] }; _cs[id] = s;
    const pos = e => { const r = c.getBoundingClientRect(), sx = c.width/r.width, sy = c.height/r.height;
        return e.touches ? {x:(e.touches[0].clientX-r.left)*sx,y:(e.touches[0].clientY-r.top)*sy}
                         : {x:(e.clientX-r.left)*sx,y:(e.clientY-r.top)*sy}; };
    const start = e => {
        e.preventDefault(); const p = pos(e);
        s.on = true; s.pts = [p]; s.lx = p.x; s.ly = p.y;
        ctx.beginPath(); ctx.arc(p.x, p.y, ctx.lineWidth / 2, 0, Math.PI * 2);
        ctx.fillStyle = '#1a365d'; ctx.fill();
    };
    const draw = e => {
        if (!s.on) return; e.preventDefault(); const p = pos(e);
        s.pts.push(p);
        if (s.pts.length >= 5) {
            const len = s.pts.length;
            const mx = (s.pts[len - 2].x + p.x) / 2, my = (s.pts[len - 2].y + p.y) / 2;
            ctx.beginPath(); ctx.moveTo(s.lx, s.ly);
            ctx.quadraticCurveTo(s.pts[len - 2].x, s.pts[len - 2].y, mx, my);
            ctx.stroke(); s.lx = mx; s.ly = my;
        } else {
            ctx.beginPath(); ctx.moveTo(s.lx, s.ly); ctx.lineTo(p.x, p.y); ctx.stroke();
            s.lx = p.x; s.ly = p.y;
        }
    };
    const stop = () => { s.on = false; s.pts = []; };
    c.addEventListener('mousedown', start); c.addEventListener('mousemove', draw);
    c.addEventListener('mouseup', stop);    c.addEventListener('mouseleave', stop);
    c.addEventListener('touchstart', start, {passive:false}); c.addEventListener('touchmove', draw, {passive:false});
    c.addEventListener('touchend', stop);
}

function limparCanvas(id) {
    const c = document.getElementById(id);
    if (c) c.getContext('2d').clearRect(0, 0, c.width, c.height);
}

function getCanvasData(id) {
    const c = document.getElementById(id); if (!c) return '';
    const px = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    return [...px].some((v, i) => i % 4 === 3 && v > 0) ? c.toDataURL('image/png') : '';
}

function carregarAssinatura(id, url) {
    if (!url) return;
    const c = document.getElementById(id); if (!c) return;
    const img = new Image();
    img.onload = () => c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
    img.src = url;
}

function inicializarTodosCanvas() {
    document.querySelectorAll('canvas[data-assinatura]').forEach(c => inicializarCanvas(c.id));
}

function limparTodosCanvas() {
    document.querySelectorAll('canvas[data-assinatura]').forEach(c => limparCanvas(c.id));
}

// ==================== INICIALIZAÇÃO ====================

document.addEventListener('DOMContentLoaded', function () {
    document.getElementById('ata-data').value = getDataHoje();
    inicializarTodosCanvas();
    carregarAtas();
});

// ==================== CARREGAMENTO ====================

async function carregarAtas() {
    try {
        const periodo = document.getElementById('filtro-periodo-ata').value;
        const turno = document.getElementById('filtro-turno-ata').value;
        const busca = document.getElementById('filtro-busca-ata').value;

        const params = new URLSearchParams();
        if (periodo) params.append('periodo', periodo);
        if (turno) params.append('turno', turno);
        if (busca) params.append('busca', busca);

        const response = await fetch(`/api/atas-seguranca?${params.toString()}`);
        const result = await response.json();

        if (result.success) {
            renderizarAtas(result.data);
        } else {
            mostrarErro('Erro ao carregar atas');
        }
    } catch (error) {
        mostrarErro('Erro ao conectar com o servidor');
    }
}

// ==================== RENDERIZAÇÃO ====================

function renderizarAtas(atasList) {
    const container = document.getElementById('lista-atas-content');

    if (atasList.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-shield-alt"></i>
                <p>Nenhuma ata encontrada</p>
            </div>`;
        return;
    }

    container.innerHTML = atasList.map(ata => `
        <div class="ata-item">
            <div class="ata-item-header">
                <div>
                    <div class="ata-numero">Data: ${formatarData(ata.data)} - Turno ${ata.turno}</div>
                    <div class="ata-data">Responsável: ${ata.responsavel}</div>
                </div>
            </div>
            <div class="ata-content">
                ${ata.extrusao ? `
                <div class="ata-field">
                    <strong>Extrusão:</strong> ${ata.extrusao.substring(0, 100)}${ata.extrusao.length > 100 ? '...' : ''}
                </div>` : ''}
                ${ata.tecelagem_leve ? `
                <div class="ata-field">
                    <strong>Tecelagem Leve:</strong> ${ata.tecelagem_leve.substring(0, 100)}${ata.tecelagem_leve.length > 100 ? '...' : ''}
                </div>` : ''}
                ${ata.tecelagem_bag ? `
                <div class="ata-field">
                    <strong>Tecelagem Bag:</strong> ${ata.tecelagem_bag.substring(0, 100)}${ata.tecelagem_bag.length > 100 ? '...' : ''}
                </div>` : ''}
                ${ata.impressao ? `
                <div class="ata-field">
                    <strong>Impressão:</strong> ${ata.impressao.substring(0, 100)}${ata.impressao.length > 100 ? '...' : ''}
                </div>` : ''}
                ${ata.acabamento ? `
                <div class="ata-field">
                    <strong>Acabamento:</strong> ${ata.acabamento.substring(0, 100)}${ata.acabamento.length > 100 ? '...' : ''}
                </div>` : ''}
                ${ata.expedicao ? `
                <div class="ata-field">
                    <strong>Expedição:</strong> ${ata.expedicao.substring(0, 100)}${ata.expedicao.length > 100 ? '...' : ''}
                </div>` : ''}
            </div>
            <div class="ata-actions">
                <button class="btn-ata btn-visualizar" onclick="visualizarAta(${ata.id})">
                    <i class="fas fa-eye"></i> Visualizar
                </button>
                <button class="btn-ata btn-editar" onclick="editarAta(${ata.id})">
                    <i class="fas fa-edit"></i> Editar
                </button>
                <button class="btn-ata btn-excluir" onclick="excluirAta(${ata.id})">
                    <i class="fas fa-trash"></i> Excluir
                </button>
            </div>
        </div>
    `).join('');
}

// ==================== MODAL ====================

function abrirModalNovaAta() {
    document.getElementById('modal-titulo').textContent = 'Nova Ata';
    document.getElementById('form-ata').reset();
    document.getElementById('ata-id').value = '';
    document.getElementById('ata-data').value = getDataHoje();
    document.getElementById('ata-turno').value = '';
    document.getElementById('ata-responsavel').value = '';
    habilitarEdicaoFormulario(true);
    document.getElementById('modal-ata').classList.add('active');
    // Re-init depois que o modal está visível para capturar largura real
    requestAnimationFrame(() => { inicializarTodosCanvas(); limparTodosCanvas(); });
}

function fecharModal() {
    document.getElementById('modal-ata').classList.remove('active');
}

document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') fecharModal();
});

// ==================== SALVAR ====================

async function salvarAta(event) {
    event.preventDefault();

    const id = document.getElementById('ata-id').value;
    const dados = {
        data: document.getElementById('ata-data').value,
        turno: document.getElementById('ata-turno').value,
        responsavel: document.getElementById('ata-responsavel').value,

        extrusao: document.getElementById('ata-extrusao').value,
        impressao: document.getElementById('ata-impressao').value,
        acabamento: document.getElementById('ata-acabamento').value,
        tecelagem_leve: document.getElementById('ata-tecelagem-leve').value,
        tecelagem_bag: document.getElementById('ata-tecelagem-bag').value,
        expedicao: document.getElementById('ata-expedicao').value,

        assinatura_extrusao: getCanvasData('canvas-extrusao'),
        assinatura_tecelagem_leve: getCanvasData('canvas-tecelagem-leve'),
        assinatura_tecelagem_bag: getCanvasData('canvas-tecelagem-bag'),
        assinatura_impressao: getCanvasData('canvas-impressao'),
        assinatura_acabamento: getCanvasData('canvas-acabamento'),
        assinatura_expedicao: getCanvasData('canvas-expedicao')
    };

    try {
        const url = id ? `/api/atas-seguranca/${id}` : '/api/atas-seguranca';
        const method = id ? 'PUT' : 'POST';

        const response = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dados)
        });

        const result = await response.json();

        if (result.success) {
            fecharModal();
            carregarAtas();
            mostrarSucesso(result.message);
        } else {
            mostrarErro(result.error || 'Erro ao salvar ata');
        }
    } catch (error) {
        mostrarErro('Erro ao conectar com o servidor');
    }
}

// ==================== EDITAR / VISUALIZAR ====================

async function editarAta(id) {
    try {
        const response = await fetch(`/api/atas-seguranca/${id}`);
        const result = await response.json();

        if (!result.success || !result.data) { mostrarErro('Ata não encontrada'); return; }

        _preencherModal(result.data, 'Editar Ata');
        habilitarEdicaoFormulario(true);
        document.getElementById('modal-ata').classList.add('active');
        requestAnimationFrame(() => inicializarTodosCanvas());
    } catch (error) {
        mostrarErro('Erro ao carregar ata para edição');
    }
}

async function visualizarAta(id) {
    try {
        const response = await fetch(`/api/atas-seguranca/${id}`);
        const result = await response.json();

        if (!result.success || !result.data) { mostrarErro('Ata não encontrada'); return; }

        _preencherModal(result.data, 'Visualizar Ata');
        habilitarEdicaoFormulario(false);
        document.getElementById('modal-ata').classList.add('active');
        requestAnimationFrame(() => inicializarTodosCanvas());
    } catch (error) {
        mostrarErro('Erro ao carregar ata');
    }
}

function _preencherModal(ata, titulo) {
    document.getElementById('modal-titulo').textContent = titulo;
    document.getElementById('ata-id').value = ata.id;
    document.getElementById('ata-data').value = ata.data;
    document.getElementById('ata-turno').value = ata.turno;
    document.getElementById('ata-responsavel').value = ata.responsavel;

    document.getElementById('ata-extrusao').value = ata.extrusao || '';
    document.getElementById('ata-tecelagem-leve').value = ata.tecelagem_leve || '';
    document.getElementById('ata-tecelagem-bag').value = ata.tecelagem_bag || '';
    document.getElementById('ata-impressao').value = ata.impressao || '';
    document.getElementById('ata-acabamento').value = ata.acabamento || '';
    document.getElementById('ata-expedicao').value = ata.expedicao || '';
    
    limparTodosCanvas();
    carregarAssinatura('canvas-extrusao', ata.assinatura_extrusao);
    carregarAssinatura('canvas-tecelagem-leve', ata.assinatura_tecelagem_leve);
    carregarAssinatura('canvas-tecelagem-bag', ata.assinatura_tecelagem_bag);
    carregarAssinatura('canvas-impressao', ata.assinatura_impressao);
    carregarAssinatura('canvas-acabamento', ata.assinatura_acabamento);
    carregarAssinatura('canvas-expedicao', ata.assinatura_expedicao);
}

function habilitarEdicaoFormulario(habilitar) {
    const campos = [
        'ata-data', 'ata-turno', 'ata-responsavel',
        'ata-extrusao', 'ata-tecelagem-leve', 'ata-tecelagem-bag', 'ata-impressao', 'ata-acabamento', 'ata-expedicao'
    ];

    campos.forEach(campoId => {
        const campo = document.getElementById(campoId);
        if (campo) {
            campo.disabled = !habilitar;
            campo.style.backgroundColor = habilitar ? '' : '#f5f5f5';
            campo.style.cursor = habilitar ? '' : 'not-allowed';
        }
    });

    const btnSalvar = document.querySelector('.btn-salvar');
    if (btnSalvar) btnSalvar.style.display = habilitar ? 'block' : 'none';
}

// ==================== EXCLUIR ====================

async function excluirAta(id) {
    if (!confirm('Tem certeza que deseja excluir esta ata?')) return;

    try {
        const response = await fetch(`/api/atas-seguranca/${id}`, { method: 'DELETE' });
        const result = await response.json();

        if (result.success) {
            carregarAtas();
            mostrarSucesso(result.message);
        } else {
            mostrarErro(result.error || 'Erro ao excluir ata');
        }
    } catch (error) {
        mostrarErro('Erro ao conectar com o servidor');
    }
}

// ==================== HELPERS ====================

function formatarData(data) {
    return new Date(data + 'T00:00:00').toLocaleDateString('pt-BR');
}

function mostrarSucesso(mensagem) { showPopup(mensagem, 'success', 'Sucesso'); }
function mostrarErro(mensagem) { showPopup(mensagem, 'error', 'Erro'); }
