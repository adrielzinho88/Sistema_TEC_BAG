// ==== CONTROLE DE CONSUMO POR TURNO — EXTRUSÃO (SETOR) ====

let materiais         = [];
let materiaisAdicionados = [];
let controleAtual     = null;

// ==================== INICIALIZAÇÃO ====================
document.addEventListener('DOMContentLoaded', function () {
    const filtroDt = document.getElementById('filtro-data-ext');
    if (!filtroDt) return;

    const hoje = new Date();
    const pad  = n => String(n).padStart(2, '0');
    filtroDt.value = `${hoje.getFullYear()}-${pad(hoje.getMonth() + 1)}-${pad(hoje.getDate())}`;

    carregarMateriais();
    carregarHistorico();
    carregarResumoTurnos();
});

async function carregarMateriais() {
    try {
        const resp = await fetch('/api/extrusao/materiais');
        const d    = await resp.json();
        if (d.success) materiais = d.data;
    } catch (e) {
        console.error('Erro ao carregar materiais:', e);
    }
}

// ==================== CARREGAR CONTROLE ====================
async function carregarControle() {
    const data = document.getElementById('filtro-data-ext').value;
    const turno = document.getElementById('filtro-turno-ext').value;

    if (!data || !turno) {
        document.getElementById('container-materiais').style.display = 'none';
        return;
    }

    controleAtual = { data, turno };
    document.getElementById('container-materiais').style.display = 'block';
    carregarResumoTurnos();

    // Buscar registros existentes do setor (sem maquina_id)
    try {
        const params = new URLSearchParams({ data, turno });
        const resp   = await fetch(`/api/extrusao/controle-consumo?${params}`);
        const d      = await resp.json();

        if (d.success && d.data.length > 0) {
            materiaisAdicionados = d.data.map(i => ({ ...i, _ja_salvo: true }));
            renderizarTabela();
        } else {
            await preCarregarTodosMateriais();
        }
    } catch {
        await preCarregarTodosMateriais();
    }
}

async function preCarregarTodosMateriais() {
    if (!materiais.length) { materiaisAdicionados = []; renderizarTabela(); return; }

    // Buscar todos os saldos anteriores em paralelo
    const resultados = await Promise.all(
        materiais.map(mat => buscarSaldoAnterior(mat.id))
    );

    materiaisAdicionados = materiais.map((mat, i) => ({
        material_id:      mat.id,
        material_nome:    mat.nome,
        turno_anterior:   resultados[i].saldo,
        entrada_turno:    0,
        total:            resultados[i].saldo,
        consumo:          0,
        limpeza:          0,
        calculo_material: 0,
        saldo:            resultados[i].saldo,
        observacoes:      ''
    }));

    renderizarTabela();
    mostrarMensagem(`${materiaisAdicionados.length} materiais carregados.`, 'info');
}

async function buscarSaldoAnterior(materialId) {
    try {
        const params = new URLSearchParams({
            material_id: materialId,
            data:        controleAtual.data,
            turno:       controleAtual.turno
        });
        const resp = await fetch(`/api/extrusao/controle-consumo/saldo-anterior?${params}`);
        const d    = await resp.json();
        if (d.success) return { saldo: d.data.saldo_anterior || 0, encontrado: d.data.encontrado };
        return { saldo: 0, encontrado: false };
    } catch {
        return { saldo: 0, encontrado: false };
    }
}

// ==================== RENDERIZAR TABELA ====================
function renderizarTabela() {
    const tbody = document.getElementById('tbody-materiais');

    if (materiaisAdicionados.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="text-center text-muted">Nenhum material. Clique em "Adicionar Material".</td></tr>';
        return;
    }

    tbody.innerHTML = '';
    materiaisAdicionados.forEach((item, index) => {
        const material  = materiais.find(m => m.id == item.material_id);
        const nome      = material ? material.nome : (item.material_nome || '?');
        const jaSalvo   = !!item._ja_salvo;
        const modoKg    = item._modo_kg === true;
        const bg        = jaSalvo ? '#f0f0f0' : '';
        const ro        = jaSalvo ? 'readonly' : '';
        const badge     = jaSalvo ? '<span class="badge badge-secondary ml-1"><i class="fas fa-lock"></i></span>' : '';
        const focusBlur = `onfocus="if(this.value=='0') this.value='';" onblur="if(this.value=='') this.value='0';"`;

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${nome}</strong>${badge}</td>
            <td style="text-align:center;">
                <input type="number" class="form-control form-control-sm text-center"
                       value="${item.turno_anterior||0}" step="1" readonly
                       style="background:#f0f0f0;max-width:120px;" />
            </td>
            <td style="text-align:center;">
                <input type="number" class="form-control form-control-sm text-center"
                       value="${item.entrada_turno||0}" step="1" min="0" ${ro}
                       ${!jaSalvo ? `onchange="atualizarCalclos(${index})" ${focusBlur}` : ''}
                       data-field="entrada_turno" data-index="${index}"
                       style="max-width:120px;background:${bg}" />
            </td>
            <td style="text-align:center;">
                <input type="number" id="input-total-${index}"
                       class="form-control form-control-sm text-center"
                       value="${item.total||0}" step="1" readonly
                       style="background:#e3f2fd;max-width:120px;" />
            </td>
            <td style="text-align:center;">
                <input type="number" id="input-consumo-${index}"
                       class="form-control form-control-sm text-center"
                       value="${item.consumo||0}" step="1" min="0"
                       ${(jaSalvo||modoKg) ? 'readonly' : `onchange="atualizarCalclos(${index})" ${focusBlur}`}
                       data-field="consumo" data-index="${index}"
                       style="max-width:120px;background:${jaSalvo ? '#f0f0f0' : (modoKg ? '#fff' : bg)}" />
            </td>
            <td style="text-align:center;">
                <input type="number" id="input-kg-${index}"
                       class="form-control form-control-sm text-center"
                       value="${item.calculo_material||0}" step="1"
                       ${(jaSalvo||item._modo_kg===false) ? 'readonly' : `onchange="atualizarPorKg(${index})" ${focusBlur}`}
                       style="max-width:120px;background:#fff;" />
            </td>
            <td id="cel-limpeza-${index}" style="text-align:center;">
                <input type="number" class="form-control form-control-sm text-center"
                       value="${item.limpeza||0}" step="1" min="0" ${ro}
                       ${!jaSalvo ? `onchange="atualizarCalclos(${index})" ${focusBlur}` : ''}
                       data-field="limpeza" data-index="${index}"
                       style="max-width:120px;background:${jaSalvo ? '#f0f0f0' : '#fce4ec'};
                              display:${(item.limpeza&&item.limpeza>0) ? 'block' : 'none'};" />
            </td>
            <td style="text-align:center;">
                <input type="number" id="input-saldo-${index}"
                       class="form-control form-control-sm text-center"
                       value="${item.saldo||0}" step="0.01" readonly
                       style="max-width:120px;font-weight:bold;
                              background:${item.saldo<0 ? '#f8d7da' : '#d4edda'};
                              color:${item.saldo<0 ? '#721c24' : 'inherit'};" />
            </td>
            <td style="text-align:center;white-space:nowrap;">
                ${jaSalvo
                    ? '<span class="text-muted"><i class="fas fa-lock"></i></span>'
                    : `<button class="btn btn-sm btn-danger" onclick="removerMaterial(${index})" title="Remover">
                           <i class="fas fa-trash"></i>
                       </button>
                          `
                }
            </td>`;
        tbody.appendChild(tr);
    });

    // Mostrar/ocultar coluna limpeza
    const thLimpeza = document.getElementById('th-limpeza');
    if (thLimpeza) {
        thLimpeza.style.display = materiaisAdicionados.some(i => i.limpeza && i.limpeza > 0) ? '' : 'none';
    }

    atualizarTotalKg();
}
// BOTÃO DE LIMPEZA REMOVIDO 22/05/2026
// SOLICITANTE: PAULO. DEVE-SE CONTABILIZAR TODO O MATERIAL
// MP-147 / MP-154
// ==================== TOGGLE LIMPEZA ====================
//function toggleLimpeza(index) {
//    const cel = document.getElementById(`cel-limpeza-${index}`);
//    const btn = document.getElementById(`btn-limpeza-${index}`);
//    if (!cel) return;

//    const input  = cel.querySelector('input');
//    const visivel = input && input.style.display !== 'none';

//    if (visivel) {
//        input.style.display = 'none';
//        input.value = 0;
//        materiaisAdicionados[index].limpeza = 0;
//        atualizarCalclos(index);
//        if (btn) { btn.innerHTML = '<i class="fas fa-plus"></i>'; btn.title = 'Adicionar Limpeza'; }
//    } else {
//        if (input) { input.style.display = 'block'; input.focus(); }
//        if (btn) { btn.innerHTML = '<i class="fas fa-minus"></i>'; btn.title = 'Remover Limpeza'; }
//    }

//    const thLimpeza = document.getElementById('th-limpeza');
//    if (thLimpeza) {
//        const algumAberto = materiaisAdicionados.some((_, i) => {
//            const c   = document.getElementById(`cel-limpeza-${i}`);
//            const inp = c && c.querySelector('input');
//            return inp && inp.style.display !== 'none';
//        });
//        thLimpeza.style.display = algumAberto ? '' : 'none';
//    }
//}

// ==================== ATUALIZAR CÁLCULOS (Consumo → KG) ====================
function atualizarCalclos(index) {
    const item     = materiaisAdicionados[index];
    const material = materiais.find(m => m.id == item.material_id);

    document.querySelectorAll(`[data-index="${index}"]`).forEach(inp => {
        item[inp.getAttribute('data-field')] = parseFloat(inp.value) || 0;
    });

    item.total = (item.turno_anterior || 0) + (item.entrada_turno || 0);
    if (material) {
        item.calculo_material = (item.consumo || 0) * parseFloat(material.peso_por_unidade || 0);
    }
    item.saldo = (item.total || 0) - (item.consumo || 0) - (item.limpeza || 0);

    const kgEl      = document.getElementById(`input-kg-${index}`);
    const consumoEl = document.getElementById(`input-consumo-${index}`);
    const totalEl   = document.getElementById(`input-total-${index}`);
    const saldoEl   = document.getElementById(`input-saldo-${index}`);

    if (item.consumo > 0) {
        item._modo_kg = false;
        if (kgEl)      { kgEl.value = item.calculo_material.toFixed(2); kgEl.setAttribute('readonly',''); kgEl.style.cursor='not-allowed'; kgEl.removeAttribute('onchange'); }
        if (consumoEl) { consumoEl.removeAttribute('readonly'); consumoEl.style.cursor=''; }
    } else {
        item._modo_kg = undefined;
        if (kgEl)      { kgEl.value='0'; kgEl.removeAttribute('readonly'); kgEl.style.cursor=''; kgEl.setAttribute('onchange',`atualizarPorKg(${index})`); }
        if (consumoEl) { consumoEl.removeAttribute('readonly'); consumoEl.style.cursor=''; }
    }

    if (totalEl) totalEl.value = item.total.toFixed(2);
    if (saldoEl) {
        saldoEl.value = item.saldo.toFixed(2);
        saldoEl.style.backgroundColor = item.saldo < 0 ? '#f8d7da' : '#d4edda';
        saldoEl.style.color           = item.saldo < 0 ? '#721c24' : 'inherit';
    }
    atualizarTotalKg();
}

// ==================== ATUALIZAR CÁLCULOS (KG → Consumo) ====================
function atualizarPorKg(index) {
    const item     = materiaisAdicionados[index];
    const material = materiais.find(m => m.id == item.material_id);

    const kgEl      = document.getElementById(`input-kg-${index}`);
    const consumoEl = document.getElementById(`input-consumo-${index}`);
    const totalEl   = document.getElementById(`input-total-${index}`);
    const saldoEl   = document.getElementById(`input-saldo-${index}`);

    const kgValue = parseFloat(kgEl ? kgEl.value : 0) || 0;
    item.calculo_material = kgValue;

    if (kgValue > 0) {
        item._modo_kg = true;
        const peso = material ? parseFloat(material.peso_por_unidade || 0) : 0;
        item.consumo = peso > 0 ? kgValue / peso : 0;
        if (consumoEl) { consumoEl.value = item.consumo.toFixed(2); consumoEl.setAttribute('readonly',''); consumoEl.style.backgroundColor='#fff'; consumoEl.style.cursor='not-allowed'; consumoEl.removeAttribute('onchange'); }
        if (kgEl) { kgEl.removeAttribute('readonly'); kgEl.style.cursor=''; }
    } else {
        item._modo_kg = undefined;
        item.consumo = 0;
        if (consumoEl) { consumoEl.value='0'; consumoEl.removeAttribute('readonly'); consumoEl.style.backgroundColor=''; consumoEl.style.cursor=''; consumoEl.setAttribute('onchange',`atualizarCalclos(${index})`); }
        if (kgEl) { kgEl.removeAttribute('readonly'); kgEl.style.cursor=''; }
    }

    item.total = (item.turno_anterior || 0) + (item.entrada_turno || 0);
    item.saldo = (item.total || 0) - (item.consumo || 0) - (item.limpeza || 0);

    if (totalEl) totalEl.value = item.total.toFixed(2);
    if (saldoEl) {
        saldoEl.value = item.saldo.toFixed(2);
        saldoEl.style.backgroundColor = item.saldo < 0 ? '#f8d7da' : '#d4edda';
        saldoEl.style.color           = item.saldo < 0 ? '#721c24' : 'inherit';
    }
    atualizarTotalKg();
}

// ==================== ADICIONAR MATERIAL ====================
function adicionarMaterial() {
    if (!controleAtual) {
        mostrarMensagem('Selecione data e turno primeiro', 'warning');
        return;
    }

    const jaIds     = materiaisAdicionados.map(i => String(i.material_id));
    const disponíveis = materiais.filter(m => !jaIds.includes(String(m.id)));

    if (disponíveis.length === 0) {
        mostrarMensagem('Todos os materiais já foram adicionados', 'info');
        return;
    }

    const select = document.getElementById('modal-material-select');
    select.innerHTML = '<option value="">Selecione um material</option>';
    disponíveis.forEach(m => {
        const opt = document.createElement('option');
        opt.value = m.id;
        opt.textContent = m.nome;
        select.appendChild(opt);
    });

    document.getElementById('modal-entrada-turno').value = 0;
    document.getElementById('modal-consumo').value       = 0;
    document.getElementById('modal-observacoes').value   = '';
    document.getElementById('modal-material').style.display = 'flex';
}

async function confirmarAdicionarMaterial() {
    const materialId   = document.getElementById('modal-material-select').value;
    const entradaTurno = parseFloat(document.getElementById('modal-entrada-turno').value) || 0;
    const consumo      = parseFloat(document.getElementById('modal-consumo').value) || 0;
    const observacoes  = document.getElementById('modal-observacoes').value;

    if (!materialId) { mostrarMensagem('Selecione um material', 'warning'); return; }

    const result  = await buscarSaldoAnterior(materialId);
    const saldoAnt = result.saldo;
    const material = materiais.find(m => m.id == materialId);
    const total    = saldoAnt + entradaTurno;
    const saldo    = total - consumo;
    const calcMat  = consumo * parseFloat(material ? material.peso_por_unidade || 0 : 0);

    materiaisAdicionados.push({
        material_id:      materialId,
        material_nome:    material ? material.nome : '',
        turno_anterior:   saldoAnt,
        entrada_turno:    entradaTurno,
        total,
        consumo,
        limpeza:          0,
        calculo_material: calcMat,
        saldo,
        observacoes
    });

    fecharModalMaterial();
    renderizarTabela();
    mostrarMensagem(`Material adicionado! Saldo anterior: ${saldoAnt.toFixed(2)}`, result.encontrado ? 'success' : 'info');
}

function fecharModalMaterial() {
    document.getElementById('modal-material').style.display = 'none';
}

// ==================== REMOVER MATERIAL ====================
function removerMaterial(index) {
    if (!confirm('Remover este material?')) return;
    const item = materiaisAdicionados[index];
    if (item.id) excluirRegistro(item.id);
    materiaisAdicionados.splice(index, 1);
    renderizarTabela();
}

async function excluirRegistro(id) {
    try {
        const resp = await fetch(`/api/extrusao/controle-consumo/${id}`, { method: 'DELETE' });
        const d    = await resp.json();
        if (d.success) mostrarMensagem('Registro excluído', 'success');
    } catch {
        mostrarMensagem('Erro ao excluir registro', 'error');
    }
}

// ==================== SALVAR TUDO ====================
async function salvarTudo() {
    if (!controleAtual) { mostrarMensagem('Selecione data e turno primeiro', 'warning'); return; }

    const negativos = materiaisAdicionados.filter(i => !i._ja_salvo && parseFloat(i.saldo) < 0);
    if (negativos.length > 0) {
        mostrarMensagem('Saldo negativo em: ' + negativos.map(i => i.material_nome).join(', '), 'error');
        return;
    }

    const parasSalvar = materiaisAdicionados.filter(i => !i._ja_salvo);

    if (parasSalvar.length === 0) { mostrarMensagem('Nenhum registro para salvar', 'warning'); return; }

    const btn = document.getElementById('btn-salvar-tudo');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Salvando...';

    const responsavel = document.getElementById('filtro-responsavel-ext').value;
    let sucessos = 0, erros = 0;

    for (const item of parasSalvar) {
        const payload = {
            material_id:    item.material_id,
            data:           controleAtual.data,
            turno:          controleAtual.turno,
            responsavel:    responsavel,
            turno_anterior: item.turno_anterior,
            entrada_turno:  item.entrada_turno,
            consumo:        item.consumo,
            limpeza:        item.limpeza || 0,
            observacoes:    item.observacoes || ''
        };

        try {
            const resp = await fetch('/api/extrusao/controle-consumo', {
                method:  'POST',
                headers: { 'Content-Type': 'application/json' },
                body:    JSON.stringify(payload)
            });
            const d = await resp.json();
            if (d.success) { sucessos++; if (d.data && d.data.id) item.id = d.data.id; }
            else { erros++; console.error('Erro:', d.error); }
        } catch { erros++; }
    }

    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-save"></i> Salvar Todos os Registros';

    mostrarMensagem(
        erros === 0 ? `${sucessos} registro(s) salvo(s) com sucesso!` : `${sucessos} salvo(s), ${erros} com erro`,
        erros === 0 ? 'success' : 'warning'
    );

    await carregarControle();
    carregarHistorico();
    carregarResumoTurnos();
}

// ==================== HISTÓRICO ====================
async function carregarHistorico() {
    const tbody = document.getElementById('tbody-historico');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="8" class="text-center"><i class="fas fa-spinner fa-spin"></i></td></tr>';

    try {
        const resp = await fetch('/api/extrusao/controle-consumo/historico?limite=10');
        const d    = await resp.json();

        if (!d.success || !d.data.length) {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">Nenhum lançamento</td></tr>';
            return;
        }

        tbody.innerHTML = d.data.map(row => {
            const saldo    = parseFloat(row.saldo || 0);
            const calculo  = parseFloat(row.calculo_material || 0);
            const hora     = row.criado_em ? row.criado_em.substring(11, 16) : '—';
            return `<tr>
                <td style="text-align:center;">${formatarData(row.data)}</td>
                <td style="text-align:center;">${hora}</td>
                <td><span class="badge badge-info">${row.turno}</span></td>
                <td>${row.responsavel || '—'}</td>
                <td>${row.material_nome || '—'}</td>
                <td style="text-align:right;">${parseFloat(row.turno_anterior||0).toFixed(2)}</td>
                <td style="text-align:right;font-weight:bold;">${parseFloat(row.consumo||0).toFixed(2)}</td>
                <td style="text-align:right;">${calculo.toFixed(2)}</td>
                <td style="text-align:right;font-weight:bold;color:${saldo<0?'#dc3545':'#28a745'}">${saldo.toFixed(2)}</td>
            </tr>`;
        }).join('');
    } catch {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-danger">Erro ao carregar</td></tr>';
    }
}

// ==================== UTILITÁRIOS ====================
function formatarData(dataStr) {
    return new Date(dataStr + 'T00:00:00').toLocaleDateString('pt-BR');
}

function mostrarMensagem(mensagem, tipo) { 
    const alerta = document.createElement('div');
    alerta.className = `alert alert-${tipo==='success'?'success':tipo==='error'?'danger':tipo==='warning'?'warning':'info'} alert-dismissible fade show`;
    alerta.style.cssText = 'position:fixed;top:80px;right:20px;z-index:9999;min-width:400px;';
    alerta.innerHTML = `${mensagem}<button type="button" class="close" onclick="this.parentElement.remove()"><span>&times;</span></button>`;
    document.body.appendChild(alerta);
    setTimeout(() => alerta.remove(), 10000);
}

window.onclick   = e => { if (e.target === document.getElementById('modal-material')) fecharModalMaterial(); };
window.onkeydown = e => { if (e.key === 'Escape') fecharModalMaterial(); };

// ==================== TOTAL KG DO TURNO ====================
function atualizarTotalKg() {
    const total = materiaisAdicionados.reduce((acc, i) => acc + (parseFloat(i.calculo_material) || 0), 0);
    const el = document.getElementById('total-kg-turno');
    if (el) el.textContent = total.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' kg';
}

// ==================== RESUMO POR TURNO EM KG ====================
async function carregarResumoTurnos() {
    const filtroDt = document.getElementById('filtro-data-ext');
    const container = document.getElementById('cards-turnos');
    if (!filtroDt || !container) return;
    const data = filtroDt.value;
    if (!data) { container.style.display = 'none'; return; }

    try {
        const resp = await fetch(`/api/extrusao/controle-consumo/resumo-turnos?data=${data}`);
        const d = await resp.json();
        if (!d.success) return;

        const turnos = { a: 'TURNO A', b: 'TURNO B', c: 'TURNO C' };
        for (const [letra, chave] of Object.entries(turnos)) {
            const info = d.data[chave] || { kg: 0, materiais: 0 };
            const consumo = info.kg || 0;
            const label = consumo > 0
                ? `${consumo.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} kg`
                : '— kg';
            document.getElementById(`card-consumo-${letra}`).textContent = label;
        }

        container.style.display = 'flex';
    } catch (e) {
        console.error('Erro ao carregar resumo turnos:', e);
    }
}

document.addEventListener('wheel', function (e) {
    if (document.activeElement && document.activeElement.type === 'number') {
        document.activeElement.blur();
    }
}, { passive: true });
