
// ============================================================
// RESÍDUO EXTRUSÃO
// ============================================================

const ITENS_POR_PAGINA = 20;
let todosResiduos = [];
let paginaAtualResiduo = 1;

const TIPOS_RESIDUO_LABELS = {
    branco: 'Aparas de fio branco',
    colorido: 'Aparas de fio colorido',
    borra: 'Aparas borra',
    branco_limpeza: 'Aparas de fio branco - limpeza',
    colorido_limpeza: 'Aparas de fio colorido - limpeza',
    embalagem: 'Embalagens',
};

const OPCOES_TIPO_RESIDUO_HTML = `
    <option value="">Selecione o tipo</option>
    <option value="branco">Aparas de fio branco</option>
    <option value="colorido">Aparas de fio colorido</option>
    <option value="borra">Aparas borra</option>
    <option value="branco_limpeza">Aparas de fio branco - limpeza</option>
    <option value="colorido_limpeza">Aparas de fio colorido - limpeza</option>
    <option value="embalagem">Embalagens</option>
`;

// ============================================================
// INICIALIZAÇÃO
// ============================================================
document.addEventListener('DOMContentLoaded', function () {
    const dataInput = document.getElementById('data');
    if (dataInput) dataInput.value = dataLocalISO();

    adicionarLinhaResiduo();
    aplicarPeriodoFiltro('mes_atual');

    document.getElementById('modal-residuo-extrusao').addEventListener('click', function (e) {
        if (e.target === this) fecharModalResiduos();
    });

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') fecharModalResiduos();
    });

    document.getElementById('residuoForm').addEventListener('submit', function (e) {
        e.preventDefault();
        salvarResiduoExtrusao();
    });

    const filtroPeriodo = document.getElementById('filtro-periodo');
    if (filtroPeriodo) filtroPeriodo.addEventListener('change', function () {
        aplicarPeriodoFiltro(this.value);
    });

    ['filtro-data-inicio', 'filtro-data-fim', 'filtro-turno-hist', 'filtro-tipo-hist'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.addEventListener('change', carregarHistoricoResiduoExtrusao);
    });
});

function aplicarPeriodoFiltro(periodo) {
    const hoje = new Date();
    let inicio, fim;

    switch (periodo) {
        case 'mes_atual':
            inicio = new Date(hoje.getFullYear(), hoje.getMonth(), 1);
            fim = hoje;
            break;
        case 'mes_passado':
            inicio = new Date(hoje.getFullYear(), hoje.getMonth() - 1, 1);
            fim = new Date(hoje.getFullYear(), hoje.getMonth(), 0);
            break;
        case 'semana_atual': {
            const dia = hoje.getDay() || 7;
            inicio = new Date(hoje);
            inicio.setDate(hoje.getDate() - dia + 1);
            fim = hoje;
            break;
        }
        case 'semana_passada': {
            const dia = hoje.getDay() || 7;
            fim = new Date(hoje);
            fim.setDate(hoje.getDate() - dia);
            inicio = new Date(fim);
            inicio.setDate(fim.getDate() - 6);
            break;
        }
        case 'ultimos_7':
            inicio = new Date(hoje);
            inicio.setDate(hoje.getDate() - 6);
            fim = hoje;
            break;
        case 'ultimos_15':
            inicio = new Date(hoje);
            inicio.setDate(hoje.getDate() - 14);
            fim = hoje;
            break;
        case 'ultimos_30':
            inicio = new Date(hoje);
            inicio.setDate(hoje.getDate() - 29);
            fim = hoje;
            break;
        default:
            return;
    }

    document.getElementById('filtro-data-inicio').value = dataLocalISO(inicio);
    document.getElementById('filtro-data-fim').value = dataLocalISO(fim);
    carregarHistoricoResiduoExtrusao();
    carregarStatsResiduoExtrusao();
}

// ============================================================
// MODAL
// ============================================================
function adicionarLinhaResiduo() {
    const container = document.getElementById('itens-residuo-container');
    const div = document.createElement('div');
    div.className = 'item-residuo-linha';
    div.style.cssText = 'display:flex; align-items:center; gap:8px; margin-bottom:8px;';
    div.innerHTML = `
        <select class="form-control item-tipo-residuo" style="flex:1;" required>
            ${OPCOES_TIPO_RESIDUO_HTML}
        </select>
        <input type="number" step="0.001" min="0.001" class="form-control item-peso"
               placeholder="Peso (kg)" required style="width:130px; flex-shrink:0;">
        <button type="button" class="btn btn-sm btn-danger" onclick="removerLinhaResiduo(this)" title="Remover">
            <i class="fas fa-trash"></i>
        </button>
    `;
    container.appendChild(div);
}

function removerLinhaResiduo(btn) {
    const container = document.getElementById('itens-residuo-container');
    if (container.children.length <= 1) return;
    btn.closest('.item-residuo-linha').remove();
}

function _resetLinhasResiduo() {
    const container = document.getElementById('itens-residuo-container');
    container.innerHTML = '';
    adicionarLinhaResiduo();
}

function abrirmodalResiduo() {
    document.getElementById('residuoForm').reset();
    document.getElementById('data').value = dataLocalISO();
    _resetLinhasResiduo();
    document.getElementById('modal-residuo-extrusao').style.display = 'flex';
}

function fecharModalResiduos() {
    document.getElementById('modal-residuo-extrusao').style.display = 'none';
    document.getElementById('residuoForm').reset();
    _resetLinhasResiduo();
}

// ============================================================
// SALVAR
// ============================================================
async function salvarResiduoExtrusao() {
    const btnSalvar = document.querySelector('#residuoForm button[type="submit"]');
    const textoOriginal = btnSalvar ? btnSalvar.innerHTML : '';
    if (btnSalvar) { btnSalvar.disabled = true; btnSalvar.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Salvando...'; }

    // Coletar itens de resíduo das linhas dinâmicas
    const linhas = document.querySelectorAll('#itens-residuo-container .item-residuo-linha');
    const itens = [];
    let itemValido = true;
    linhas.forEach(linha => {
        const tipo = linha.querySelector('.item-tipo-residuo').value;
        const pesoStr = linha.querySelector('.item-peso').value;
        if (!tipo || !pesoStr || parseFloat(pesoStr) <= 0) {
            itemValido = false;
        } else {
            itens.push({ tipo_residuo: tipo, peso: parseFloat(pesoStr) });
        }
    });

    if (!itemValido || itens.length === 0) {
        mostrarMensagemResiduo('Preencha tipo e peso (maior que zero) em todos os itens.', 'error');
        if (btnSalvar) { btnSalvar.disabled = false; btnSalvar.innerHTML = textoOriginal; }
        return;
    }

    const payload = {
        data: document.getElementById('data').value,
        turno: document.getElementById('turno').value,
        observacoes: document.getElementById('observacoes').value,
        itens: itens,
    };

    try {
        const resp = await fetch('/api/extrusao/residuos/batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        const data = await resp.json();

        if (data.success) {
            mostrarMensagemResiduo(data.message || 'Lançamento salvo com sucesso!', 'success');
            fecharModalResiduos();
            carregarHistoricoResiduoExtrusao();
            carregarStatsResiduoExtrusao();
        } else {
            mostrarMensagemResiduo(data.error || 'Erro ao salvar lançamento.', 'error');
        }
    } catch (err) {
        mostrarMensagemResiduo('Erro de comunicação com o servidor.', 'error');
    } finally {
        if (btnSalvar) { btnSalvar.disabled = false; btnSalvar.innerHTML = textoOriginal; }
    }
}

// ============================================================
// EXCLUIR LANÇAMENTO DE RESÍDUO
// ============================================================
async function excluirResiduoExtrusao(id) {
    if (!confirm('Deseja excluir este lançamento?')) return;
    try {
        const resp = await fetch(`/api/extrusao/residuos/${id}`, { method: 'DELETE' });
        const data = await resp.json();
        if (data.success) {
            mostrarMensagemResiduo('Lançamento excluído.', 'success');
            carregarHistoricoResiduoExtrusao();
            carregarStatsResiduoExtrusao();
        } else {
            mostrarMensagemResiduo(data.error || 'Erro ao excluir.', 'error');
        }
    } catch (err) {
        mostrarMensagemResiduo('Erro de comunicação com o servidor.', 'error');
    }
}

// ============================================================
// HISTÓRICO
// ============================================================
async function carregarHistoricoResiduoExtrusao() {
    const tbody = document.getElementById('residuoTableBody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="6" class="text-center">Carregando...</td></tr>';

    const params = new URLSearchParams();
    const dataInicio = document.getElementById('filtro-data-inicio')?.value;
    const dataFim = document.getElementById('filtro-data-fim')?.value;
    const turno = document.getElementById('filtro-turno-hist')?.value;
    const tipo = document.getElementById('filtro-tipo-hist')?.value;

    if (dataInicio) params.append('data_inicio', dataInicio);
    if (dataFim) params.append('data_fim', dataFim);
    if (turno) params.append('turno', turno);
    if (tipo) params.append('tipo_residuo', tipo);
    params.append('limit', '200');

    try {
        const resp = await fetch(`/api/extrusao/residuos?${params}`);
        const data = await resp.json();

        if (!data.success || data.data.length === 0) {
            todosResiduos = [];
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">Nenhum lançamento encontrado.</td></tr>';
            document.getElementById('paginacao-residuo').style.display = 'none';
            return;
        }

        todosResiduos = data.data;
        paginaAtualResiduo = 1;
        renderizarResiduosVisiveis();
    } catch (err) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center text-danger">Erro ao carregar histórico.</td></tr>';
        document.getElementById('mostrar-mais-residuo').style.display = 'none';
    }
}

function renderizarResiduosVisiveis() {
    const tbody = document.getElementById('residuoTableBody');
    const total = todosResiduos.length;
    const visiveis = todosResiduos.slice(0, paginaAtualResiduo * ITENS_POR_PAGINA);

    tbody.innerHTML = visiveis.map(r => `
        <tr>
            <td>${formatarDataBR(r.data)}</td>
            <td>Turno ${r.turno}</td>
            <td>${TIPOS_RESIDUO_LABELS[r.tipo_residuo] || r.tipo_residuo}</td>
            <td style="text-align:right;">${Number(r.peso).toLocaleString('pt-BR', {minimumFractionDigits: 3})} kg</td>
            <td>${r.observacoes || ''}</td>
            <td style="text-align:center;">
                <button class="btn btn-sm btn-danger" onclick="excluirResiduoExtrusao(${r.id})" title="Excluir">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');

    const mostrados = Math.min(paginaAtualResiduo * ITENS_POR_PAGINA, total);
    const div = document.getElementById('mostrar-mais-residuo');
    div.style.display = total > ITENS_POR_PAGINA ? 'block' : 'none';
    document.getElementById('pag-info-residuo').textContent = `${mostrados} de ${total}`;
    div.querySelector('button').style.display = mostrados < total ? 'inline-flex' : 'none';
}

function mostrarMaisResiduo() {
    paginaAtualResiduo++;
    renderizarResiduosVisiveis();
}

// ============================================================
// ESTATÍSTICAS
// ============================================================
async function carregarStatsResiduoExtrusao() {
    try {
        const params = new URLSearchParams();
        const dataInicio = document.getElementById('filtro-data-inicio')?.value;
        const dataFim = document.getElementById('filtro-data-fim')?.value;
        if (dataInicio) params.append('data_inicio', dataInicio);
        if (dataFim) params.append('data_fim', dataFim);
        const resp = await fetch(`/api/extrusao/residuos/stats?${params}`);
        const data = await resp.json();
        if (!data.success) return;

        const fmt = v => `${Number(v).toLocaleString('pt-BR', {minimumFractionDigits: 3})} kg`;
        const el = id => document.getElementById(id);
        if (el('stat-turnoa')) el('stat-turnoa').textContent = fmt(data.data.turno_a);
        if (el('stat-turnob')) el('stat-turnob').textContent = fmt(data.data.turno_b);
        if (el('stat-turnoc')) el('stat-turnoc').textContent = fmt(data.data.turno_c);
        if (el('stat-peso')) el('stat-peso').textContent = fmt(data.data.peso_total);
    } catch (err) {
        console.error('Erro ao carregar stats:', err);
    }
}

// ============================================================
// EXPORTAR
// Fazer download via API
// ============================================================
function exportarResiduo() {
    const periodo = document.getElementById('filtro-periodo')?.value || 'mes_atual';

    window.open(`/api/extrusao/residuos/export?periodo=${periodo}`, '_blank');

    mostrarMensagemResiduo('Exportação iniciada! O arquivo será baixado em instantes.');
}

// ============================================================
// UTILITÁRIOS
// ============================================================
function formatarDataBR(dataIso) {
    if (!dataIso) return '-';
    const [ano, mes, dia] = dataIso.split('-');
    return `${dia}/${mes}/${ano}`;
}

function mostrarMensagemResiduo(msg, tipo) {
    const container = document.getElementById('alert-container');
    if (!container) return;
    const cor = tipo === 'success' ? 'alert-success' : 'alert-danger';
    container.innerHTML = `
        <div class="alert ${cor} alert-dismissible fade show" role="alert">
            ${msg}
            <button type="button" class="btn-close" onclick="this.parentElement.remove()"></button>
        </div>
    `;
    setTimeout(() => { if (container.firstChild) container.firstChild.remove(); }, 5000);
}
