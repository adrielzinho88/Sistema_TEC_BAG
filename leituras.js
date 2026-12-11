// JavaScript específico para a página de leituras
let maquinasData = [];
let operadoresData = [];
let produtosData = [];
let metasCache = {}; // Cache para evitar múltiplas requisições
let tiposTecidosMap = {};
let tiposTecidosList = [];

function normalizeTipoKey(value) {
    return String(value || '')
        .trim()
        .toUpperCase()
        .replace(/[^A-Z0-9]/g, '');
}

// Função auxiliar para formatar datas
function formatDate(dateString) {
    if (!dateString) return '--/--/----';
    
    try {
        const date = new Date(dateString);
        const day = String(date.getDate()).padStart(2, '0');
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const year = date.getFullYear();
        return `${day}/${month}/${year}`;
    } catch (e) {
        return dateString;
    }
}

function formatTipoTecidoLabel(tipoTecido) {
    if (!tipoTecido) return '';
    const normalizado = normalizeTipoKey(tipoTecido);
    return tiposTecidosMap[normalizado] || tipoTecido;
}

async function loadTiposTecidosAtivos() {
    try {
        const setor = window.PAGE_SETOR || '';
        const url = setor
            ? `/tipos-tecidos/ativos?setor=${encodeURIComponent(setor)}`
            : '/tipos-tecidos/ativos';
        const response = await apiRequest(url);
        const tipos = response && response.data ? response.data : [];
        tiposTecidosList = tipos;
        tiposTecidosMap = tipos.reduce((acc, tipo) => {
            if (tipo.nome) acc[normalizeTipoKey(tipo.nome)] = tipo.nome;
            if (tipo.codigo) acc[normalizeTipoKey(tipo.codigo)] = tipo.nome || tipo.codigo;
            return acc;
        }, {});
    } catch (error) {
        console.error('Erro ao carregar tipos de tecidos:', error);
        tiposTecidosMap = {};
    }
}

// Função para buscar meta de produção da API
async function buscarMetaProducao(turno, tipoTecido, gramatura = null, largura = null) {
    // Criar chave de cache com todos os parâmetros
    const cacheKey = `${turno}_${tipoTecido}_${gramatura}_${largura}`;
    
    // Verificar se já está em cache
    if (metasCache[cacheKey]) {
        console.log('Meta obtida do cache:', metasCache[cacheKey]);
        return metasCache[cacheKey];
    }
    
    try {
        let url = `/metas/buscar?turno=${encodeURIComponent(turno)}&tipo_tecido=${encodeURIComponent(tipoTecido)}`;
        
        // Adicionar gramatura se fornecida
        if (gramatura) {
            url += `&gramatura=${encodeURIComponent(gramatura)}`;
        }
        
        // Adicionar largura se fornecida
        if (largura) {
            url += `&largura=${encodeURIComponent(largura)}`;
        }
        
        console.log('Buscando meta com:', { turno, tipoTecido, gramatura, largura });
        const response = await apiRequest(url);
        
        if (response.success && response.data) {
            metasCache[cacheKey] = response.data;
            console.log('Meta obtida da API e armazenada em cache:', response.data);
            return response.data;
        } else {
            console.warn('Nenhuma meta cadastrada para', { turno, tipoTecido, gramatura, largura });
            return null;
        }
    } catch (error) {
        console.error('Erro ao buscar meta:', error);
        return null;
    }
}

document.addEventListener('DOMContentLoaded', function() {
    initializeLeituras();
});

async function initializeLeituras() {
    console.log('Inicializando página de leituras...');
    
    setupLeituraContador();
    await loadTiposTecidosAtivos();
    await loadProdutosList();
    await loadMaquinasList();
    await loadOperadoresList();
    loadHistoricoLeituras();
    setupEventListeners();
    
    console.log('Página de leituras inicializada!');
}
function setupEventListeners() {
    // Formulário de leitura de contador (salvar todas)
    const leituraForm = document.getElementById('leitura-contador-form');
    if (leituraForm) {
        leituraForm.addEventListener('submit', handleLeiturasSubmit);
        
        // Prevenir submit ao pressionar Enter em inputs da tabela
        leituraForm.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.target.closest('.leituras-tabela')) {
                // Se Enter foi pressionado dentro da tabela, não submeter
                if (e.target.tagName !== 'BUTTON') {
                    e.preventDefault();
                }
            }
        });
    }

    // Select de turno - filtrar operadores quando turno mudar
    const turnoSelect = document.getElementById('leitura-turno');
    if (turnoSelect) {
        turnoSelect.addEventListener('change', (event) => {
            handleTurnoChange(event);
            recalcularTodasLinhas();
        });
    }
    
    const limparButton = document.getElementById('limpar-leituras');
    if (limparButton) {
        limparButton.addEventListener('click', () => limparLeiturasTabela());
    }
}

function setupLeituraContador() {
    console.log('Configurando leitura de contador...');
    
    // Definir data atual
    const dataLeituraInput = document.getElementById('data-leitura');
    if (dataLeituraInput && !dataLeituraInput.value) {
        const hoje = dataLocalISO();
        dataLeituraInput.value = hoje;
    }
    
    // Definir hora atual
    const horaLeituraInput = document.getElementById('hora-leitura');
    if (horaLeituraInput && !horaLeituraInput.value) {
        const agora = new Date();
        const hora = String(agora.getHours()).padStart(2, '0');
        const minuto = String(agora.getMinutes()).padStart(2, '0');
        horaLeituraInput.value = `${hora}:${minuto}`;
    }
}

async function loadMaquinasList() {
    console.log('Carregando lista de máquinas...');
    
    try {
        const setor = window.PAGE_SETOR || '';
        const url = setor ? `/maquinas?setor=${encodeURIComponent(setor)}` : '/maquinas';
        const response = await apiRequest(url);

        // Suporta resposta no formato { success: true, data: [...] } ou um array direto
        const maquinas = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        maquinasData = maquinas;
        renderMaquinasTable(maquinas);
        console.log('Máquinas carregadas:', maquinas.length);
    } catch (error) {
        console.error('Erro ao carregar máquinas:', error);
        console.log('Usando lista vazia como fallback');
        renderMaquinasTable([]);
    }
}

function renderMaquinasTable(maquinas) {
    const tabelaBody = document.getElementById('leituras-tabela-body');
    if (!tabelaBody) return;

    const maquinasOrdenadas = ordenarMaquinas(maquinas);

    if (!maquinasOrdenadas.length) {
        tabelaBody.innerHTML = `
            <tr class="table-empty">
                <td colspan="13">Nenhum tear cadastrado.</td>
            </tr>
        `;
        return;
    }

    tabelaBody.innerHTML = '';

    maquinasOrdenadas.forEach(maquina => {
        const row = criarLinhaLeitura(maquina);
        tabelaBody.appendChild(row);
        const turnoSelecionado = document.getElementById('leitura-turno')?.value || '';
        carregarUltimaLeituraLinha(row, maquina, turnoSelecionado);
    });
}

function ordenarMaquinas(maquinas) {
    const extrairNumero = (valor) => {
        const texto = String(valor || '');
        const match = texto.match(/\d+/);
        return match ? parseInt(match[0], 10) : Number.MAX_SAFE_INTEGER;
    };

    return [...maquinas].sort((a, b) => {
        const aNum = extrairNumero(a.codigo || a.nome);
        const bNum = extrairNumero(b.codigo || b.nome);
        if (aNum !== bNum) return aNum - bNum;
        return String(a.codigo || a.nome || '').localeCompare(String(b.codigo || b.nome || ''));
    });
}

function criarLinhaLeitura(maquina) {
    const row = document.createElement('tr');
    row.className = 'leitura-row';
    row.dataset.maquinaId = maquina.id;
    row.dataset.leituraAnterior = '0';
    row.dataset.metaKey = '';
    row.dataset.metaValue = '';

    const tearCell = document.createElement('td');
    const tearLabel = maquina.codigo || maquina.nome || `#${maquina.id}`;
    const tearExtra = maquina.nome && maquina.codigo && maquina.nome !== maquina.codigo
        ? `<div class="text-muted">${maquina.nome}</div>`
        : '';
    tearCell.innerHTML = `<strong>${tearLabel}</strong>${tearExtra}`;

    const operadorCell = document.createElement('td');
    const operadorSelectLinha = document.createElement('select');
    operadorSelectLinha.className = 'leitura-input operador-select-linha';
    preencherOperadoresLinhaSelect(operadorSelectLinha, document.getElementById('leitura-turno')?.value || '');
    operadorCell.appendChild(operadorSelectLinha);

    const treinamentoCell = document.createElement('td');
    treinamentoCell.className = 'text-center';
    const treinamentoLabel = document.createElement('label');
    treinamentoLabel.className = 'training-toggle-label training-toggle-label-inline';
    const treinamentoCheckbox = document.createElement('input');
    treinamentoCheckbox.type = 'checkbox';
    treinamentoCheckbox.className = 'training-checkbox em-treinamento-linha';
    treinamentoCheckbox.checked = false;

    const treinamentoSwitch = document.createElement('span');
    treinamentoSwitch.className = 'training-toggle-switch';
    const treinamentoSlider = document.createElement('span');
    treinamentoSlider.className = 'training-toggle-slider';
    treinamentoSwitch.appendChild(treinamentoSlider);

    treinamentoLabel.appendChild(treinamentoCheckbox);
    treinamentoLabel.appendChild(treinamentoSwitch);
    treinamentoCell.appendChild(treinamentoLabel);

    const urdumeiroCell = document.createElement('td');
    const urdumeiroSelect = document.createElement('select');
    urdumeiroSelect.className = 'leitura-input urdumeiro-select';
    preencherUrdumeirosSelect(urdumeiroSelect, document.getElementById('leitura-turno')?.value || '');
    urdumeiroCell.appendChild(urdumeiroSelect);

    const coringaCell = document.createElement('td');
    const coringaSelect = document.createElement('select');
    coringaSelect.className = 'leitura-input coringa-select';
    preencherCoringasSelect(coringaSelect, document.getElementById('leitura-turno')?.value || '');
    coringaCell.appendChild(coringaSelect);

    const tipoCell = document.createElement('td');
    const tipoSelect = document.createElement('select');
    tipoSelect.className = 'leitura-input tipo-tecido-select';
    preencherTiposTecidoSelect(tipoSelect, maquina);
    tipoCell.appendChild(tipoSelect);

    const anteriorCell = document.createElement('td');
    const anteriorSpan = document.createElement('span');
    anteriorSpan.className = 'leitura-output leitura-anterior';
    anteriorSpan.textContent = '--';
    anteriorCell.appendChild(anteriorSpan);

    const atualCell = document.createElement('td');
    const atualInput = document.createElement('input');
    atualInput.type = 'text';
    atualInput.className = 'leitura-input leitura-atual-input';
    atualInput.placeholder = '0';
    atualInput.inputMode = 'decimal';
    atualCell.appendChild(atualInput);

    const metrosCell = document.createElement('td');
    const metrosSpan = document.createElement('span');
    metrosSpan.className = 'leitura-output producao-metros';
    metrosSpan.textContent = '--';
    metrosCell.appendChild(metrosSpan);

    const gramaturaCell = document.createElement('td');
    const gramaturaSelect = document.createElement('select');
    gramaturaSelect.className = 'leitura-input gramatura-select';
    preencherGramaturasSelect(gramaturaSelect, maquina, tipoSelect.value);
    gramaturaCell.appendChild(gramaturaSelect);

    const larguraCell = document.createElement('td');
    const larguraSelect = document.createElement('input');
    larguraSelect.type = 'text';
    larguraSelect.className = 'leitura-input largura-select';
    larguraSelect.placeholder = 'Ex: 2,10';
    larguraSelect.inputMode = 'decimal';
    larguraCell.appendChild(larguraSelect);

    const kgCell = document.createElement('td');
    const kgSpan = document.createElement('span');
    kgSpan.className = 'leitura-output producao-kg';
    kgSpan.textContent = '--';
    kgCell.appendChild(kgSpan);

    const eficienciaCell = document.createElement('td');
    const eficienciaSpan = document.createElement('span');
    eficienciaSpan.className = 'leitura-output eficiencia';
    eficienciaSpan.textContent = '--';
    eficienciaCell.appendChild(eficienciaSpan);

    const statusCell = document.createElement('td');
    const statusSpan = document.createElement('span');
    statusSpan.className = 'status-pill status-pending';
    statusSpan.textContent = 'Pendente';
    statusCell.appendChild(statusSpan);

    row.appendChild(tearCell);
    row.appendChild(operadorCell);
    row.appendChild(treinamentoCell);
    row.appendChild(urdumeiroCell);
    row.appendChild(coringaCell);
    row.appendChild(tipoCell);
    row.appendChild(anteriorCell);
    row.appendChild(atualCell);
    row.appendChild(metrosCell);
    row.appendChild(gramaturaCell);
    row.appendChild(larguraCell);
    row.appendChild(kgCell);
    row.appendChild(eficienciaCell);
    row.appendChild(statusCell);

    const marcarPendente = () => marcarLinhaPendente(row);

    // Função auxiliar para mover para próxima linha ao pressionar Enter
    const moverParaProximaLinha = (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            
            const todasLinhas = Array.from(document.querySelectorAll('.leitura-row'));
            const indexAtual = todasLinhas.indexOf(row);
            
            if (indexAtual < todasLinhas.length - 1) {
                const proximaLinha = todasLinhas[indexAtual + 1];
                const proximoInput = proximaLinha.querySelector('.leitura-atual-input');
                if (proximoInput) {
                    proximoInput.focus();
                    proximoInput.select();
                }
            }
        }
    };

    atualInput.addEventListener('input', () => {
        marcarPendente();
        atualizarCalculosLinha(row);
    });
    
    // Evento Enter no input de leitura atual
    atualInput.addEventListener('keydown', moverParaProximaLinha);
    
    // Evento Enter no input de largura
    larguraSelect.addEventListener('keydown', moverParaProximaLinha);
    
    treinamentoCheckbox.addEventListener('change', () => {
        marcarPendente();
    });
    gramaturaSelect.addEventListener('change', () => {
        marcarPendente();
        atualizarCalculosLinha(row);
    });
    larguraSelect.addEventListener('input', () => {
        marcarPendente();
        atualizarCalculosLinha(row);
    });
    tipoSelect.addEventListener('change', () => {
        marcarPendente();
        preencherGramaturasSelect(gramaturaSelect, maquina, tipoSelect.value);
        atualizarCalculosLinha(row);
    });

    return row;
}

function funcaoNormalizadaColaborador(colaborador) {
    return String(colaborador?.funcao || '')
        .trim()
        .toUpperCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '');
}

function turnoNormalizado(valor) {
    return String(valor || '')
        .trim()
        .toUpperCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '');
}

function operadoresPodemAtuarEmQualquerTurno() {
    return turnoNormalizado(window.PAGE_SETOR) === 'SUPRA';
}

function funcaoEhUrdumeiro(funcao) {
    return funcao.includes('TECELAO') || funcao.includes('URDUMEIRO') || funcao === 'CORINGA';
}

function funcaoEhOperador(funcao) {
    return funcao.includes('TECELAO') || funcao.includes('OPERADOR') || funcao.includes('URDUMEIRO') || funcao === 'CORINGA' || funcao === 'COLABORADOR';
}

function funcaoEhCoringa(funcao) {
    return funcao === 'CORINGA' || funcao.includes('URDUMEIRO') || funcao.includes('TECELAO');
}

function obterUrdumeirosFiltrados(turnoSelecionado = '') {
    const urdumeiros = (operadoresData || []).filter(colaborador => {
        const funcao = funcaoNormalizadaColaborador(colaborador);
        return funcaoEhUrdumeiro(funcao);
    });

    if (!turnoSelecionado || operadoresPodemAtuarEmQualquerTurno()) return urdumeiros;

    const turnoRef = turnoNormalizado(turnoSelecionado);

    return urdumeiros.filter(colaborador => {
        const turno = turnoNormalizado(colaborador.turno);
        return turno === turnoRef;
    });
}

function obterCoringasFiltrados(turnoSelecionado = '') {
    const coringas = (operadoresData || []).filter(colaborador => {
        const funcao = funcaoNormalizadaColaborador(colaborador);
        return funcaoEhCoringa(funcao);
    });

    if (!turnoSelecionado || operadoresPodemAtuarEmQualquerTurno()) return coringas;

    const turnoRef = turnoNormalizado(turnoSelecionado);

    return coringas.filter(colaborador => {
        const turno = turnoNormalizado(colaborador.turno);
        return turno === turnoRef;
    });
}

function obterOperadoresFiltrados(turnoSelecionado = '') {
    const operadores = (operadoresData || []).filter(colaborador => {
        const funcao = funcaoNormalizadaColaborador(colaborador);
        return funcaoEhOperador(funcao);
    });

    if (!turnoSelecionado || operadoresPodemAtuarEmQualquerTurno()) return operadores;

    const turnoRef = turnoNormalizado(turnoSelecionado);

    return operadores.filter(colaborador => {
        const turno = turnoNormalizado(colaborador.turno);
        return !turno || turno === turnoRef;
    });
}

function preencherOperadoresLinhaSelect(select, turnoSelecionado = '') {
    if (!select) return;

    const selecionadoAtual = select.value;
    const operadores = obterOperadoresFiltrados(turnoSelecionado);

    select.innerHTML = '<option value="">Selecione</option>';

    operadores.forEach(colaborador => {
        const option = document.createElement('option');
        option.value = colaborador.id;
        option.textContent = colaborador.nome_completo || colaborador.username || `#${colaborador.id}`;
        select.appendChild(option);
    });

    if (selecionadoAtual && Array.from(select.options).some(option => option.value == selecionadoAtual)) {
        select.value = selecionadoAtual;
    }
}

function atualizarSelectsOperadorNasLinhas() {
    const turnoSelecionado = document.getElementById('leitura-turno')?.value || '';
    document.querySelectorAll('.operador-select-linha').forEach(select => {
        preencherOperadoresLinhaSelect(select, turnoSelecionado);
    });
}

function preencherUrdumeirosSelect(select, turnoSelecionado = '') {
    if (!select) return;

    const selecionadoAtual = select.value;
    const urdumeiros = obterUrdumeirosFiltrados(turnoSelecionado);

    select.innerHTML = '<option value="">Selecione</option>';

    urdumeiros.forEach(colaborador => {
        const option = document.createElement('option');
        option.value = colaborador.id;
        option.textContent = colaborador.nome_completo || colaborador.username || `#${colaborador.id}`;
        select.appendChild(option);
    });

    if (selecionadoAtual && Array.from(select.options).some(option => option.value == selecionadoAtual)) {
        select.value = selecionadoAtual;
    }
}

function atualizarSelectsUrdumeiroNasLinhas() {
    const turnoSelecionado = document.getElementById('leitura-turno')?.value || '';
    document.querySelectorAll('.urdumeiro-select').forEach(select => {
        preencherUrdumeirosSelect(select, turnoSelecionado);
    });
}

function preencherCoringasSelect(select, turnoSelecionado = '') {
    if (!select) return;

    const selecionadoAtual = select.value;
    const coringas = obterCoringasFiltrados(turnoSelecionado);

    select.innerHTML = '<option value="">Selecione</option>';

    coringas.forEach(colaborador => {
        const option = document.createElement('option');
        option.value = colaborador.id;
        option.textContent = colaborador.nome_completo || colaborador.username || `#${colaborador.id}`;
        select.appendChild(option);
    });

    if (selecionadoAtual && Array.from(select.options).some(option => option.value == selecionadoAtual)) {
        select.value = selecionadoAtual;
    }
}

function atualizarSelectsCoringaNasLinhas() {
    const turnoSelecionado = document.getElementById('leitura-turno')?.value || '';
    document.querySelectorAll('.coringa-select').forEach(select => {
        preencherCoringasSelect(select, turnoSelecionado);
    });
}

function preencherTiposTecidoSelect(select, maquina) {
    const suportados = maquina.tipos_suportados
        ? maquina.tipos_suportados.split(',').map(t => normalizeTipoKey(t)).filter(t => t)
        : [];

    const tiposFiltrados = suportados.length
        ? tiposTecidosList.filter(tipo => {
            const nome = normalizeTipoKey(tipo.nome || '');
            const codigo = normalizeTipoKey(tipo.codigo || '');
            return suportados.includes(nome) || suportados.includes(codigo);
        })
        : tiposTecidosList;

    select.innerHTML = '<option value="">Selecione</option>';

    tiposFiltrados.forEach(tipo => {
        const option = document.createElement('option');
        option.value = tipo.nome;
        option.textContent = tipo.nome;
        select.appendChild(option);
    });

    if (maquina.tipo_maquina) {
        const candidato = tiposFiltrados.find(tipo => normalizeTipoKey(tipo.nome) === normalizeTipoKey(maquina.tipo_maquina));
        if (candidato) {
            select.value = candidato.nome;
        }
    }

    if (!select.value && tiposFiltrados.length === 1) {
        select.value = tiposFiltrados[0].nome;
    }
}

function obterGramaturasMaquina(maquina, tipoTecido) {
    let gramaturas = [];

    if (maquina.gramaturas_suportadas) {
        gramaturas = maquina.gramaturas_suportadas
            .split(',')
            .map(g => parseFloat(g.trim()))
            .filter(g => !isNaN(g));
    } else if (produtosData && produtosData.length > 0) {
        gramaturas = [...new Set(
            produtosData
                .filter(p => p.gramatura)
                .map(p => parseFloat(p.gramatura))
        )];
    }

    if (gramaturas.length === 0) {
        gramaturas = [0.16, 0.19, 0.20, 0.22, 0.23, 0.236, 0.24];
    }

    return gramaturas.sort((a, b) => a - b);
}

function preencherGramaturasSelect(select, maquina, tipoTecido) {
    const valorAtual = select.value;
    const gramaturas = obterGramaturasMaquina(maquina, tipoTecido);

    select.innerHTML = '<option value="">Selecione</option>';

    gramaturas.forEach(gram => {
        const option = document.createElement('option');
        const valor = String(gram).replace('.', ',');
        option.value = valor;
        option.textContent = `${valor} Gr`;
        select.appendChild(option);
    });

    if (valorAtual && gramaturas.includes(parseFloat(String(valorAtual).replace(',', '.')))) {
        select.value = valorAtual;
    }
}

function preencherLargurasSelect(select) {
    const larguras = [1.2, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.6, 3.6, 3.8, 4.0, 4.1];
    select.innerHTML = '<option value="">Selecione</option>';
    larguras.forEach(largura => {
        const option = document.createElement('option');
        const valor = String(largura).replace('.', ',');
        option.value = valor;
        option.textContent = valor;
        select.appendChild(option);
    });
}

function parseNumeroInput(valor) {
    if (valor === null || valor === undefined || valor === '') return NaN;
    if (typeof valor === 'number') return Number.isFinite(valor) ? valor : NaN;

    let texto = String(valor).trim();
    if (!texto) return NaN;

    texto = texto.replace(/\s/g, '');

    const temPonto = texto.includes('.');
    const temVirgula = texto.includes(',');

    if (temPonto && temVirgula) {
        texto = texto.replace(/\./g, '').replace(',', '.');
    } else if (temVirgula) {
        texto = texto.replace(',', '.');
    } else if (temPonto) {
        const formatoMilhar = /^\d{1,3}(\.\d{3})+$/.test(texto);
        if (formatoMilhar) {
            texto = texto.replace(/\./g, '');
        }
    }

    const parsed = parseFloat(texto);
    return Number.isFinite(parsed) ? parsed : NaN;
}

function formatarNumero(valor, casas = 0) {
    if (!Number.isFinite(valor)) return '--';
    return valor.toLocaleString('pt-BR', {
        minimumFractionDigits: casas,
        maximumFractionDigits: casas
    });
}

function marcarLinhaStatus(row, status, texto) {
    const statusSpan = row.querySelector('.status-pill');
    if (!statusSpan) return;
    statusSpan.classList.remove('status-pending', 'status-success', 'status-error');
    statusSpan.classList.add(`status-${status}`);
    statusSpan.textContent = texto;
}

function marcarLinhaPendente(row) {
    marcarLinhaStatus(row, 'pending', 'Pendente');
}

function marcarLinhaSucesso(row) {
    marcarLinhaStatus(row, 'success', 'Ok');
}

function marcarLinhaErro(row, texto = 'Erro') {
    marcarLinhaStatus(row, 'error', texto);
}

// Função removida - usando versão completa abaixo que suporta turno

// Função removida - usando versão completa abaixo que não é async

function recalcularTodasLinhas() {
    const linhas = document.querySelectorAll('.leitura-row');
    linhas.forEach(linha => atualizarCalculosLinha(linha));
}

function limparLeiturasTabela() {
    const linhas = document.querySelectorAll('.leitura-row');
    linhas.forEach(linha => {
        const atualInput = linha.querySelector('.leitura-atual-input');
        const metrosSpan = linha.querySelector('.producao-metros');
        const kgSpan = linha.querySelector('.producao-kg');
        const eficienciaSpan = linha.querySelector('.eficiencia');

        if (atualInput) atualInput.value = '';
        if (metrosSpan) metrosSpan.textContent = '--';
        if (kgSpan) kgSpan.textContent = '--';
        if (eficienciaSpan) eficienciaSpan.textContent = '--';
        marcarLinhaPendente(linha);
    });
}

async function handleLeiturasSubmit(event) {
    event.preventDefault();

    const operador = document.getElementById('operador-leitura')?.value || '';
    const turno = document.getElementById('leitura-turno')?.value || '';
    const dataLeitura = document.getElementById('data-leitura')?.value || '';
    const horaLeitura = document.getElementById('hora-leitura')?.value || '';
    const emTreinamento = document.getElementById('em-treinamento-leitura')?.checked || false;

    if (!operador || !turno || !dataLeitura) {
        showError('Preencha operador, turno e data da leitura.');
        return;
    }

    const linhas = Array.from(document.querySelectorAll('.leitura-row'));
    const leituras = [];
    let encontrouErro = false;

    linhas.forEach(linha => {
        const leituraAtualInput = linha.querySelector('.leitura-atual-input');
        if (!leituraAtualInput || !leituraAtualInput.value.trim()) return;

        const leituraAtual = parseNumeroInput(leituraAtualInput.value);
        const leituraAnterior = parseNumeroInput(linha.dataset.leituraAnterior) || 0;

        if (!Number.isFinite(leituraAtual) || leituraAtual <= 0) {
            marcarLinhaErro(linha, 'Leitura inválida');
            encontrouErro = true;
            return;
        }

        if (leituraAtual < leituraAnterior) {
            marcarLinhaErro(linha, 'Leitura menor');
            encontrouErro = true;
            return;
        }

        const tipoTecido = linha.querySelector('.tipo-tecido-select')?.value || '';
        const gramatura = parseNumeroInput(linha.querySelector('.gramatura-select')?.value);
        const largura = parseNumeroInput(linha.querySelector('.largura-select')?.value);
        const urdumeiro = linha.querySelector('.urdumeiro-select')?.value || '';
        const coringa = linha.querySelector('.coringa-select')?.value || '';

        const payload = {
            maquina: linha.dataset.maquinaId,
            setor: window.PAGE_SETOR || undefined,
            leitura_atual: leituraAtual,
            turno,
            data_leitura: dataLeitura,
            hora_leitura: horaLeitura || undefined,
            funcionario: operador,
            em_treinamento: emTreinamento
        };

        if (urdumeiro) payload.urdumeiro = urdumeiro;
        if (coringa) payload.coringa = coringa;

        if (tipoTecido) payload.tipo_tecido = tipoTecido;
        if (Number.isFinite(gramatura)) payload.gramatura = gramatura;
        if (Number.isFinite(largura)) payload.largura = largura;

        leituras.push({ row: linha, payload });
    });

    if (encontrouErro) {
        showError('Ajuste as leituras destacadas antes de salvar.');
        return;
    }

    if (leituras.length === 0) {
        showError('Informe pelo menos uma leitura atual para salvar.');
        return;
    }

    const resultados = await Promise.allSettled(
        leituras.map(item => apiRequest('/leituras', {
            method: 'POST',
            body: JSON.stringify(item.payload)
        }))
    );

    let sucesso = 0;
    let falhas = 0;

    for (let index = 0; index < resultados.length; index += 1) {
        const resultado = resultados[index];
        const { row } = leituras[index];

        if (resultado.status === 'fulfilled' && resultado.value && resultado.value.success) {
            sucesso += 1;
            marcarLinhaSucesso(row);
            const atualInput = row.querySelector('.leitura-atual-input');
            if (atualInput) atualInput.value = '';
            const turnoAtual = document.getElementById('leitura-turno')?.value || '';
            await carregarUltimaLeituraLinha(row, maquinasData.find(m => String(m.id) === String(row.dataset.maquinaId)) || {}, turnoAtual);
        } else {
            falhas += 1;
            const mensagem = resultado.status === 'fulfilled'
                ? (resultado.value?.error || 'Erro ao salvar')
                : (resultado.reason?.message || 'Erro ao salvar');
            marcarLinhaErro(row, 'Erro');
            console.error('Erro ao salvar leitura:', mensagem);
        }
    }

    if (sucesso > 0) {
        showSuccess(`Leituras salvas: ${sucesso}.`);
        await loadHistoricoLeituras();
    }

    if (falhas > 0) {
        showError(`Falha ao salvar ${falhas} leitura(s).`);
    }
}

function marcarLinhaPendente(row) {
    setStatusLinha(row, 'Pendente', 'pending');
}

function setStatusLinha(row, texto, statusClass) {
    const statusSpan = row.querySelector('.status-pill');
    if (!statusSpan) return;
    statusSpan.textContent = texto;
    statusSpan.className = `status-pill status-${statusClass}`;
}

function selecionarOpcaoNumerica(select, valor) {
    if (!select || !Number.isFinite(valor)) return;
    const opcao = Array.from(select.options).find((option) => {
        const optionValue = parseNumeroInput(option.value);
        return Number.isFinite(optionValue) && Math.abs(optionValue - valor) < 0.0001;
    });
    if (opcao) {
        select.value = opcao.value;
    }
}

function preencherDadosUltimoLancamentoLinha(row, maquina, leitura) {
    if (!leitura || leitura.is_contador_inicial) return;

    const operadorSelect = row.querySelector('.operador-select-linha');
    const urdumeiroSelect = row.querySelector('.urdumeiro-select');
    const coringaSelect = row.querySelector('.coringa-select');
    const tipoSelect = row.querySelector('.tipo-tecido-select');
    const gramaturaSelect = row.querySelector('.gramatura-select');
    const larguraSelect = row.querySelector('.largura-select');
    const treinamentoCheckbox = row.querySelector('.em-treinamento-linha');

    if (operadorSelect && leitura.funcionario !== undefined && leitura.funcionario !== null) {
        const operadorId = String(leitura.funcionario);
        if (!Array.from(operadorSelect.options).some(opt => String(opt.value) === operadorId)) {
            const colaborador = (operadoresData || []).find(c => String(c.id) === operadorId);
            if (colaborador) {
                const option = document.createElement('option');
                option.value = operadorId;
                option.textContent = colaborador.nome_completo || colaborador.username || `#${operadorId}`;
                operadorSelect.appendChild(option);
            }
        }
        operadorSelect.value = operadorId;
    }

    if (urdumeiroSelect && leitura.urdumeiro !== undefined && leitura.urdumeiro !== null) {
        const urdumeiroId = String(leitura.urdumeiro);
        if (!Array.from(urdumeiroSelect.options).some(opt => String(opt.value) === urdumeiroId)) {
            const colaborador = (operadoresData || []).find(c => String(c.id) === urdumeiroId);
            if (colaborador) {
                const option = document.createElement('option');
                option.value = urdumeiroId;
                option.textContent = colaborador.nome_completo || colaborador.username || `#${urdumeiroId}`;
                urdumeiroSelect.appendChild(option);
            }
        }
        urdumeiroSelect.value = urdumeiroId;
    }

    if (coringaSelect && leitura.coringa !== undefined && leitura.coringa !== null) {
        const coringaId = String(leitura.coringa);
        if (!Array.from(coringaSelect.options).some(opt => String(opt.value) === coringaId)) {
            const colaborador = (operadoresData || []).find(c => String(c.id) === coringaId);
            if (colaborador) {
                const option = document.createElement('option');
                option.value = coringaId;
                option.textContent = colaborador.nome_completo || colaborador.username || `#${coringaId}`;
                coringaSelect.appendChild(option);
            }
        }
        coringaSelect.value = coringaId;
    }

    if (tipoSelect && leitura.tipo_tecido) {
        const tipoNormalizado = normalizeTipoKey(leitura.tipo_tecido);
        const optionTipo = Array.from(tipoSelect.options).find(opt => normalizeTipoKey(opt.value) === tipoNormalizado);
        if (optionTipo) {
            tipoSelect.value = optionTipo.value;
        }
    }

    if (gramaturaSelect) {
        preencherGramaturasSelect(gramaturaSelect, maquina, tipoSelect?.value || '');
        selecionarOpcaoNumerica(gramaturaSelect, parseNumeroInput(leitura.gramatura));
    }

    if (larguraSelect) {
        const larguraValor = parseNumeroInput(leitura.largura);
        if (Number.isFinite(larguraValor)) {
            larguraSelect.value = String(larguraValor).replace('.', ',');
        }
    }

    if (treinamentoCheckbox) {
        treinamentoCheckbox.checked = !!leitura.em_treinamento;
    }
}

async function carregarUltimaLeituraLinha(row, maquina, turno = '', options = {}) {
    const anteriorSpan = row.querySelector('.leitura-anterior');
    const atualInput = row.querySelector('.leitura-atual-input');
    const preservarLeituraAtual = options && options.preservarLeituraAtual === true;
    const leituraAtualDigitada = atualInput ? String(atualInput.value || '') : '';

    try {
        const setor = window.PAGE_SETOR || '';
        const setorParam = setor ? `?setor=${encodeURIComponent(setor)}` : '';
        const responseSistema = await apiRequest(`/leituras/ultima/${maquina.id}${setorParam}`);
        const leituraSistema = (responseSistema && responseSistema.data)
            ? responseSistema.data
            : (responseSistema && !responseSistema.success ? null : responseSistema);

        let leituraTurno = null;
        if (turno) {
            try {
                const params = new URLSearchParams({ turno });
                if (setor) params.set('setor', setor);
                const responseTurno = await apiRequest(`/leituras/ultima/${maquina.id}?${params.toString()}`);
                leituraTurno = (responseTurno && responseTurno.data)
                    ? responseTurno.data
                    : (responseTurno && !responseTurno.success ? null : responseTurno);
            } catch (erroTurno) {
                console.warn('Não foi possível buscar a última leitura do turno para pré-preenchimento:', erroTurno);
            }
        }

        let leituraAnterior = 0;
        if (leituraSistema && leituraSistema.leitura_atual !== undefined && leituraSistema.leitura_atual !== null) {
            leituraAnterior = parseNumeroInput(leituraSistema.leitura_atual);
        } else if (maquina.contador_inicial) {
            leituraAnterior = parseNumeroInput(maquina.contador_inicial) || 0;
        }

        row.dataset.leituraAnterior = Number.isFinite(leituraAnterior) ? String(leituraAnterior) : '0';
        if (anteriorSpan) anteriorSpan.textContent = formatarNumero(leituraAnterior, 0);
        if (atualInput && (!preservarLeituraAtual || !leituraAtualDigitada.trim())) {
            atualInput.value = formatarNumero(leituraAnterior, 0);
        }

        preencherDadosUltimoLancamentoLinha(row, maquina, leituraTurno || leituraSistema);

        atualizarCalculosLinha(row);
    } catch (error) {
        console.error('Erro ao carregar leitura anterior:', error);
        row.dataset.leituraAnterior = '0';
        if (anteriorSpan) anteriorSpan.textContent = '0';
        if (atualInput && (!preservarLeituraAtual || !leituraAtualDigitada.trim())) {
            atualInput.value = '';
        }
    }
}

function atualizarCalculosLinha(row) {
    const leituraAtualInput = row.querySelector('.leitura-atual-input');
    const gramaturaSelect = row.querySelector('.gramatura-select');
    const larguraSelect = row.querySelector('.largura-select');
    const tipoSelect = row.querySelector('.tipo-tecido-select');
    const metrosSpan = row.querySelector('.producao-metros');
    const kgSpan = row.querySelector('.producao-kg');
    const eficienciaSpan = row.querySelector('.eficiencia');

    const leituraAnterior = parseFloat(row.dataset.leituraAnterior) || 0;
    const leituraAtual = parseNumeroInput(leituraAtualInput?.value);

    if (!Number.isFinite(leituraAtual) || leituraAtual <= 0) {
        if (metrosSpan) metrosSpan.textContent = '--';
        if (kgSpan) kgSpan.textContent = '--';
        if (eficienciaSpan) eficienciaSpan.textContent = '--';
        return;
    }

    const producao = Math.max(0, leituraAtual - leituraAnterior);
    if (metrosSpan) metrosSpan.textContent = formatarNumero(producao, 0);

    const gramatura = parseNumeroInput(gramaturaSelect?.value);
    const largura = parseNumeroInput(larguraSelect?.value);

    let kg = NaN;
    if (Number.isFinite(gramatura) && Number.isFinite(largura) && producao > 0) {
        const gramaturaGM2 = gramatura < 10 ? gramatura * 1000 : gramatura;
        kg = (producao * largura * gramaturaGM2) / 1000;
    }

    if (kgSpan) kgSpan.textContent = Number.isFinite(kg) && kg > 0 ? formatarNumero(kg, 2) : '--';

    const turno = document.getElementById('leitura-turno')?.value || '';
    const tipoTecido = tipoSelect?.value || '';

    if (!turno || !tipoTecido || !Number.isFinite(gramatura)) {
        if (eficienciaSpan) eficienciaSpan.textContent = '--';
        return;
    }

    const metaKey = `${turno}|${normalizeTipoKey(tipoTecido)}|${gramatura}|${largura || ''}`;
    if (row.dataset.metaKey !== metaKey) {
        row.dataset.metaKey = metaKey;
        row.dataset.metaValue = '';
        if (eficienciaSpan) eficienciaSpan.textContent = '...';
        buscarMetaProducao(turno, tipoTecido, gramatura, largura).then(metaData => {
            if (row.dataset.metaKey !== metaKey) return;
            const metaMetros = metaData && metaData.meta_metros ? parseFloat(metaData.meta_metros) : 0;
            row.dataset.metaValue = Number.isFinite(metaMetros) && metaMetros > 0 ? metaMetros : '';
            atualizarEficienciaLinha(row, producao, metaMetros);
        }).catch(() => {
            if (row.dataset.metaKey === metaKey && eficienciaSpan) eficienciaSpan.textContent = '--';
        });
    } else {
        const metaMetros = parseFloat(row.dataset.metaValue) || 0;
        atualizarEficienciaLinha(row, producao, metaMetros);
    }
}

function atualizarEficienciaLinha(row, producao, metaMetros) {
    const eficienciaSpan = row.querySelector('.eficiencia');
    if (!eficienciaSpan) return;

    if (!metaMetros || metaMetros <= 0) {
        eficienciaSpan.textContent = '--';
        return;
    }

    const percentual = metaMetros > 0 ? (producao / metaMetros) * 100 : 0;
    eficienciaSpan.textContent = `${formatarNumero(percentual, 2)}%`;
}

function recalcularTodasLinhas() {
    document.querySelectorAll('.leitura-row').forEach(row => atualizarCalculosLinha(row));
}

function limparLeiturasTabela() {
    document.querySelectorAll('.leitura-row').forEach(row => {
        const leituraAtualInput = row.querySelector('.leitura-atual-input');
        if (leituraAtualInput) leituraAtualInput.value = '';
        const metrosSpan = row.querySelector('.producao-metros');
        const kgSpan = row.querySelector('.producao-kg');
        const eficienciaSpan = row.querySelector('.eficiencia');
        if (metrosSpan) metrosSpan.textContent = '--';
        if (kgSpan) kgSpan.textContent = '--';
        if (eficienciaSpan) eficienciaSpan.textContent = '--';
        marcarLinhaPendente(row);
    });
}

async function loadProdutosList() {
    console.log('Carregando lista de produtos...');
    
    try {
        const response = await apiRequest('/produtos?per_page=1000');
        
        // Suporta resposta no formato { success: true, data: [...] } ou um array direto
        const produtos = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        produtosData = produtos;
        console.log('Produtos carregados:', produtos.length);
    } catch (error) {
        console.error('Erro ao carregar produtos:', error);
        produtosData = [];
    }
}

function updateGramaturasByMaquina(maquina) {
    const tipoTecidoSelect = document.getElementById('tipo-tecido');
    const tipoTecido = tipoTecidoSelect ? tipoTecidoSelect.value : '';
    updateGramaturasByTipoTecido(maquina, tipoTecido);
}

function updateGramaturasByTipoTecido(maquina, tipoTecido) {
    const gramaturaSelect = document.getElementById('gramatura');
    if (!gramaturaSelect) return;
    
    // Obter gramaturas suportadas pela máquina
    let gramaturas = [];
    
    if (maquina.gramaturas_suportadas) {
        // Se a máquina tem gramaturas específicas configuradas, usar essas
        gramaturas = maquina.gramaturas_suportadas.split(',').map(g => parseFloat(g.trim())).filter(g => !isNaN(g));
    } else if (produtosData && produtosData.length > 0) {
        // Filtrar produtos pelo tipo de tecido selecionado
        let produtosFiltrados = produtosData;
        
        if (tipoTecido) {
            produtosFiltrados = produtosData.filter(p => {
                const tipoMaquina = maquina.tipo_maquina ? maquina.tipo_maquina.toUpperCase() : '';
                const tipoSelecionado = tipoTecido.toUpperCase();
                
                // Se a máquina produz só um tipo, verificar se coincide
                if (tipoMaquina === 'CORPO' || tipoMaquina === 'FUNDO') {
                    return tipoSelecionado === tipoMaquina;
                }
                // Se a máquina produz ambos, filtrar pelos produtos
                return true;
            });
        }
        
        // Extrair gramaturas únicas dos produtos filtrados
        gramaturas = [...new Set(
            produtosFiltrados
                .filter(p => p.gramatura)
                .map(p => parseFloat(p.gramatura))
        )];
    }
    
    // Se não encontrou gramaturas, usar valores padrão
    if (gramaturas.length === 0) {
        gramaturas = [0.16, 0.19, 0.20, 0.22, 0.23, 0.236, 0.24];
    }
    
    // Ordenar gramaturas
    gramaturas.sort((a, b) => a - b);
    
    // Limpar e repopular o select
    const valorAtual = gramaturaSelect.value;
    gramaturaSelect.innerHTML = '<option value="">Selecione a gramatura do Tecido</option>';
    
    gramaturas.forEach(gram => {
        const option = document.createElement('option');
        option.value = gram;
        option.textContent = `${gram.toFixed(2)} Gr`;
        gramaturaSelect.appendChild(option);
    });
    
    // Tentar manter o valor anterior se ainda existe
    if (valorAtual && gramaturas.includes(parseFloat(valorAtual))) {
        gramaturaSelect.value = valorAtual;
    }
    
    console.log('Gramaturas atualizadas:', gramaturas.length, 'opções');
}

function resetGramaturas() {
    const gramaturaSelect = document.getElementById('gramatura');
    if (!gramaturaSelect) return;
    
    gramaturaSelect.innerHTML = `
        <option value="">Selecione a gramatura do Tecido</option>
        <option value="0.16">0,16 Gr</option>
        <option value="0.19">0,19 Gr</option>
        <option value="0.20">0,20 Gr</option>
        <option value="0.22">0,22 Gr</option>
        <option value="0.23">0,23 Gr</option>
        <option value="0.236">0,236 Gr</option>
        <option value="0.24">0,24 Gr</option>
    `;
}

function updateTiposTecidoByMaquina(maquina) {
    const tipoTecidoSelect = document.getElementById('tipo-tecido');
    if (!tipoTecidoSelect) return;
    
    console.log('Atualizando tipos de tecido para máquina:', maquina.nome);
    
    // Limpar e repopular o select usando tipos cadastrados
    const valorAtual = tipoTecidoSelect.value;
    tipoTecidoSelect.innerHTML = '<option value="">Selecione o tipo de tecido</option>';

    // Se a máquina tiver tipos_suportados, filtrar pelos cadastrados
    let tiposFiltrados = tiposTecidosList;
    if (maquina.tipos_suportados) {
        const suportados = maquina.tipos_suportados
            .split(',')
            .map(t => normalizeTipoKey(t))
            .filter(t => t);
        tiposFiltrados = tiposTecidosList.filter(tipo => {
            const nome = normalizeTipoKey(tipo.nome || '');
            const codigo = normalizeTipoKey(tipo.codigo || '');
            return suportados.includes(nome) || suportados.includes(codigo);
        });
    }

    tiposFiltrados.forEach(tipo => {
        const option = document.createElement('option');
        option.value = tipo.nome;
        option.textContent = tipo.nome;
        tipoTecidoSelect.appendChild(option);
    });

    // Se havia apenas um tipo, selecionar automaticamente
    if (tiposFiltrados.length === 1) {
        tipoTecidoSelect.value = tiposFiltrados[0].nome;
        console.log('Tipo único selecionado automaticamente:', tiposFiltrados[0].nome);
        calcularProducaoTurno();
    } else if (valorAtual && tiposFiltrados.find(t => t.nome === valorAtual)) {
        // Tentar manter o valor anterior se ainda existe
        tipoTecidoSelect.value = valorAtual;
    }

    console.log('Tipos de tecido atualizados:', tiposFiltrados.length, 'opções');
}

function resetTiposTecido() {
    const tipoTecidoSelect = document.getElementById('tipo-tecido');
    if (!tipoTecidoSelect) return;
    
    tipoTecidoSelect.innerHTML = '<option value="">Selecione o tipo de tecido</option>';

    tiposTecidosList.forEach(tipo => {
        const option = document.createElement('option');
        option.value = tipo.nome;
        option.textContent = tipo.nome;
        tipoTecidoSelect.appendChild(option);
    });
}

function handleMaquinaChange(event) {
    const maquinaId = event.target.value;
    console.log('Máquina selecionada:', maquinaId);
    
    if (maquinaId) {
        // Buscar máquina nos dados carregados
        const maquina = maquinasData.find(m => m.id == maquinaId);
        
        if (maquina) {
            // Atualizar tipos de tecido disponíveis baseado na máquina
            updateTiposTecidoByMaquina(maquina);
            
            // Atualizar gramaturas disponíveis baseado no tipo da máquina
            updateGramaturasByMaquina(maquina);
        }
        
        loadUltimaLeitura(maquinaId, maquina);
        
        console.log('Carregando última leitura da máquina ID:', maquinaId);
    } else {
        clearLeituraAnterior();
        resetGramaturas();
        resetTiposTecido();
    }
}

async function loadUltimaLeitura(maquinaId, maquina = null) {
    console.log('CARREGANDO ÚLTIMA LEITURA DA MÁQUINA');
    console.log('Máquina ID:', maquinaId);
    
    try {
        const response = await apiRequest(`/leituras/ultima/${maquinaId}`);
        
        const leitura = (response && response.data) ? response.data : (response && !response.success ? null : response);
        
        if (leitura) {
            console.log('LEITURA ENCONTRADA - DADOS COMPLETOS:');
            console.log('ID da leitura:', leitura.id);
            console.log('Leitura atual:', leitura.leitura_atual);
            console.log('Tipo do valor:', typeof leitura.leitura_atual);
            console.log('Valor parseado:', parseFloat(leitura.leitura_atual));
            console.log('Data:', leitura.data_leitura);
            console.log('Hora:', leitura.hora_leitura);
            console.log('Turno:', leitura.turno);
            console.log('Operador:', leitura.operador_nome);
            console.log('Máquina ID:', leitura.maquina_id);
            console.log('Tipo de tecido:', leitura.tipo_tecido);
            console.log('Gramatura:', leitura.gramatura);
            console.log('Largura:', leitura.largura);
            
            // IMPORTANTE: Verificar se a leitura_atual está correta
            if (!leitura.leitura_atual || leitura.leitura_atual === 0) {
                console.error('ERRO: Leitura atual está vazia ou zerada!');
                console.error('Objeto leitura completo:', leitura);
            }
            
            displayLeituraAnterior(leitura);
        } else {
            console.log('NENHUMA LEITURA ANTERIOR ENCONTRADA');
            console.log('Response:', response);
            displayNoLeituraAnterior(maquina);
        }
    } catch (error) {
        console.error('ERRO AO CARREGAR ÚLTIMA LEITURA:');
        console.error('Tipo do erro:', error.constructor.name);
        console.error('Mensagem:', error.message);
        console.error('Stack:', error.stack);
        displayNoLeituraAnterior(maquina);
    }
}

function displayLeituraAnterior(leitura) {
    const infoDiv = document.getElementById('leitura-anterior-info');
    if (!infoDiv) {
        console.error('ERRO: Elemento leitura-anterior-info não encontrado!');
        return;
    }
    
    console.log('EXIBINDO LEITURA ANTERIOR:');
    console.log('Valor recebido:', leitura.leitura_atual);
    console.log('Tipo do valor:', typeof leitura.leitura_atual);
    console.log('É contador inicial?', leitura.is_contador_inicial);
    
    // Calcular o valor numérico - remover pontos (separadores de milhar)
    let leituraStr = String(leitura.leitura_atual).replace(/\./g, '').replace(',', '.');
    const valorNumerico = parseFloat(leituraStr) || 0;
    console.log('Valor numérico processado:', valorNumerico);
    
    // Formatar para exibição mantendo o formato original
    const valorExibicao = leitura.leitura_atual;
    console.log('Valor para exibição:', valorExibicao);
    
    // Determinar o rótulo apropriado
    const rotulo = leitura.is_contador_inicial ? 'Contador Inicial (Máquina):' : 'Última leitura (Máquina):';
    
    infoDiv.innerHTML = `
        <div class="info-row">
            <span class="info-label">${rotulo}</span>
            <span class="info-value"><strong>${valorExibicao} metros</strong></span>
        </div>
        ${!leitura.is_contador_inicial ? `
        <div class="info-row">
            <span class="info-label">Data:</span>
            <span class="info-value">${formatDate(leitura.data_leitura)}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Turno:</span>
            <span class="info-value">${leitura.turno || 'N/A'}</span>
        </div>
        ${leitura.operador_nome ? `
        <div class="info-row">
            <span class="info-label">Operador anterior:</span>
            <span class="info-value">${leitura.operador_nome}</span>
        </div>
        ` : ''}
        ${leitura.hora_leitura ? `
        <div class="info-row">
            <span class="info-label">Hora:</span>
            <span class="info-value">${leitura.hora_leitura}</span>
        </div>
        ` : ''}
        ` : '<div class="info-row"><span class="info-label">Esta será a primeira leitura da máquina</span></div>'}
    `;
    
    // Armazenar valor original (numérico) para cálculos
    infoDiv.dataset.leituraAnterior = valorNumerico;
    
    console.log('VALOR ARMAZENADO NO DATASET:');
    console.log('dataset.leituraAnterior:', infoDiv.dataset.leituraAnterior);
    console.log('Tipo:' , typeof infoDiv.dataset.leituraAnterior);
    
    // PREENCHER AUTOMATICAMENTE O CAMPO DE LEITURA ATUAL
    const leituraAtualInput = document.getElementById('leitura-atual');
    if (leituraAtualInput) {
        // Formatar com separador de milhar (ponto)
        const valorFormatado = valorNumerico.toLocaleString('pt-BR', {
            maximumFractionDigits: 0,
            useGrouping: true
        });
        leituraAtualInput.value = valorFormatado;
        console.log('Campo LEITURA ATUAL preenchido automaticamente com:', valorFormatado);
        console.log('Valor real no input:', leituraAtualInput.value);
    } else {
        console.error('Campo leitura-atual NÃO ENCONTRADO no DOM!');
    }
    
    // Recalcular produção automaticamente
    calcularProducaoTurno();
}

function displayNoLeituraAnterior(maquina) {
    const infoDiv = document.getElementById('leitura-anterior-info');
    if (!infoDiv) return;
    
    // Usar contador inicial se disponível
    const contadorInicial = maquina?.contador_inicial || 0;
    
    infoDiv.innerHTML = `
        <div class="info-row">
            <span class="info-label">Primeira leitura da máquina</span>
        </div>
        ${contadorInicial > 0 ? `
        <div class="info-row">
            <span class="info-label">Contador inicial:</span>
            <span class="info-value"><strong>${contadorInicial.toLocaleString('pt-BR')} metros</strong></span>
        </div>
        ` : `
        <div class="info-row">
            <span class="info-value" style="color: #6c757d; font-style: italic;">
                Nenhuma leitura anterior encontrada
            </span>
        </div>
        `}
    `;
    
    // Define leitura anterior como contador inicial ou 0
    infoDiv.dataset.leituraAnterior = contadorInicial;
    
    // PREENCHER AUTOMATICAMENTE O CAMPO DE LEITURA ATUAL com contador inicial
    if (contadorInicial > 0) {
        const leituraAtualInput = document.getElementById('leitura-atual');
        if (leituraAtualInput) {
            const valorFormatado = contadorInicial.toLocaleString('pt-BR', {
                maximumFractionDigits: 0,
                useGrouping: true
            });
            leituraAtualInput.value = valorFormatado;
            console.log('Campo LEITURA ATUAL preenchido com CONTADOR INICIAL:', valorFormatado);
            console.log('Valor real no input:', leituraAtualInput.value);
        } else {
            console.error('Campo leitura-atual NÃO ENCONTRADO no DOM!');
        }
    }
    
    clearProducaoCalculada();
}

function clearLeituraAnterior() {
    const infoDiv = document.getElementById('leitura-anterior-info');
    if (infoDiv) {
        infoDiv.innerHTML = '';
        delete infoDiv.dataset.leituraAnterior;
    }
    
    clearProducaoCalculada();
}

function setupProductivityCalculations() {
    const leituraAtualInput = document.getElementById('leitura-atual');
    
    if (leituraAtualInput) {
        leituraAtualInput.addEventListener('input', calcularProducaoTurno);
        leituraAtualInput.addEventListener('change', calcularProducaoTurno);
    }
}

function calcularProducaoTurno() {
    const parseNumero = (valor) => {
        if (valor === null || valor === undefined) return NaN;
        const normalizado = String(valor).trim().replace(/\s/g, '').replace(',', '.');
        const parsed = parseFloat(normalizado);
        return Number.isFinite(parsed) ? parsed : NaN;
    };

    const leituraAtualInput = document.getElementById('leitura-atual');
    const infoDiv = document.getElementById('leitura-anterior-info');
    const resultadoDiv = document.getElementById('producao-calculada');
    const gramaturaSelect = document.getElementById('gramatura');
    const larguraSelect = document.getElementById('largura');
    const turnoSelect = document.getElementById('leitura-turno');
    const maquinaSelect = document.getElementById('leitura-maquina');
    
    if (!leituraAtualInput || !resultadoDiv) return;
    
    // Remover pontos (separadores de milhar) antes de parsear
    let leituraAtualStr = leituraAtualInput.value.replace(/\./g, '').replace(',', '.');
    const leituraAtual = parseFloat(leituraAtualStr) || 0;
    const leituraAnterior = parseFloat(infoDiv?.dataset?.leituraAnterior) || 0;
    
    console.log('CÁLCULO DE PRODUÇÃO:');
    console.log('Leitura Atual (original):', leituraAtualInput.value);
    console.log('Leitura Atual (processada):', leituraAtual);
    console.log('Leitura Anterior:', leituraAnterior);
    
    if (leituraAtual > 0) {
        const producao = Math.max(0, leituraAtual - leituraAnterior);
        console.log('Produção calculada:', producao);
        
        let htmlResult = `
            <div class="resultado-item ${producao > 0 ? 'success' : 'warning'}">
                <div class="resultado-icon">
                    <i class="fas ${producao > 0 ? 'fa-check-circle' : 'fa-exclamation-triangle'}"></i>
                </div>
                <div class="resultado-info">
                    <h4>${producao.toFixed(0)} metros</h4>
                    <p>Produção calculada do turno</p>
                </div>
            </div>
        `;
        
        // Calcular e exibir meta de produção em KG baseada no tipo de tecido
        const tipoTecidoSelect = document.getElementById('tipo-tecido');
        
        console.log('DEBUG - Verificando campos para cálculo:');
        console.log('- Turno:', turnoSelect?.value);
        console.log('- Máquina ID:', maquinaSelect?.value);
        console.log('- Gramatura:', gramaturaSelect?.value);
        console.log('- Largura:', larguraSelect?.value);
        console.log('- Tipo Tecido:', tipoTecidoSelect?.value);
        
        if (turnoSelect?.value && maquinaSelect?.value && gramaturaSelect?.value && tipoTecidoSelect?.value) {
            const turno = turnoSelect.value;
            const maquinaId = maquinaSelect.value;
            const gramatura = parseNumero(gramaturaSelect.value) || 0;
            const largura = parseNumero(larguraSelect.value) || 0;
            const tipoTecido = tipoTecidoSelect.value;
            
            console.log('Gramatura:', gramatura);
            console.log('Largura:', largura);
            console.log('Tipo de tecido:', tipoTecido);
            
            // Buscar a meta cadastrada da API (busca por turno, tipo de tecido e gramatura)
            buscarMetaProducao(turno, tipoTecido, gramatura).then(metaData => {
                // Buscar dados da máquina
                const maquina = maquinasData.find(m => m.id == maquinaId);
                if (maquina) {
                    // Usar meta cadastrada ou valor padrão
                    let metaMetros = 0;
                    let gramaturaCalculoKg = gramatura; // Sempre usar gramatura do formulário
                    let larguraCalculoKg = largura; // Sempre usar largura do formulário
                    
                    if (metaData && metaData.meta_metros) {
                        metaMetros = metaData.meta_metros;
                        console.log('Meta obtida da API:', metaMetros, 'metros');
                        
                        let metaGramatura = NaN;
                        let metaLargura = NaN;
                        
                        // Converter gramatura para g/m² se necessário (mesma lógica do backend)
                        let gramaturaGM2 = gramaturaCalculoKg;
                        if (gramaturaCalculoKg < 10) {
                            // Gramatura em kg/m², converter para g/m²
                            gramaturaGM2 = gramaturaCalculoKg * 1000;
                            console.log(`Gramatura convertida: ${gramaturaCalculoKg} kg/m² → ${gramaturaGM2} g/m²`);
                        }
                        
                        // Calcular produção em KG usando os valores da meta
                        // Fórmula: metros × largura (m) × gramatura (g/m²) / 1000 = kg
                        const producaoKg = Number.isFinite(larguraCalculoKg) && Number.isFinite(gramaturaGM2)
                            ? (producao * larguraCalculoKg * gramaturaGM2) / 1000
                            : 0;
                        console.log('Cálculo de Produção KG: ' + producao + ' × ' + larguraCalculoKg + ' × ' + gramaturaGM2 + ' ÷ 1000 = ' + producaoKg.toFixed(2) + ' kg');
                        
                        // Calcular percentual da meta (baseado em metros)
                        const percentualMeta = metaMetros > 0 ? (producao / metaMetros * 100) : 0;
                        
                        // Determinar se está usando valores da meta ou do formulário
                        const infoGramatura = gramatura ? ` (Gramatura: ${gramaturaCalculoKg})` : '';
                        const infoLargura = largura ? ` | Largura: ${larguraCalculoKg}` : '';
                        
                        htmlResult += `
                            <div class="resultado-item info">
                                <div class="resultado-icon">
                                    <i class="fas fa-weight"></i>
                                </div>
                                <div class="resultado-info">
                                    <h4>${producaoKg.toFixed(2).replace('.', ',')} kg</h4>
                                    <p>Produção em metros (${turno})${infoGramatura}${infoLargura}</p>
                                </div>
                            </div>
                            <div class="resultado-item info">
                                <div class="resultado-icon">
                                    <i class="fas fa-bullseye"></i>
                                </div>
                                <div class="resultado-info">
                                    <h4>${metaMetros.toFixed()} m</h4>
                                    <p>Meta de produção (${tipoTecido})</p>
                                </div>
                            </div>
                            <div class="resultado-item ${percentualMeta >= 100 ? 'success' : percentualMeta >= 80 ? 'warning' : 'danger'}">
                                <div class="resultado-icon">
                                    <i class="fas fa-percentage"></i>
                                </div>
                                <div class="resultado-info">
                                    <h4>${percentualMeta.toFixed(2)}%</h4>
                                    <p>Atingimento da meta</p>
                                </div>
                            </div>
                        `;
                        
                        resultadoDiv.innerHTML = htmlResult;
                    } else {
                        // ERRO: Nenhuma meta cadastrada - NÃO USAR VALORES PADRÃO
                        console.error('ERRO: Nenhuma meta cadastrada para', { turno, tipoTecido, gramatura, largura });
                        
                        htmlResult += `
                            <div class="alert alert-danger" style="margin-top: 1rem;">
                                <div style="display: flex; align-items: center; gap: 1rem;">
                                    <i class="fas fa-exclamation-triangle" style="font-size: 2rem; color: #e74c3c;"></i>
                                    <div>
                                        <strong>Meta não cadastrada!</strong>
                                        <p style="margin: 0.5rem 0 0 0;">
                                            Não há meta cadastrada para:<br>
                                            <strong>Turno:</strong> ${turno} | 
                                            <strong>Tipo:</strong> ${tipoTecido} | 
                                            <strong>Gramatura:</strong> ${gramatura}
                                        </p>
                                        <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">
                                            <i class="fas fa-info-circle"></i>
                                            Por favor, cadastre uma meta na tela de <strong>Metas</strong> antes de continuar.
                                        </p>
                                    </div>
                                </div>
                            </div>
                        `;
                        
                        resultadoDiv.innerHTML = htmlResult;
                        
                        // Mostrar aviso se leitura for menor ou igual à anterior
                        if (producao <= 0 && leituraAnterior > 0) {
                            resultadoDiv.innerHTML += `
                                <div class="alert alert-danger">
                                    <i class="fas fa-exclamation-triangle"></i>
                                    <strong>Atenção!</strong> A leitura atual (${leituraAtual.toFixed(0)} metros) deve ser maior que a leitura anterior (${leituraAnterior.toFixed(0)} metros). Não é possível ter metragem negativa.
                                </div>
                            `;
                        }
                    }
                }
            }).catch(error => {
                console.error('Erro ao buscar meta:', error);
                resultadoDiv.innerHTML = htmlResult;
            });
        } else {
            resultadoDiv.innerHTML = htmlResult;
        }
    } else {
        clearProducaoCalculada();
    }
}

function clearProducaoCalculada() {
    const resultadoDiv = document.getElementById('producao-calculada');
    if (resultadoDiv) {
        resultadoDiv.innerHTML = '';
    }
}

async function handleLeituraSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());
    
    console.log('Enviando leitura:', data);
    
    try {
        // Validações
        if (!data.maquina) {
            throw new Error('Selecione uma máquina');
        }
        
        if (!data.leitura_atual || parseFloat(data.leitura_atual) <= 0) {
            throw new Error('Informe uma leitura atual válida');
        }
        
        // Validação da leitura anterior - não permitir valor menor
        const infoDiv = document.getElementById('leitura-anterior-info');
        const leituraAnterior = parseFloat(infoDiv?.dataset?.leituraAnterior) || 0;
        const leituraAtualValue = parseFloat(data.leitura_atual.replace(/\./g, '').replace(',', '.')) || 0;
        
        if (leituraAnterior > 0 && leituraAtualValue < leituraAnterior) {
            throw new Error(`A leitura atual (${leituraAtualValue.toFixed(0)} metros) deve ser maior que a leitura anterior (${leituraAnterior.toFixed(0)} metros). Não é possível ter metragem negativa.`);
        }
        
        // Enviar para API
        // Mapear campo operador -> funcionario (API espera 'funcionario')
        if (data.operador) {
            data.funcionario = data.operador;
            delete data.operador;
        }

        // Normalizar números - remover pontos (separador de milhar) e manter vírgula como decimal
        if (typeof data.leitura_atual === 'string') {
            // Remove todos os pontos (separadores de milhar) e converte vírgula para ponto decimal
            data.leitura_atual = data.leitura_atual.replace(/\./g, '').replace(',', '.');
        }
        
        // CORREÇÃO: Garantir que leitura_atual seja um número válido
        data.leitura_atual = parseFloat(data.leitura_atual);
        
        // CORREÇÃO: Converter gramatura e largura para números
        if (data.gramatura) {
            data.gramatura = parseFloat(String(data.gramatura).replace(',', '.'));
        }
        if (data.largura) {
            data.largura = parseFloat(String(data.largura).replace(',', '.'));
        }

        const response = await apiRequest('/leituras', {
            method: 'POST',
            body: JSON.stringify(data)
        });
        
        console.log('Resposta do servidor após salvar:', response);
        
        if (response.success) {
            console.log('Leitura salva com sucesso! ID:', response.data?.id);
            showSuccess('Leitura registrada com sucesso!');
            event.target.reset();
            setupLeituraContador();
            
            console.log('Recarregando histórico de leituras...');
            await loadHistoricoLeituras();
            
            clearLeituraAnterior();
        } else {
            throw new Error(response.error || 'Erro ao registrar leitura');
        }
        
    } catch (error) {
        console.error('Erro ao registrar leitura:', error);
        showError(error.message);
    }
}

 async function loadHistoricoLeituras() {
    console.log('Carregando histórico de leituras...');
    
    try {
        // Adicionar timestamp para evitar cache
        const timestamp = new Date().getTime();
        const setor = window.PAGE_SETOR || '';
        const setorParam = setor ? `&setor=${encodeURIComponent(setor)}` : '';
        const response = await apiRequest(`/leituras?limit=10&_t=${timestamp}${setorParam}`);
        console.log('Resposta completa da API:', JSON.stringify(response, null, 2));
        
        const leituras = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        console.log('Total de leituras carregadas:', leituras.length);
        
        if (leituras.length > 0) {
            console.log('Primeira leitura:', leituras[0]);
        }
        
        displayHistoricoLeituras(leituras);
    } catch (error) {
        console.error('Erro ao carregar histórico:', error);
        displayHistoricoLeituras([]);
    }
}

function displayHistoricoLeituras(leituras) {
    const container = document.getElementById('historico-leituras');
    if (!container) {
        console.error('Container historico-leituras não encontrado!');
        return;
    }
    
    console.log('Exibindo', leituras.length, 'leituras no histórico');
    
    if (leituras.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-inbox"></i>
                <h3>Nenhuma leitura encontrada</h3>
                <p>Registre a primeira leitura de contador</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = leituras.map(leitura => `
        <div class="record-item">
            <div class="record-header">
                <div class="record-title">
                    <i class="fas fa-industry"></i>
                    <span>${leitura.maquina_nome}</span>
                </div>
                <div class="record-meta">
                    <span class="record-date">${formatDate(leitura.data_leitura)}</span>
                    <span class="record-time">${leitura.hora_leitura || '--:--'}</span>
                </div>
            </div>
            <div class="record-content">
                <div class="record-data">
                    <div class="data-item">
                        <span class="data-label">Leitura Anterior:</span>
                        <span class="data-value">${leitura.leitura_anterior ? leitura.leitura_anterior.toFixed(0) : 0} m</span>
                    </div>
                    <div class="data-item">
                        <span class="data-label">Leitura Atual:</span>
                        <span class="data-value">${leitura.leitura_atual ? leitura.leitura_atual.toFixed(0) : 0} m</span>
                    </div>
                    <div class="data-item">
                        <span class="data-label">Produção:</span>
                        <span class="data-value success">${leitura.producao_metros ? leitura.producao_metros.toFixed(0) : 0} m</span>
                    </div>
                    <div class="data-item">
                        <span class="data-label">Turno:</span>
                        <span class="data-value">${leitura.turno}</span>
                    </div>
                    ${leitura.tipo_tecido ? `
                    <div class="data-item">
                        <span class="data-label">Tipo:</span>
                        <span class="data-value">${formatTipoTecidoLabel(leitura.tipo_tecido)}</span>
                    </div>
                    ` : ''}
                </div>
                ${leitura.observacoes ? `<div class="record-notes">${leitura.observacoes}</div>` : ''}
            </div>
        </div>
    `).join('');
    
    console.log('Histórico de leituras exibido:', leituras.length, 'itens');
}

// Utilitários
// === Operadores ===
async function loadOperadoresList() {
    console.log('Carregando lista de operadores...');
    try {
        const setor = window.PAGE_SETOR || '';
        const url = setor ? `/funcionarios?setor=${encodeURIComponent(setor)}` : '/funcionarios';
        const response = await apiRequest(url);
        const usuarios = Array.isArray(response) ? response : (response && response.data) ? response.data : [];
        operadoresData = usuarios; // Armazenar dados completos dos operadores
        populateOperadoresSelect(usuarios);
        atualizarSelectsOperadorNasLinhas();
        atualizarSelectsUrdumeiroNasLinhas();
        console.log('Operadores carregados:', usuarios.length);
    } catch (error) {
        console.error('Erro ao carregar operadores:', error);
        populateOperadoresSelect([]);
        atualizarSelectsOperadorNasLinhas();
        atualizarSelectsUrdumeiroNasLinhas();
    }
}

function populateOperadoresSelect(usuarios) {
    renderOperadoresSelect({ usuarios });
}

function renderOperadoresSelect({ usuarios, turnoSelecionado = '' }) {
    const select = document.getElementById('operador-leitura');
    if (!select) return;

    const operadorAtualSelecionado = select.value;
    select.innerHTML = '<option value="">Selecione um operador</option>';

    const normalizarFuncao = (operador) => String(operador.funcao || '')
        .trim()
        .toUpperCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '');
    const isCoringa = (operador) => normalizarFuncao(operador) === 'CORINGA';
    const isTecelao = (operador) => normalizarFuncao(operador) === 'TECELAO';
    const labelOperador = (operador) => {
        const nome = operador.nome_completo || operador.username || 'Sem nome';
        return isCoringa(operador) ? `${nome} (Coringa)` : nome;
    };

    const operadoresFiltrados = usuarios.filter(operador => isCoringa(operador) || isTecelao(operador));

    const adicionarOpcao = (parent, operador) => {
        const option = document.createElement('option');
        option.value = operador.id;
        option.textContent = labelOperador(operador);
        option.dataset.turno = operador.turno || '';
        parent.appendChild(option);
    };

    if (turnoSelecionado && !operadoresPodemAtuarEmQualquerTurno()) {
        const operadoresDoTurno = operadoresFiltrados.filter(u => u.turno === turnoSelecionado);

        const groupTurno = document.createElement('optgroup');
        groupTurno.label = turnoSelecionado;
        operadoresDoTurno.forEach(op => adicionarOpcao(groupTurno, op));
        if (operadoresDoTurno.length > 0) select.appendChild(groupTurno);

        if (operadoresDoTurno.length === 0) {
            const option = document.createElement('option');
            option.value = '';
            option.textContent = `Nenhum operador cadastrado para o ${turnoSelecionado}`;
            option.disabled = true;
            select.appendChild(option);
        }
    } else {
        const porTurno = operadoresFiltrados.reduce((acc, u) => {
            const turno = u.turno || 'Sem turno';
            acc[turno] = acc[turno] || [];
            acc[turno].push(u);
            return acc;
        }, {});

        Object.keys(porTurno).sort().forEach(turno => {
            const group = document.createElement('optgroup');
            group.label = turno;
            porTurno[turno].forEach(op => adicionarOpcao(group, op));
            select.appendChild(group);
        });

    }

    if (operadorAtualSelecionado) {
        const aindaExiste = Array.from(select.options).some(opt => opt.value == operadorAtualSelecionado);
        if (aindaExiste) {
            select.value = operadorAtualSelecionado;
        }
    }
}

function handleTurnoChange(event) {
    const turnoSelecionado = event.target.value;
    console.log('Turno selecionado:', turnoSelecionado);
    
    if (!turnoSelecionado) {
        // Se nenhum turno selecionado, mostrar todos os operadores separados por turno
        renderOperadoresSelect({ usuarios: operadoresData });
        return;
    }

    const totalNoTurno = operadoresData.filter(u => u.turno === turnoSelecionado).length;
    console.log(`Operadores do ${turnoSelecionado}:`, totalNoTurno);
    
    // Atualizar select com operadores separados por turno e coringas
    renderOperadoresSelect({ usuarios: operadoresData, turnoSelecionado });
    atualizarSelectsOperadorNasLinhas();
    atualizarSelectsUrdumeiroNasLinhas();
    atualizarSelectsCoringaNasLinhas();

    const linhas = Array.from(document.querySelectorAll('.leitura-row'));
    linhas.forEach((row) => {
        const maquina = maquinasData.find(m => String(m.id) === String(row.dataset.maquinaId));
        if (maquina) {
            carregarUltimaLeituraLinha(row, maquina, turnoSelecionado, { preservarLeituraAtual: true });
        }
    });
    
    // Recalcular produção na tabela
    recalcularTodasLinhas();
}

function handleOperadorChange(event) {
    const operadorId = event.target.value;
    console.log('Operador selecionado:', operadorId);
    
    if (operadorId) {
        const operador = operadoresData.find(o => o.id == operadorId);
        const turnoSelect = document.getElementById('leitura-turno');
        
        if (operador && operador.turno && turnoSelect && !operadoresPodemAtuarEmQualquerTurno()) {
            turnoSelect.value = operador.turno;
            renderOperadoresSelect({ usuarios: operadoresData, turnoSelecionado: operador.turno });
            recalcularTodasLinhas();
        } else {
            console.warn('Operador não possui turno cadastrado');
        }
    }
}

async function handleLeiturasSubmit(event) {
    event.preventDefault();

    const turno = document.getElementById('leitura-turno')?.value || '';
    const dataLeitura = document.getElementById('data-leitura')?.value || '';
    let horaLeitura = document.getElementById('hora-leitura')?.value || '';

    if (!turno) {
        showError('Selecione o turno para registrar as leituras.');
        return;
    }

    if (!dataLeitura) {
        showError('Selecione a data da leitura.');
        return;
    }

    if (!horaLeitura) {
        const agora = new Date();
        const hora = String(agora.getHours()).padStart(2, '0');
        const minuto = String(agora.getMinutes()).padStart(2, '0');
        horaLeitura = `${hora}:${minuto}`;
        const horaInput = document.getElementById('hora-leitura');
        if (horaInput) horaInput.value = horaLeitura;
    }

    const rows = Array.from(document.querySelectorAll('.leitura-row'));
    if (!rows.length) {
        showError('Nenhum tear disponível para registrar leitura.');
        return;
    }

    let total = 0;
    let sucesso = 0;
    let erros = 0;

    for (const row of rows) {
        const leituraAtualInput = row.querySelector('.leitura-atual-input');
        const operadorLinhaSelect = row.querySelector('.operador-select-linha');
        const treinamentoLinhaCheckbox = row.querySelector('.em-treinamento-linha');
        const urdumeiroSelect = row.querySelector('.urdumeiro-select');
        const coringaSelect = row.querySelector('.coringa-select');
        const tipoSelect = row.querySelector('.tipo-tecido-select');
        const gramaturaSelect = row.querySelector('.gramatura-select');
        const larguraSelect = row.querySelector('.largura-select');

        if (!leituraAtualInput || !leituraAtualInput.value) {
            continue;
        }

        const leituraAtual = parseNumeroInput(leituraAtualInput.value);
        if (!Number.isFinite(leituraAtual) || leituraAtual <= 0) {
            setStatusLinha(row, 'Leitura invalida', 'error');
            erros += 1;
            total += 1;
            continue;
        }

        const leituraAnterior = parseFloat(row.dataset.leituraAnterior) || 0;
        if (leituraAtual < leituraAnterior) {
            setStatusLinha(row, 'Leitura menor que anterior', 'error');
            erros += 1;
            total += 1;
            continue;
        }

        const tipoTecido = tipoSelect?.value || '';
        const operadorLinha = operadorLinhaSelect?.value || '';
        const emTreinamentoLinha = treinamentoLinhaCheckbox?.checked;
        const urdumeiro = urdumeiroSelect?.value || '';
        const coringa = coringaSelect?.value || '';
        const gramatura = parseNumeroInput(gramaturaSelect?.value);
        const largura = parseNumeroInput(larguraSelect?.value);

        if (!tipoTecido || !Number.isFinite(gramatura) || !Number.isFinite(largura)) {
            setStatusLinha(row, 'Dados incompletos', 'error');
            erros += 1;
            total += 1;
            continue;
        }

        total += 1;

        const payload = {
            maquina: row.dataset.maquinaId,
            setor: window.PAGE_SETOR || undefined,
            leitura_atual: leituraAtual,
            turno,
            data_leitura: dataLeitura,
            hora_leitura: horaLeitura,
            funcionario: operadorLinha || undefined,
            em_treinamento: !!emTreinamentoLinha,
            urdumeiro: urdumeiro || undefined,
            coringa: coringa || undefined,
            gramatura,
            largura,
            tipo_tecido: tipoTecido
        };

        try {
            const response = await apiRequest('/leituras', {
                method: 'POST',
                body: JSON.stringify(payload)
            });

            if (response.success) {
                sucesso += 1;
                setStatusLinha(row, 'Salvo', 'success');
                row.dataset.leituraAnterior = leituraAtual;
                const anteriorSpan = row.querySelector('.leitura-anterior');
                if (anteriorSpan) anteriorSpan.textContent = formatarNumero(leituraAtual, 0);
                leituraAtualInput.value = formatarNumero(leituraAtual, 0);
                atualizarCalculosLinha(row);
            } else {
                erros += 1;
                setStatusLinha(row, response.error || 'Erro ao salvar', 'error');
            }
        } catch (error) {
            erros += 1;
            setStatusLinha(row, error.message || 'Erro ao salvar', 'error');
        }
    }

    if (total === 0) {
        showError('Preencha pelo menos uma leitura antes de salvar.');
        return;
    }

    if (erros === 0) {
        showSuccess(`Leituras salvas com sucesso: ${sucesso}`);
    } else {
        showError(`Salvas: ${sucesso}. Erros: ${erros}.`);
    }

    await loadHistoricoLeituras();
}