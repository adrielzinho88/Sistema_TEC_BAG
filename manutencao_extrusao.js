// ==================== CONFIGURAÇÃO ====================
const TOTAL_MAQUINAS = 250;
const LINHAS_POR_MAQUINA = { 1: 5, 2: 6, 3: 6, 5: 5, 6: 5 };
const ESTADOS = ['rodando', 'ruim', 'parada'];

// Bobinadeiras bloqueadas por falta de peças: { "maq_lado_pos": bloqueioObj }
const BOBINADEIRAS_BLOQUEADAS = {};

// Estado de todas as máquinas: { numMaquina: { grupos, idsGlobal } }
const ESTADO_MAQUINAS = {};

// Timers pendentes para registrar parada após 2 min: { key → timeoutId }
const PENDING_TIMERS = {};
// Registros ativos no banco (parada ou problema em curso): { key → registroId }
const ACTIVE_REGISTROS = {};

// ==================== INICIALIZAÇÃO ====================
document.addEventListener('DOMContentLoaded', () => {
  [1, 2, 3, 5, 6].forEach(criarMaquina);

  atualizarRelogio();
  setInterval(atualizarRelogio, 1000);

  carregarChamadosAbertos();
  sincronizarEstadoDoServidor();
  iniciarAtualizacaoAutomatica();
  carregarBloqueiosFaltaPecas();
  setInterval(carregarBloqueiosFaltaPecas, 30000);
});

// ==================== BLOQUEIOS FALTA DE PEÇAS ====================
async function carregarBloqueiosFaltaPecas() {
  try {
    const resp = await fetch('/api/extrusao/bloqueios-falta-pecas?ativo=true');
    const json = await resp.json();
    if (!json.success) return;

    Object.keys(BOBINADEIRAS_BLOQUEADAS).forEach(k => delete BOBINADEIRAS_BLOQUEADAS[k]);
    json.data.forEach(b => {
      const key = `${b.numero_maquina}_${b.lado}_${b.posicao}`;
      BOBINADEIRAS_BLOQUEADAS[key] = b;
    });

    atualizarVisuaisBloqueio();
  } catch (err) {
    console.warn('[Bloqueios] Falha ao carregar:', err);
  }
}

function atualizarVisuaisBloqueio() {
  // Remove classes antigas
  document.querySelectorAll('.maquina.bloqueada-falta-pecas')
    .forEach(c => c.classList.remove('bloqueada-falta-pecas'));

  // Agrupa bloqueios por máquina para o banner
  const porMaquina = {};
  Object.values(BOBINADEIRAS_BLOQUEADAS).forEach(b => {
    if (!porMaquina[b.numero_maquina]) porMaquina[b.numero_maquina] = [];
    porMaquina[b.numero_maquina].push(b);
  });

  [1, 2, 3, 5, 6].forEach(num => {
    const banner = document.getElementById(`m${num}_bloqueio_banner`);
    if (!banner) return;

    const bloqueiosDaMaq = porMaquina[num] || [];

    if (bloqueiosDaMaq.length === 0) {
      banner.style.display = 'none';
    } else {
      const lista = bloqueiosDaMaq.map(b =>
        `<strong>${b.codigo}</strong> (${b.lado === 'esq' ? 'Esq' : 'Dir'}) — ${b.motivo}`
      ).join('<br>');
      document.getElementById(`m${num}_bloqueio_motivo`).innerHTML = lista;
      document.getElementById(`m${num}_bloqueio_resp`).textContent =
        [...new Set(bloqueiosDaMaq.map(b => b.responsavel))].join(', ');
      banner.style.display = 'flex';
    }

    // Marca cards individuais
    bloqueiosDaMaq.forEach(b => {
      const card = document.querySelector(
        `.maquina[data-maq="${num}"][data-grupo="${b.lado}"][data-id="${b.posicao}"]`
      );
      if (card) card.classList.add('bloqueada-falta-pecas');
    });
  });
}

// ==================== HELPER: LETRA DA COLUNA ====================
function getLetraColuna(colIndex) {
  if (colIndex < 26) return String.fromCharCode(65 + colIndex);
  const primeiro = String.fromCharCode(65 + Math.floor((colIndex - 26) / 26));
  const segundo  = String.fromCharCode(65 + ((colIndex - 26) % 26));
  return primeiro + segundo;
}

// ==================== INICIALIZAR MÁQUINA ====================
function criarMaquina(num) {
  const p = `m${num}`;

  const grupos = {
    esq: {
      estado: {},
      nome:   'Lado Esquerdo',
      ids: {
        rodando: `${p}_esq_totalRodando`,
        ruim:    `${p}_esq_totalRuim`,
        parada:  `${p}_esq_totalParada`,
        total:   `${p}_esq_totalGeral`,
      },
    },
    dir: {
      estado: {},
      nome:   'Lado Direito',
      ids: {
        rodando: `${p}_dir_totalRodando`,
        ruim:    `${p}_dir_totalRuim`,
        parada:  `${p}_dir_totalParada`,
        total:   `${p}_dir_totalGeral`,
      },
    },
  };

  const idsGlobal = {
    rodando: `${p}_global_totalRodando`,
    ruim:    `${p}_global_totalRuim`,
    parada:  `${p}_global_totalParada`,
    total:   `${p}_global_totalGeral`,
  };

  ESTADO_MAQUINAS[num] = { grupos, idsGlobal };

  const linhas = LINHAS_POR_MAQUINA[num];
  criarGradeUnificada(num, grupos, idsGlobal, linhas);
  restaurarEstado(num, grupos);

  document.getElementById(`${p}_btnResetarEsq`).addEventListener('click', () => resetarGrupo(num, 'esq'));
  document.getElementById(`${p}_btnResetarDir`).addEventListener('click', () => resetarGrupo(num, 'dir'));
}

// ==================== GRADE UNIFICADA ====================
function criarGradeUnificada(num, grupos, idsGlobal, linhas) {
  const p    = `m${num}`;
  const grid = document.getElementById(`${p}_gridUnificado`);
  grid.innerHTML = '';

  const totalColunas = Math.ceil(TOTAL_MAQUINAS / linhas);
  // 90px para o rótulo de linha (ex. "ESQ 1") + colunas de máquinas
  const colTemplate  = `90px repeat(${totalColunas}, minmax(72px, 1fr))`;

  // ---- Cabeçalho compartilhado (letras A, B, C …) ----
  const cabecalho = document.createElement('div');
  cabecalho.classList.add('grid-linha');
  cabecalho.style.gridTemplateColumns = colTemplate;

  const celVazia = document.createElement('div');
  celVazia.classList.add('linha-label', 'label-vazio');
  cabecalho.appendChild(celVazia);

  for (let c = 0; c < totalColunas; c++) {
    const col = document.createElement('div');
    col.classList.add('col-label');
    col.textContent = getLetraColuna(c);
    cabecalho.appendChild(col);
  }
  grid.appendChild(cabecalho);

  // ---- Renderiza cada grupo ----
  [['esq', 'Lado Esquerdo', 'esq'], ['dir', 'Lado Direito', 'dir']].forEach(([chave, nome, cls]) => {
    const grupo = grupos[chave];

    // Separador com o nome do grupo
    const sep = document.createElement('div');
    sep.classList.add('separador-grupo', cls);
    sep.textContent = nome;
    grid.appendChild(sep);

    for (let r = 0; r < linhas; r++) {
      const linha = document.createElement('div');
      linha.classList.add('grid-linha');
      linha.style.gridTemplateColumns = colTemplate;

      // Rótulo da linha: indica o lado + número da linha
      const labelEl = document.createElement('div');
      labelEl.classList.add('linha-label');
      labelEl.innerHTML = `
        <span class="linha-label-lado">${chave === 'esq' ? 'ESQ' : 'DIR'}</span>
        <span>${r + 1}</span>
      `;
      linha.appendChild(labelEl);

      for (let c = 0; c < totalColunas; c++) {
        const id = c * linhas + r + 1;   // posição 1-250 (igual nos dois lados)

        if (id > TOTAL_MAQUINAS) {
          const vazia = document.createElement('div');
          vazia.classList.add('maquina-vazia');
          linha.appendChild(vazia);
          continue;
        }

        grupo.estado[id] = { estado: 'rodando', horaAlteracao: null };

        const card = document.createElement('div');
        card.classList.add('maquina', 'rodando');
        card.dataset.id    = id;
        card.dataset.grupo = chave;
        card.dataset.maq   = num;

        const codigo = `${getLetraColuna(c)}${r + 1}`;
        card.innerHTML = `
          <span class="maquina-codigo">${codigo}</span>
          <span class="maquina-numero">${String(id).padStart(3, '0')}</span>
          <span class="maquina-hora"></span>
        `;
        card.addEventListener('click', () => alternarEstado(num, chave, id, card));
        linha.appendChild(card);
      }

      grid.appendChild(linha);
    }

    atualizarResumo(num, chave);
  });
}

// ==================== LÓGICA DE ESTADO ====================
function alternarEstado(numMaq, chave, id, card) {
  const bloqueioKey = `${numMaq}_${chave}_${id}`;
  if (BOBINADEIRAS_BLOQUEADAS[bloqueioKey]) {
    const b = BOBINADEIRAS_BLOQUEADAS[bloqueioKey];
    alert(`Bobinadeira ${b.codigo} (Máq ${numMaq} — ${chave === 'esq' ? 'Esquerdo' : 'Direito'}) bloqueada por falta de peças.\n\nMotivo: ${b.motivo}\nRegistrado por: ${b.responsavel}\n\nContate o mecânico responsável.`);
    return;
  }

  const grupo        = ESTADO_MAQUINAS[numMaq].grupos[chave];
  const estadoAntes  = grupo.estado[id].estado;
  const proximo      = ESTADOS[(ESTADOS.indexOf(estadoAntes) + 1) % ESTADOS.length];
  const agora        = new Date();
  const codigo       = card.querySelector('.maquina-codigo').textContent;

  grupo.estado[id].estado        = proximo;
  grupo.estado[id].horaAlteracao = agora;

  card.classList.remove(...ESTADOS);
  card.classList.add(proximo);
  card.querySelector('.maquina-hora').textContent = formatarHora(agora);

  atualizarResumo(numMaq, chave);
  registrarAlteracao(numMaq, chave, id, codigo, estadoAntes, proximo, agora);
}

// ==================== REGISTRO NO BANCO ====================
// key único por bobinadeira: "numMaq_lado_posicao"
function chaveReg(numMaq, chave, id) { return `${numMaq}_${chave}_${id}`; }

function registrarAlteracao(numMaq, chave, id, codigo, estadoAntes, estadoNovo, agora) {
  const key = chaveReg(numMaq, chave, id);

  // ---- Saindo de 'parada' ou 'ruim': cancela timer ou finaliza registro ----
  if (estadoAntes === 'parada' || estadoAntes === 'ruim') {
    if (PENDING_TIMERS[key] !== undefined) {
      clearTimeout(PENDING_TIMERS[key]);
      delete PENDING_TIMERS[key];
    } else if (ACTIVE_REGISTROS[key] !== undefined) {
      finalizarRegistro(ACTIVE_REGISTROS[key], agora, USUARIO_ATUAL);
      delete ACTIVE_REGISTROS[key];
    } else {
      finalizarChamadoAberto(numMaq, chave, id, agora, USUARIO_ATUAL);
    }
  }

  // ---- Entrando em 'ruim': registra problema após 10 segundos ----
  if (estadoNovo === 'ruim') {
    const inicio = new Date(agora);
    PENDING_TIMERS[key] = setTimeout(() => {
      delete PENDING_TIMERS[key];
      criarRegistro(numMaq, chave, id, codigo, 'problema', inicio)
        .then(regId => {
          if (regId) {
            ACTIVE_REGISTROS[key] = regId;
            salvarEstado(numMaq);
          }
        });
    }, 10 * 1000);
  }

  // ---- Entrando em 'parada': registra parada após 10 segundos ----
  if (estadoNovo === 'parada') {
    const inicio = new Date(agora);
    PENDING_TIMERS[key] = setTimeout(() => {
      delete PENDING_TIMERS[key];
      criarRegistro(numMaq, chave, id, codigo, 'parada', inicio)
        .then(regId => {
          if (regId) {
            ACTIVE_REGISTROS[key] = regId;
            salvarEstado(numMaq);
          }
        });
    }, 10 * 1000);
  }

  salvarEstado(numMaq);
}

async function criarRegistro(numMaq, chave, id, codigo, tipo, inicio) {
  try {
    const resp = await fetch('/api/manutencao-extrusao/registrar', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        numero_maquina:  numMaq,
        lado:            chave,
        posicao:         id,
        codigo:          codigo,
        tipo_ocorrencia: tipo,
        inicio:          datetimeLocalISO(inicio),
      }),
    });
    const json = await resp.json();
    return json.success ? json.id : null;
  } catch (err) {
    console.warn('[Manutenção] Falha ao registrar:', err);
    return null;
  }
}

async function finalizarRegistro(registroId, fim, responsavel) {
  try {
    await fetch(`/api/manutencao-extrusao/finalizar/${registroId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fim: datetimeLocalISO(fim), responsavel: responsavel || '' }),
    });
  } catch (err) {
    console.warn('[Manutenção] Falha ao finalizar:', err);
  }
}

// Busca no banco o chamado aberto para essa bobinadeira e finaliza automaticamente
async function finalizarChamadoAberto(numMaq, chave, posicao, fim, responsavel) {
  try {
    const params = new URLSearchParams({
      numero_maquina: numMaq,
      lado: chave,
      em_curso: 'true',
      limit: '10',
    });
    const resp = await fetch('/api/manutencao-extrusao/historico?' + params.toString());
    const data = await resp.json();
    const abertos = (data.data || []).filter(r => r.posicao === posicao);
    for (const reg of abertos) {
      await finalizarRegistro(reg.id, fim, responsavel);
    }
  } catch (err) {
    console.warn('[Manutenção] Falha ao buscar/finalizar chamado aberto:', err);
  }
}

// ==================== PERSISTÊNCIA (localStorage) ====================
const LS_PREFIX = 'mnt_ext_';

/**
 * Salva o estado atual de uma máquina no localStorage.
 * Apenas posições não-rodando são gravadas (economia de espaço).
 * Também persiste o registroId do banco quando já foi criado.
 */
function salvarEstado(numMaq) {
  const { grupos } = ESTADO_MAQUINAS[numMaq];
  const salvo = {};
  ['esq', 'dir'].forEach(chave => {
    salvo[chave] = {};
    for (const [idStr, info] of Object.entries(grupos[chave].estado)) {
      if (info.estado !== 'rodando') {
        const key = chaveReg(numMaq, chave, Number(idStr));
        salvo[chave][idStr] = {
          estado:     info.estado,
          hora:       info.horaAlteracao ? datetimeLocalISO(info.horaAlteracao) : null,
          registroId: ACTIVE_REGISTROS[key] ?? null,
        };
      }
    }
  });
  localStorage.setItem(`${LS_PREFIX}m${numMaq}`, JSON.stringify(salvo));
}

/**
 * Restaura o estado de uma máquina a partir do localStorage.
 * Chamado logo após criarGradeUnificada(), quando os cards já existem no DOM.
 * Para posições em 'parada' sem registroId, reagenda o timer restante.
 */
function restaurarEstado(num, grupos) {
  const salvo = JSON.parse(localStorage.getItem(`${LS_PREFIX}m${num}`) || 'null');
  if (!salvo) return;

  const p = `m${num}`;

  ['esq', 'dir'].forEach(chave => {
    const grupo   = grupos[chave];
    const entradas = salvo[chave];
    if (!entradas) return;

    for (const [idStr, info] of Object.entries(entradas)) {
      const id   = Number(idStr);
      const hora = info.hora ? new Date(info.hora) : null;
      const key  = chaveReg(num, chave, id);

      if (!grupo.estado[id]) continue; // posição fora do range

      // Atualiza estado em memória
      grupo.estado[id].estado        = info.estado;
      grupo.estado[id].horaAlteracao = hora;

      // Restaura registroId ativo se existir
      if (info.registroId) ACTIVE_REGISTROS[key] = info.registroId;

      // Atualiza visual do card
      const card = document.querySelector(
        `#${p}_gridUnificado .maquina[data-grupo="${chave}"][data-id="${id}"]`
      );
      if (card) {
        card.classList.remove(...ESTADOS);
        card.classList.add(info.estado);
        if (hora && info.estado !== 'rodando') {
          card.querySelector('.maquina-hora').textContent = formatarHora(hora);
        }
      }

      // Estado sem registroId = página fechou antes do timer disparar; descarta e reseta
      const pendenteSemRegistro = (info.estado === 'parada' || info.estado === 'ruim') && !info.registroId;
      if (pendenteSemRegistro) {
        grupo.estado[id].estado        = 'rodando';
        grupo.estado[id].horaAlteracao = null;
        if (card) {
          card.classList.remove(...ESTADOS);
          card.classList.add('rodando');
          card.querySelector('.maquina-hora').textContent = '';
        }
      }
    }
  });

  // Atualiza resumos após restaurar
  ['esq', 'dir'].forEach(chave => atualizarResumo(num, chave));
}

// ==================== RESUMO POR GRUPO + GLOBAL ====================
function atualizarResumo(numMaq, chave) {
  const { grupos, idsGlobal } = ESTADO_MAQUINAS[numMaq];
  const grupo = grupos[chave];
  let rodando = 0, ruim = 0, parada = 0;

  for (const id in grupo.estado) {
    const e = grupo.estado[id].estado;
    if (e === 'rodando')     rodando++;
    else if (e === 'ruim')   ruim++;
    else if (e === 'parada') parada++;
  }

  document.getElementById(grupo.ids.rodando).textContent = rodando;
  document.getElementById(grupo.ids.ruim).textContent    = ruim;
  document.getElementById(grupo.ids.parada).textContent  = parada;
  document.getElementById(grupo.ids.total).textContent   = rodando + ruim + parada;

  atualizarResumoGlobal(numMaq);
}

function atualizarResumoGlobal(numMaq) {
  const { grupos, idsGlobal } = ESTADO_MAQUINAS[numMaq];
  let rodando = 0, ruim = 0, parada = 0;

  Object.values(grupos).forEach(grupo => {
    for (const id in grupo.estado) {
      const e = grupo.estado[id].estado;
      if (e === 'rodando')     rodando++;
      else if (e === 'ruim')   ruim++;
      else if (e === 'parada') parada++;
    }
  });

  document.getElementById(idsGlobal.rodando).textContent = rodando;
  document.getElementById(idsGlobal.ruim).textContent    = ruim;
  document.getElementById(idsGlobal.parada).textContent  = parada;
  document.getElementById(idsGlobal.total).textContent   = rodando + ruim + parada;
}

// ==================== RESETAR GRUPO ====================
function resetarGrupo(numMaq, chave) {
  const grupo = ESTADO_MAQUINAS[numMaq].grupos[chave];

  if (!confirm(`Resetar todas as máquinas do "${grupo.nome}" (Máquina ${numMaq}) para "Rodando"?`)) return;

  const p = `m${numMaq}`;
  document.querySelectorAll(`#${p}_gridUnificado .maquina[data-grupo="${chave}"]`).forEach(card => {
    const id = Number(card.dataset.id);
    grupo.estado[id].estado        = 'rodando';
    grupo.estado[id].horaAlteracao = null;

    card.classList.remove(...ESTADOS);
    card.classList.add('rodando');
    card.querySelector('.maquina-hora').textContent = '';
  });

  atualizarResumo(numMaq, chave);
  salvarEstado(numMaq);
}

// ==================== UTILITÁRIOS ====================
function atualizarRelogio() {
  const el = document.getElementById('dataHora');
  if (el) {
    el.textContent = new Date().toLocaleString('pt-BR', {
      weekday: 'long', year: 'numeric', month: 'long',
      day: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit',
    });
  }
}

function formatarHora(data) {
  return data.toLocaleTimeString('pt-BR', {
    hour: '2-digit', minute: '2-digit', second: '2-digit',
  });
}

// Retorna datetime local no formato YYYY-MM-DDTHH:MM:SS (sem UTC)
function datetimeLocalISO(d) {
  const dt = d || new Date();
  const p  = n => String(n).padStart(2, '0');
  return `${dt.getFullYear()}-${p(dt.getMonth()+1)}-${p(dt.getDate())}T${p(dt.getHours())}:${p(dt.getMinutes())}:${p(dt.getSeconds())}`;
}

// ==================== ATUALIZAÇÃO AUTOMÁTICA ====================

function iniciarAtualizacaoAutomatica() {
  setInterval(carregarChamadosAbertos, 30000);
  setInterval(sincronizarEstadoDoServidor, 10000);
}

// ==================== CHAMADOS ABERTOS ====================
async function carregarChamadosAbertos() {
  const grid  = document.getElementById('chamados-abertos-grid');
  const badge = document.getElementById('badge-chamados-count');
  if (!grid) return;

  try {
    const resp = await fetch('/api/manutencao-extrusao/historico?em_curso=true&limit=100');
    const data = await resp.json();
    const abertos = data.data || [];

    badge.textContent = abertos.length;

    if (abertos.length === 0) {
      grid.innerHTML = '<div class="loading-row" style="color:#16a34a"><i class="fas fa-check-circle"></i> Nenhum chamado aberto no momento.</div>';
      return;
    }

    const agora = Date.now();

    grid.innerHTML = abertos.map(r => {
      const ladoTexto = r.lado === 'esq' ? 'Esquerdo' : 'Direito';
      const tipoTexto = r.tipo_ocorrencia === 'parada' ? 'Parada' : 'Com Problema';
      const tipoClass = r.tipo_ocorrencia === 'parada' ? 'parada' : 'ruim';

      let duracao = '—';
      if (r.inicio) {
        const diffMs = agora - new Date(r.inicio).getTime();
        const mins   = Math.floor(diffMs / 60000);
        const horas  = Math.floor(mins / 60);
        duracao = horas > 0 ? `${horas}h ${mins % 60}min` : `${mins}min`;
      }

      return `
        <div class="maquina-parada-card">
          <div class="maquina-parada-header">
            <div class="maquina-numero">
              <i class="fas fa-exclamation-triangle"></i>
              Máq ${r.numero_maquina} — ${ladoTexto}
            </div>
            <div class="maquina-status status-parada">
              ${tipoTexto}
            </div>
          </div>
          <div class="maquina-parada-body">
            <div class="info-row">
              <i class="fas fa-grip-lines"></i>
              <span>Código: <strong>${r.codigo || '—'}</strong> · Posição: ${r.posicao}</span>
            </div>
            <div class="info-row">
              <i class="fas fa-hourglass-half"></i>
              <span>Parado há: <strong>${duracao}</strong></span>
            </div>
          </div>
        </div>
      `;
    }).join('');

  } catch (err) {
    console.warn('[Manutenção Extrusão] Falha ao carregar chamados abertos:', err);
    if (grid) grid.innerHTML = '<div class="loading-row" style="color:#dc2626"><i class="fas fa-times-circle"></i> Erro ao carregar chamados.</div>';
  }
}

async function sincronizarEstadoDoServidor() {
  try {
    const resp = await fetch('/api/manutencao-extrusao/historico?em_curso=true&limit=500');
    const data = await resp.json();
    const abertos = data.data || [];

    // Monta um Set das chaves que estão abertas no banco: "numMaq_lado_posicao"
    const abertosBanco = new Set(abertos.map(r => chaveReg(r.numero_maquina, r.lado, r.posicao)));

    // Para cada máquina renderizada, marca como parada se o banco tiver registro aberto
    // e ainda não estiver marcada localmente
    [1, 2, 3, 5, 6].forEach(num => {
      const estado = ESTADO_MAQUINAS[num];
      if (!estado) return;
      const p = `m${num}`;
      let mudou = false;

      ['esq', 'dir'].forEach(chave => {
        const grupo = estado.grupos[chave];
        for (const idStr in grupo.estado) {
          const id  = Number(idStr);
          const key = chaveReg(num, chave, id);
          const infoLocal = grupo.estado[id];

          // Banco tem registro aberto mas localmente está "rodando" → marcar como parada
          if (abertosBanco.has(key) && infoLocal.estado === 'rodando') {
            const card = document.querySelector(
              `#${p}_gridUnificado .maquina[data-grupo="${chave}"][data-id="${id}"]`
            );
            if (card) {
              const agora = new Date();
              infoLocal.estado        = 'parada';
              infoLocal.horaAlteracao = agora;
              card.classList.remove(...ESTADOS);
              card.classList.add('parada');
              card.querySelector('.maquina-hora').textContent = formatarHora(agora);
              mudou = true;
            }
          }

          // Banco NÃO tem registro aberto, localmente está "parada" ou "ruim" e sem timer pendente
          // → foi finalizado externamente (ex: página de histórico), volta para rodando
          const estaParadaOuRuim = infoLocal.estado === 'parada' || infoLocal.estado === 'ruim';
          if (!abertosBanco.has(key) && estaParadaOuRuim && !(key in PENDING_TIMERS)) {
            const card = document.querySelector(
              `#${p}_gridUnificado .maquina[data-grupo="${chave}"][data-id="${id}"]`
            );
            if (card) {
              infoLocal.estado        = 'rodando';
              infoLocal.horaAlteracao = null;
              card.classList.remove(...ESTADOS);
              card.classList.add('rodando');
              card.querySelector('.maquina-hora').textContent = '';
              delete ACTIVE_REGISTROS[key];
              mudou = true;
            }
          }
        }
        atualizarResumo(num, chave);
      });

      if (mudou) salvarEstado(num);
    });
  } catch (err) {
    console.warn('[Manutenção Extrusão] Falha ao sincronizar com servidor:', err);
  }
}

