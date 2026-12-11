// =============================================================================
//  Manutenção — Bobinadeiras Extrusão
// =============================================================================

const API_HIST      = '/api/manutencao-extrusao/historico';
const API_FINALIZAR = '/api/manutencao-extrusao/finalizar';
const API_BLOQUEIOS = '/api/extrusao/bloqueios-falta-pecas';

let dadosHistorico       = [];
let bloqueioParaResolver = null;
let chamadoParaFinalizar = null;
let autoRefreshTimer    = null;

// --------------- INICIALIZAÇÃO -----------------------------------------------

document.addEventListener('DOMContentLoaded', () => {
    definirDatasDefault();
    configurarEventListeners();
    carregarTudo();
    iniciarAutoRefresh();
});

function definirDatasDefault() {
    const pad = n => String(n).padStart(2, '0');
    const hoje = new Date();
    const seteDias = new Date(hoje);
    seteDias.setDate(hoje.getDate() - 7);
    document.getElementById('filtro-data-fim').value =
        `${hoje.getFullYear()}-${pad(hoje.getMonth()+1)}-${pad(hoje.getDate())}`;
    document.getElementById('filtro-data-inicio').value =
        `${seteDias.getFullYear()}-${pad(seteDias.getMonth()+1)}-${pad(seteDias.getDate())}`;
}

function configurarEventListeners() {
    document.getElementById('btn-aplicar-filtros').addEventListener('click', carregarHistorico);
    document.getElementById('btn-limpar-filtros').addEventListener('click', limparFiltros);

    document.getElementById('btn-fechar-finalizar').addEventListener('click', fecharModalFinalizar);
    document.getElementById('btn-cancelar-finalizar').addEventListener('click', fecharModalFinalizar);
    document.getElementById('btn-confirmar-finalizar').addEventListener('click', confirmarFinalizar);

    document.getElementById('btn-fechar-detalhes').addEventListener('click', fecharModalDetalhes);
    document.getElementById('btn-fechar-detalhes-footer').addEventListener('click', fecharModalDetalhes);

    document.getElementById('modal-finalizar').addEventListener('click', e => {
        if (e.target === e.currentTarget) fecharModalFinalizar();
    });
    document.getElementById('modal-detalhes').addEventListener('click', e => {
        if (e.target === e.currentTarget) fecharModalDetalhes();
    });
}

// --------------- CARREGAMENTO ------------------------------------------------

async function carregarTudo() {
    await Promise.all([carregarBloqueios(), carregarChamadosAbertos(), carregarHistorico()]);
}

// --------------- BLOQUEIOS FALTA DE PEÇAS ------------------------------------

async function carregarBloqueios() {
    const grid  = document.getElementById('bloqueios-grid');
    const badge = document.getElementById('badge-bloqueadas-count');
    const stat  = document.getElementById('stat-bloqueadas');
    if (!grid) return;

    try {
        const resp     = await fetch(API_BLOQUEIOS + '?ativo=true');
        const data     = await resp.json();
        const bloqueios = data.data || [];

        if (badge) badge.textContent = bloqueios.length;
        if (stat)  stat.textContent  = bloqueios.length;

        if (bloqueios.length === 0) {
            grid.innerHTML = '<div class="no-data-row" style="padding:1.5rem;text-align:center;color:#27ae60;"><i class="fas fa-check-circle"></i> Nenhuma máquina bloqueada.</div>';
            return;
        }

        grid.innerHTML = bloqueios.map(b => {
            const desde    = b.criado_em ? parseDateLocal(b.criado_em).toLocaleString('pt-BR', { day:'2-digit', month:'2-digit', hour:'2-digit', minute:'2-digit' }) : '—';
            const ladoLabel = b.lado === 'esq' ? 'Esquerdo' : 'Direito';
            return `
                <div class="maquina-card" style="border-left:4px solid #e11d48; background:#fff1f2; display:flex; flex-direction:column; gap:0.5rem;">
                    <div>
                        <strong style="color:#9f1239; font-size:1rem;">
                            <i class="fas fa-ban"></i> Máq ${b.numero_maquina} — ${ladoLabel} — ${b.codigo}
                        </strong><br>
                        <span style="color:#555; font-size:0.9rem;">${b.motivo}</span><br>
                        <small style="color:#888;">Por ${b.responsavel} — ${desde}</small>
                    </div>
                    <div style="border-top:1px solid #fecdd3; padding-top:0.5rem; margin-top:0.25rem;">
                        <button onclick="abrirModalResolver(${b.id}, ${b.numero_maquina}, '${b.lado}', '${b.codigo}', '${b.motivo.replace(/'/g, "\\'")}')"
                            style="width:100%; display:inline-flex; align-items:center; justify-content:center; gap:0.4rem; padding:0.5rem; background:#16a34a; color:#fff; border:none; border-radius:7px; font-size:0.85rem; font-weight:600; cursor:pointer; transition:background 0.2s;"
                            onmouseover="this.style.background='#15803d'" onmouseout="this.style.background='#16a34a'">
                            <i class="fas fa-unlock"></i> Peça Chegou
                        </button>
                    </div>
                </div>`;
        }).join('');
    } catch (err) {
        console.error('Erro ao carregar bloqueios:', err);
    }
}

async function abrirModalBloquear() {
    document.getElementById('bloquear-motivo').value      = '';
    document.getElementById('bloquear-responsavel').value = '';

    const sel = document.getElementById('bloquear-maquina');
    sel.innerHTML = '<option value="">Carregando...</option>';
    sel.disabled = true;

    document.getElementById('modal-bloquear').style.display = 'flex';

    try {
        const [respChamados, respBloqueios] = await Promise.all([
            fetch(API_HIST + '?em_curso=true&limit=200'),
            fetch(API_BLOQUEIOS + '?ativo=true'),
        ]);
        const chamados  = (await respChamados.json()).data  || [];
        const bloqueios = (await respBloqueios.json()).data || [];

        // Chaves já bloqueadas: "maq_lado_pos"
        const jaBloqueadas = new Set(
            bloqueios.map(b => `${b.numero_maquina}_${b.lado}_${b.posicao}`)
        );

        // Uma opção por chamado aberto ainda não bloqueado
        const opcoes = chamados.filter(c => {
            const key = `${c.numero_maquina}_${c.lado}_${c.posicao}`;
            return !jaBloqueadas.has(key);
        });

        sel.innerHTML = '<option value="">Selecione a bobinadeira</option>';
        if (opcoes.length === 0) {
            sel.innerHTML = '<option value="">Nenhuma bobinadeira com chamado aberto</option>';
        } else {
            opcoes.forEach(c => {
                const opt = document.createElement('option');
                // Guarda os dados da bobinadeira como JSON no value
                opt.value = JSON.stringify({
                    numero_maquina: c.numero_maquina,
                    lado:    c.lado,
                    posicao: c.posicao,
                    codigo:  c.codigo,
                });
                const ladoLabel = c.lado === 'esq' ? 'Esquerdo' : 'Direito';
                const tipo      = c.tipo_ocorrencia === 'parada' ? 'Parada' : 'Problema';
                opt.textContent = `Máq ${c.numero_maquina} — ${ladoLabel} — ${c.codigo} (${tipo})`;
                sel.appendChild(opt);
            });
        }
    } catch (err) {
        sel.innerHTML = '<option value="">Erro ao carregar</option>';
    } finally {
        sel.disabled = false;
    }
}

function fecharModalBloquear() {
    document.getElementById('modal-bloquear').style.display = 'none';
}

async function confirmarBloqueio() {
    const selVal      = document.getElementById('bloquear-maquina').value;
    const motivo      = document.getElementById('bloquear-motivo').value.trim();
    const responsavel = document.getElementById('bloquear-responsavel').value.trim();

    if (!selVal)      { alert('Selecione a bobinadeira.'); return; }
    if (!motivo)      { alert('Informe as peças faltantes.'); return; }
    if (!responsavel) { alert('Informe o nome do mecânico.'); return; }

    const bobina = JSON.parse(selVal);

    try {
        const resp = await fetch(API_BLOQUEIOS, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ...bobina, motivo, responsavel }),
        });
        const data = await resp.json();
        if (data.success) {
            fecharModalBloquear();
            carregarBloqueios();
        } else {
            alert(data.error || 'Erro ao bloquear máquina.');
        }
    } catch (err) {
        alert('Erro de comunicação com o servidor.');
    }
}

function abrirModalResolver(id, numeroMaquina, lado, codigo, motivo) {
    bloqueioParaResolver = id;
    const ladoLabel = lado === 'esq' ? 'Esquerdo' : 'Direito';
    document.getElementById('resolver-info').textContent =
        `Máq ${numeroMaquina} — ${ladoLabel} — ${codigo}: ${motivo}`;
    document.getElementById('resolver-responsavel').value = '';
    document.getElementById('modal-resolver').style.display = 'flex';
}

function fecharModalResolver() {
    document.getElementById('modal-resolver').style.display = 'none';
    bloqueioParaResolver = null;
}

async function confirmarResolucao() {
    const responsavel = document.getElementById('resolver-responsavel').value.trim();
    if (!responsavel) { alert('Informe o nome do mecânico.'); return; }
    if (!bloqueioParaResolver) return;

    try {
        const resp = await fetch(`${API_BLOQUEIOS}/${bloqueioParaResolver}/resolver`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ responsavel }),
        });
        const data = await resp.json();
        if (data.success) {
            fecharModalResolver();
            carregarBloqueios();
        } else {
            alert(data.error || 'Erro ao desbloquear máquina.');
        }
    } catch (err) {
        alert('Erro de comunicação com o servidor.');
    }
}

async function carregarChamadosAbertos() {
    const grid  = document.getElementById('chamados-abertos-grid');
    const badge = document.getElementById('badge-abertos-count');
    grid.innerHTML = '<div class="loading-row"><i class="fas fa-spinner fa-spin"></i> Carregando chamados abertos...</div>';

    try {
        const resp    = await fetch(API_HIST + '?em_curso=true&limit=200');
        const data    = await resp.json();
        const chamados = data.data || [];

        badge.textContent = chamados.length;
        document.getElementById('stat-abertos').textContent = chamados.length;

        if (chamados.length === 0) {
            grid.innerHTML = '<div class="no-data-row" style="padding:2rem;text-align:center;color:#27ae60;"><i class="fas fa-check-circle fa-2x"></i><p style="margin-top:.5rem;">Nenhum chamado aberto no momento.</p></div>';
            document.getElementById('stat-abertos-info').textContent = 'Tudo em ordem!';
            badge.style.background = '#27ae60';
            return;
        }

        badge.style.background = '#e74c3c';
        document.getElementById('stat-abertos-info').textContent =
            chamados.length + ' chamado' + (chamados.length > 1 ? 's' : '') + ' aberto' + (chamados.length > 1 ? 's' : '');

        grid.innerHTML = chamados.map(c => renderCardChamado(c)).join('');
        atualizarDecorridos();

    } catch (err) {
        console.error('Erro ao carregar chamados abertos:', err);
        grid.innerHTML = '<div class="loading-row" style="color:#e74c3c;"><i class="fas fa-exclamation-circle"></i> Erro ao carregar chamados.</div>';
    }
}

function renderCardChamado(c) {
    const lado      = c.lado === 'esq' ? 'Esquerdo' : 'Direito';
    const posLabel  = c.posicao != null ? 'Posição ' + c.posicao : '—';
    const codLabel  = c.codigo || '—';
    const eParada   = c.tipo_ocorrencia === 'parada';
    const tipoLabel = eParada ? 'Parada' : 'Com Problema';
    const badgeCls  = eParada ? 'badge-danger' : 'badge-warning';
    const iconeCls  = eParada ? 'fas fa-exclamation-circle' : 'fas fa-exclamation-triangle';
    const inicioStr = c.inicio ? parseDateLocal(c.inicio).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : '—';

    return '<div class="maquina-card card-parada" data-id="' + c.id + '">' +
        '<div class="maquina-card-header card-header-parada">' +
            '<div class="maquina-card-title"><i class="' + iconeCls + '"></i> Máquina ' + c.numero_maquina + ' — Lado ' + lado + '</div>' +
            '<span class="badge ' + badgeCls + '">' + tipoLabel + '</span>' +
        '</div>' +
        '<div class="maquina-card-body"><div class="maquina-card-info">' +
            '<span><i class="fas fa-tag"></i> Código: <strong>' + codLabel + '</strong></span>' +
            '<span><i class="fas fa-map-marker-alt"></i> ' + posLabel + '</span>' +
            '<span><i class="fas fa-clock"></i> Desde: ' + inicioStr + '</span>' +
            '<span class="decorrido-label" data-inicio="' + c.inicio + '"><i class="fas fa-stopwatch"></i> Decorrido: <strong class="decorrido-valor">...</strong></span>' +
        '</div></div>' +
        '<div class="maquina-card-footer">' +
            '<button class="btn btn-sm btn-info" onclick="verDetalhes(' + c.id + ')"><i class="fas fa-info-circle"></i> Detalhes</button>' +
            '<button class="btn btn-sm btn-danger" onclick="confirmarExcluir(' + c.id + ')"><i class="fas fa-trash"></i> Excluir</button>' +
            '<button class="btn btn-sm btn-success" onclick="abrirModalFinalizar(' + c.id + ', ' + c.numero_maquina + ', \'' + c.lado + '\', \'' + codLabel + '\')"><i class="fas fa-check"></i> Finalizar</button>' +
        '</div>' +
    '</div>';
}

function atualizarDecorridos() {
    document.querySelectorAll('.decorrido-label[data-inicio]').forEach(el => {
        const valor = el.querySelector('.decorrido-valor');
        if (valor) valor.textContent = calcularDecorrido(el.dataset.inicio);
    });
}

async function carregarHistorico() {
    const tbody = document.getElementById('historico-tbody');
    tbody.innerHTML = '<tr><td colspan="11" class="loading-row"><i class="fas fa-spinner fa-spin"></i> Carregando...</td></tr>';

    const params     = new URLSearchParams();
    const dataInicio = document.getElementById('filtro-data-inicio').value;
    const dataFim    = document.getElementById('filtro-data-fim').value;
    const maquina    = document.getElementById('filtro-maquina').value;
    const status     = document.getElementById('filtro-status').value;

    if (dataInicio) params.append('data_inicio', dataInicio);
    if (dataFim)    params.append('data_fim', dataFim);
    if (maquina)    params.append('numero_maquina', maquina);
    if (status === 'em_andamento') params.append('em_curso', 'true');
    params.append('limit', '500');

    try {
        const resp = await fetch(API_HIST + '?' + params.toString());
        const data = await resp.json();
        dadosHistorico = data.data || [];
        renderTabela(dadosHistorico);
        atualizarStats(dadosHistorico);
    } catch (err) {
        console.error('Erro ao carregar histórico:', err);
        tbody.innerHTML = '<tr><td colspan="11" class="loading-row" style="color:#e74c3c;"><i class="fas fa-exclamation-circle"></i> Erro ao carregar histórico.</td></tr>';
    }
}

// --------------- RENDERIZAÇÃO TABELA ----------------------------------------

function renderTabela(dados) {
    const tbody    = document.getElementById('historico-tbody');
    const infoText = document.getElementById('table-info-text');
    infoText.textContent = dados.length + ' registro' + (dados.length !== 1 ? 's' : '') + ' encontrado' + (dados.length !== 1 ? 's' : '');

    if (dados.length === 0) {
        tbody.innerHTML = '<tr><td colspan="11" class="no-data-row"><i class="fas fa-inbox"></i> Nenhum registro encontrado.</td></tr>';
        return;
    }

    tbody.innerHTML = dados.map((r, idx) => {
        const seq = dados.length - idx;
        const inicio     = r.inicio ? formatarDataHora(r.inicio) : '—';
        const fim        = r.fim    ? formatarDataHora(r.fim)    : '—';
        const emAndamento = !r.fim;
        const eParada    = r.tipo_ocorrencia === 'parada';
        const duracaoHtml = (r.duracao_minutos != null)
            ? formatarDuracao(r.duracao_minutos)
            : (emAndamento ? '<span class="decorrido-label" data-inicio="' + r.inicio + '"><span class="decorrido-valor">...</span></span>' : '—');
        const statusHtml = emAndamento
            ? '<span class="badge badge-danger">Em Andamento</span>'
            : '<span class="badge badge-success">Finalizado</span>';
        const responsavel = r.responsavel || '—';
        const acoes = emAndamento
            ? '<button class="btn btn-sm btn-success" onclick="abrirModalFinalizar(' + r.id + ', ' + r.numero_maquina + ', \'' + r.lado + '\', \'' + (r.codigo || '—') + '\')"><i class="fas fa-check"></i> Finalizar</button> ' +
              '<button class="btn btn-sm btn-danger" onclick="confirmarExcluir(' + r.id + ')"><i class="fas fa-trash"></i></button> ' +
              '<button class="btn btn-sm btn-info" onclick="verDetalhes(' + r.id + ')"><i class="fas fa-info-circle"></i></button>'
            : '<button class="btn btn-sm btn-secondary" onclick="verDetalhes(' + r.id + ')"><i class="fas fa-info-circle"></i></button>';

        return '<tr>' +
            '<td>' + seq + '</td>' +
            '<td><strong>Maq. ' + r.numero_maquina + '</strong></td>' +
            '<td>' + (r.codigo || '—') + '</td>' +
            '<td>' + inicio + '</td>' +
            '<td>' + fim + '</td>' +
            '<td>' + duracaoHtml + '</td>' +
            '<td>' + statusHtml + '</td>' +
            '<td>' + responsavel + '</td>' +
            '<td>' + acoes + '</td>' +
        '</tr>';
    }).join('');

    atualizarDecorridos();
}

// --------------- STATS -------------------------------------------------------

function atualizarStats(dados) {
    const finalizados = dados.filter(r => r.fim);
    const pad = n => String(n).padStart(2, '0');
    const hoje = new Date();
    const hojeStr = `${hoje.getFullYear()}-${pad(hoje.getMonth()+1)}-${pad(hoje.getDate())}`;
    const finalizadosHoje = finalizados.filter(r => r.fim && r.fim.startsWith(hojeStr));

    document.getElementById('stat-finalizados-hoje').textContent = finalizadosHoje.length;
    document.getElementById('stat-total-periodo').textContent    = dados.length;

    const totalMin = finalizados.reduce((s, r) => s + (r.duracao_minutos || 0), 0);
    document.getElementById('stat-tempo-total').textContent = formatarDuracao(totalMin);

    const media = finalizados.length > 0 ? Math.round(totalMin / finalizados.length) : 0;
    document.getElementById('stat-duracao-media').textContent = media + 'min';
}

// --------------- MODAL FINALIZAR --------------------------------------------

function abrirModalFinalizar(id, numMaq, lado, codigo) {
    chamadoParaFinalizar = id;
    const ladoLabel = lado === 'esq' ? 'Esquerdo' : 'Direito';
    document.getElementById('finalizar-info').textContent = 'Máquina ' + numMaq + ' — Lado ' + ladoLabel + ' — Código ' + codigo;
    document.getElementById('finalizar-responsavel').value = '';
    document.getElementById('finalizar-observacao').value  = '';

    const agora = new Date();
    const pad   = n => String(n).padStart(2, '0');
    document.getElementById('finalizar-hora-fim').value =
        `${agora.getFullYear()}-${pad(agora.getMonth()+1)}-${pad(agora.getDate())}T${pad(agora.getHours())}:${pad(agora.getMinutes())}`;

    document.getElementById('modal-finalizar').style.display = 'flex';
    setTimeout(() => document.getElementById('finalizar-responsavel').focus(), 100);
}

function fecharModalFinalizar() {
    document.getElementById('modal-finalizar').style.display = 'none';
    chamadoParaFinalizar = null;
}

async function confirmarFinalizar() {
    if (!chamadoParaFinalizar) return;

    const responsavel = document.getElementById('finalizar-responsavel').value.trim();
    if (!responsavel) {
        document.getElementById('finalizar-responsavel').style.borderColor = '#dc2626';
        document.getElementById('finalizar-responsavel').focus();
        return;
    }
    document.getElementById('finalizar-responsavel').style.borderColor = '';

    const horaFimVal = document.getElementById('finalizar-hora-fim').value;
    const fim        = horaFimVal ? horaFimVal + ':00' : null;

    const btn = document.getElementById('btn-confirmar-finalizar');
    btn.disabled   = true;
    btn.innerHTML  = '<i class="fas fa-spinner fa-spin"></i> Finalizando...';

    try {
        const resp = await fetch(API_FINALIZAR + '/' + chamadoParaFinalizar, {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ fim, responsavel }),
        });
        const data = await resp.json();
        if (data.success) {
            fecharModalFinalizar();
            await carregarTudo();
        } else {
            alert('Erro ao finalizar: ' + (data.error || 'Tente novamente.'));
        }
    } catch (err) {
        console.error('Erro ao finalizar chamado:', err);
        alert('Erro de comunicação. Tente novamente.');
    } finally {
        btn.disabled  = false;
        btn.innerHTML = '<i class="fas fa-check"></i> Finalizar Chamado';
    }
}

// --------------- EXCLUIR REGISTRO -------------------------------------------

async function confirmarExcluir(id) {
    if (!confirm('Excluir este chamado em aberto? Esta ação não pode ser desfeita.')) return;
    try {
        const resp = await fetch('/api/manutencao-extrusao/excluir/' + id, { method: 'DELETE' });
        const data = await resp.json();
        if (data.success) {
            await carregarTudo();
        } else {
            alert('Erro ao excluir: ' + (data.error || 'Tente novamente.'));
        }
    } catch (err) {
        console.error('Erro ao excluir chamado:', err);
        alert('Erro de comunicação. Tente novamente.');
    }
}

// --------------- MODAL DETALHES ---------------------------------------------

function verDetalhes(id) {
    const reg = dadosHistorico.find(r => r.id === id);
    if (reg) { mostrarDetalhes(reg); return; }
    fetch(API_HIST + '?em_curso=true&limit=200')
        .then(r => r.json())
        .then(data => {
            const r2 = (data.data || []).find(r => r.id === id);
            if (r2) mostrarDetalhes(r2);
        });
}

function mostrarDetalhes(r) {
    const lado        = r.lado === 'esq' ? 'Esquerdo' : 'Direito';
    const emAndamento = !r.fim;
    const eParada     = r.tipo_ocorrencia === 'parada';
    const duracaoStr  = r.duracao_minutos != null
        ? formatarDuracao(r.duracao_minutos)
        : (emAndamento ? calcularDecorrido(r.inicio) : '—');

    document.getElementById('detalhes-content').innerHTML = `
        <div class="detalhes-grid">
            <div class="detalhe-item">
                <label>Máquina:</label>
                <value><strong>Máquina ${r.numero_maquina} — Lado ${lado}</strong></value>
            </div>
            <div class="detalhe-item">
                <label>Status:</label>
                <value><span class="badge ${emAndamento ? 'badge-danger' : 'badge-success'}">${emAndamento ? 'Em Andamento' : 'Finalizado'}</span></value>
            </div>
            <div class="detalhe-item">
                <label>Tipo:</label>
                <value><span class="badge ${eParada ? 'badge-danger' : 'badge-warning'}">${eParada ? 'Parada' : 'Com Problema'}</span></value>
            </div>
            <div class="detalhe-item">
                <label>Código / Posição:</label>
                <value>${r.codigo || '—'} — Posição ${r.posicao ?? '—'}</value>
            </div>
            <div class="detalhe-item">
                <label>Início:</label>
                <value>${r.inicio ? formatarDataHora(r.inicio) : '—'}</value>
            </div>
            <div class="detalhe-item">
                <label>Fim:</label>
                <value>${r.fim ? formatarDataHora(r.fim) : 'Em andamento'}</value>
            </div>
            <div class="detalhe-item">
                <label>Duração:</label>
                <value>${duracaoStr}</value>
            </div>
            <div class="detalhe-item">
                <label>Responsável:</label>
                <value>${r.responsavel || '—'}</value>
            </div>
            <div class="detalhe-item full-width">
                <label>Registrado em:</label>
                <value>${r.criado_em ? formatarDataHora(r.criado_em) : '—'}</value>
            </div>
        </div>
    `;

    const btnFinalizar = document.getElementById('btn-finalizar-detalhes');
    const btnExcluir   = document.getElementById('btn-excluir-detalhes');

    if (emAndamento) {
        btnFinalizar.style.display = '';
        btnExcluir.style.display   = '';
        btnFinalizar.onclick = () => {
            fecharModalDetalhes();
            abrirModalFinalizar(r.id, r.numero_maquina, r.lado, r.codigo || '—');
        };
        btnExcluir.onclick = () => {
            fecharModalDetalhes();
            confirmarExcluir(r.id);
        };
    } else {
        btnFinalizar.style.display = 'none';
        btnExcluir.style.display   = 'none';
    }

    document.getElementById('modal-detalhes').style.display = 'flex';
}

function fecharModalDetalhes() {
    document.getElementById('modal-detalhes').style.display = 'none';
}

// Fechar modal com ESC
window.onkeydown = function(event) {
    if (event.key === 'Escape') {
        fecharModalDetalhes();
    }
}


// --------------- UTILITÁRIOS ---------------

function limparFiltros() {
    document.getElementById('filtro-maquina').value = '';
    document.getElementById('filtro-lado').value    = '';
    document.getElementById('filtro-status').value  = '';
    definirDatasDefault();
    carregarHistorico();
}

// Datas no banco são locais (sem timezone) — parse direto sem offset
function parseDateLocal(isoStr) {
    if (!isoStr) return null;
    return new Date(isoStr.includes('T') ? isoStr : isoStr + 'T00:00:00');
}

function calcularDecorrido(inicioIso) {
    if (!inicioIso) return '—';
    try {
        const diffMs = Date.now() - parseDateLocal(inicioIso).getTime();
        if (diffMs < 0) return '0min';
        const mins = Math.floor(diffMs / 60000);
        if (mins < 60) return mins + 'min';
        const h = Math.floor(mins / 60);
        const m = mins % 60;
        return m > 0 ? h + 'h ' + m + 'min' : h + 'h';
    } catch(e) { return '—'; }
}

function formatarDuracao(minutos) {
    if (minutos == null) return '—';
    const m = Math.round(minutos);
    if (m < 60) return m + 'min';
    const h = Math.floor(m / 60);
    const rest = m % 60;
    return rest > 0 ? h + 'h ' + rest + 'min' : h + 'h';
}

function formatarDataHora(isoStr) {
    if (!isoStr) return '—';
    try {
        return parseDateLocal(isoStr).toLocaleString('pt-BR', {
            day: '2-digit', month: '2-digit', year: '2-digit',
            hour: '2-digit', minute: '2-digit',
        });
    } catch(e) { return isoStr; }
}

function iniciarAutoRefresh() {
    setInterval(async () => {
        await carregarChamadosAbertos();
        atualizarDecorridos();
    }, 30000);
}
