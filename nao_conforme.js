/**
 * Script para gerenciar a página de Não Conforme / Liberação de Produto
 * Módulo de Qualidade
 */

// Cache de URLs de anexos para evitar embutir base64 em atributos HTML
let _ncAnexosCache = [];

function abrirAnexo(idx) {
    const url = _ncAnexosCache[idx];
    if (!url) return;
    if (url.startsWith('data:')) {
        try {
            const [header, b64] = url.split(',');
            const mime = (header.match(/:(.*?);/) || [])[1] || 'application/octet-stream';
            const binary = atob(b64);
            const bytes = new Uint8Array(binary.length);
            for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
            const blob = new Blob([bytes], { type: mime });
            const blobUrl = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = blobUrl;
            a.target = '_blank';
            a.rel = 'noopener';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            setTimeout(() => URL.revokeObjectURL(blobUrl), 15000);
        } catch (e) {
            console.error('Erro ao abrir anexo:', e);
        }
    } else {
        window.open(url, '_blank', 'noopener');
    }
}

// Estado global da aplicação
let lancamentosCache = [];
let todosLancamentos = [];
let lancamentosExibidos = [];
let lancamentoAtual = null;
let paginaAtual = 0;
let itensPorPagina = 10;
let isDrawing = false;
let modoEdicao = false;
const naoConformeRoot = document.getElementById('nao-conforme-page');
const NC_SETOR = (naoConformeRoot?.dataset?.setor || '').trim().toUpperCase();
const NC_SETOR_LABEL = (naoConformeRoot?.dataset?.setorLabel || '').trim();
const NC_SETOR_FIXO = (naoConformeRoot?.dataset?.setorFixo || '').trim().toLowerCase() === 'true';
const NC_API_BASE = (naoConformeRoot?.dataset?.apiBase || '/api/nao-conforme').trim();

function getNaoConformeApiUrl() {
    const baseUrl = `${NC_API_BASE}?periodo=todos`;
    if (!NC_SETOR || !NC_SETOR_FIXO) {
        return baseUrl;
    }
    return `${baseUrl}&setor=${encodeURIComponent(NC_SETOR)}`;
}

function getNaoConformeActionUrl(path = '') {
    if (!path) {
        return NC_API_BASE;
    }
    return `${NC_API_BASE}${path}`;
}

function aplicarSetorPadraoFormulario() {
    const inputSetor = document.getElementById('form-setor');
    if (!inputSetor) {
        return;
    }

    if (NC_SETOR && NC_SETOR_FIXO) {
        inputSetor.value = NC_SETOR;
        inputSetor.readOnly = true;
        inputSetor.title = NC_SETOR_LABEL ? `Setor fixo: ${NC_SETOR_LABEL}` : 'Setor fixo para esta página';
    }
}

// ==================== INICIALIZAÇÃO ====================

document.addEventListener('DOMContentLoaded', function() {
    console.log('Inicializando página de Não Conforme');
    
    setupEventListeners();
    setupCanvasAssinatura();
    aplicarSetorPadraoFormulario();
    lancamentoAtual = null;
    modoEdicao = false;
    carregarTiposFalha();
    carregarSetores();

    // Carregar lançamentos após pequeno delay
    setTimeout(() => {
        carregarLancamentos();
    }, 100);
});

// ==================== EVENT LISTENERS ====================

function setupEventListeners() {
    const formLancamento = document.getElementById('form-lancamento');
    if (formLancamento) {
        formLancamento.addEventListener('submit', salvarLancamento);
    }
    
    // Fechar modal ao clicar fora
    const modal = document.getElementById('modal-lancamento');
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                fecharModalLancamento();
            }
        });
    }
}

// ==================== MODAL ====================

function novoLancamento() {
    const modal = document.getElementById('modal-lancamento');
    if (modal) {
        modal.style.display = 'flex';
        document.getElementById('form-lancamento').reset();
        resetAnexosUI();
        
        // Definir data e hora atuais
        const agora = new Date();
        document.getElementById('form-data').valueAsDate = agora;
        document.getElementById('form-hora').value = agora.toTimeString().slice(0,5);
        if (NC_SETOR && NC_SETOR_FIXO) {
            document.getElementById('form-setor').value = NC_SETOR;
        }
        
        // Carregar selects
        carregarFuncionarios();
    }
}

function fecharModalLancamento() {
    const modal = document.getElementById('modal-lancamento');
    if (modal) {
        modal.style.display = 'none';
    }
    // Resetar modo de edição
    modoEdicao = false;
    lancamentoAtual = null;
}

function formatarDataParaInput(dataStr) {
    if (!dataStr) return '';
    if (dataStr.includes('-')) return dataStr;
    const partes = dataStr.split('/');
    if (partes.length !== 3) return '';
    const [dia, mes, ano] = partes;
    return `${ano}-${mes.padStart(2, '0')}-${dia.padStart(2, '0')}`;
}

function selecionarOpcaoPorTexto(select, texto) {
    if (!select || !texto) return;
    const opcoes = Array.from(select.options);
    const opcao = opcoes.find(opt => opt.textContent?.trim() === texto.trim());
    if (opcao) {
        select.value = opcao.value;
    }
}

function getProdutoDisplay(item) {
    if (item.produto && item.produto !== 'N/A') return item.produto;
    if (item.descricao_produto) return item.descricao_produto;
    return 'N/A';
}

function parseObservacoesComAnexos(observacoes) {
    const resultado = {
        texto: observacoes || '',
        anexos: []
    };

    if (!observacoes) {
        return resultado;
    }

    const linhas = observacoes.split(/\r?\n/);
    const linhasLimpas = [];

    linhas.forEach(linha => {
        const trimmed = linha.trim();
        if (!trimmed.toLowerCase().startsWith('anexos:')) {
            linhasLimpas.push(linha);
            return;
        }

        const jsonParte = linha.substring(linha.indexOf(':') + 1).trim();
        if (!jsonParte) {
            return;
        }

        try {
            const anexos = JSON.parse(jsonParte);
            if (Array.isArray(anexos)) {
                resultado.anexos.push(...anexos);
            }
        } catch (erro) {
            linhasLimpas.push(linha);
        }
    });

    resultado.texto = linhasLimpas.join('\n').trim();
    return resultado;
}

function resetAnexosUI() {
    anexosLancamento = [];
    atualizarListaAnexos();
}

function carregarAnexosDeObservacoes(observacoes) {
    const parsed = parseObservacoesComAnexos(observacoes || '');
    anexosLancamento = (parsed.anexos || []).map(anexo => ({
        nome: anexo.nome || anexo.name || 'anexo',
        tipo: anexo.tipo || anexo.type || '',
        url: anexo.url || anexo.path || '',
        tamanho: anexo.tamanho || anexo.size || null
    }));
    atualizarListaAnexos();
    return parsed.texto || '';
}

// ==================== CARREGAMENTO DE DADOS ====================

async function carregarLancamentos() {
    console.log('Iniciando carregamento de lançamentos...');
    try {
        const response = await fetch(getNaoConformeApiUrl());
        const dados = await response.json();
        
        console.log('Resultado da API:', dados);
        
        if (dados.success) {
            todosLancamentos = dados.data || [];
            console.log('Total de lançamentos carregados:', todosLancamentos.length);
            
            // Reset da paginação
            paginaAtual = 0;
            lancamentosExibidos = [];
            
            // Carregar primeira página
            carregarProximaPagina();
        } else {
            console.error('Erro na API:', dados.error);
            showPopup(dados.error || 'Erro ao carregar lançamentos', 'error', 'Erro');
        }
    } catch (erro) {
        console.error('Erro ao carregar lançamentos:', erro);
        showPopup('Erro ao carregar dados: ' + erro.message, 'error', 'Erro');
    }
}

// Função para carregar próxima página de lançamentos
function carregarProximaPagina() {
    const inicio = paginaAtual * itensPorPagina;
    const fim = inicio + itensPorPagina;
    const novosItens = todosLancamentos.slice(inicio, fim);
    
    console.log(`Carregando página ${paginaAtual + 1}: itens ${inicio} a ${fim-1}`);
    console.log('Novos itens:', novosItens);
    
    if (paginaAtual === 0) {
        // Primeira página - substituir lista
        lancamentosExibidos = [...novosItens];
    } else {
        // Páginas seguintes - adicionar à lista
        lancamentosExibidos = [...lancamentosExibidos, ...novosItens];
    }
    
    lancamentosCache = lancamentosExibidos; // Manter compatibilidade
    paginaAtual++;
    
    renderizarLancamentos();
    atualizarBotaoCarregarMais();
}

// Função para atualizar visibilidade do botão "Carregar Mais"
function atualizarBotaoCarregarMais() {
    const botaoContainer = document.querySelector('.mostrar-mais-container');
    const totalExibidos = lancamentosExibidos.length;
    const totalDisponivel = todosLancamentos.length;
    
    console.log(`Exibidos: ${totalExibidos}, Total: ${totalDisponivel}`);
    
    if (botaoContainer) {
        if (totalExibidos < totalDisponivel) {
            botaoContainer.style.display = 'block';
            console.log('Botão "Carregar Mais" mostrado');
        } else {
            botaoContainer.style.display = 'none';
            console.log('Botão "Carregar Mais" oculto - todos os itens carregados');
        }
    }
}

// Função para carregar mais lançamentos
function carregarMaisLancamentos() {
    console.log('Carregando mais lançamentos...');
    carregarProximaPagina();
}

function renderizarLancamentos() {
    console.log('Renderizando lista com', lancamentosCache.length, 'lançamentos');
    const container = document.getElementById('lista-lancamentos');
    if (!container) {
        console.error('Container lista-lancamentos não encontrado');
        return;
    }
    
    container.innerHTML = '';
    
    if (lancamentosCache.length === 0) {
        console.log('Nenhum lançamento para renderizar');
        container.innerHTML = '<p class="mensagem-vazia">Nenhum lançamento encontrado</p>';
        return;
    }
    
    lancamentosCache.forEach(item => {
        const itemDiv = document.createElement('div');
        itemDiv.className = `lancamento-item status-${item.status}`;
        
        const statusClass = item.status === 'aberta' ? 'badge-warning' : 'badge-success';
        const statusTexto = item.status === 'aberta' ? 'Aberta' : 'Liberada';
        
        itemDiv.innerHTML = `
            <div class="item-header">
                <div class="item-titulo">
                    <h4>NC #${item.numero_nc}</h4>
                    <span class="badge ${statusClass}">${statusTexto}</span>
                </div>
                <div class="item-data">${item.data} ${item.hora}</div>
            </div>
                <div class="item-row">
                    <span class="label">Produto:</span>
                    <span class="valor">${getProdutoDisplay(item)}</span>
                </div>
                <div class="item-row">
                    <span class="label">Setor:</span>
                    <span class="valor">${item.setor}</span>
                </div>
                <div class="item-row">
                    <span class="label">Tipo de Falha:</span>
                    <span class="valor">${item.tipo_falha}</span>
                </div>
                <div class="item-row">
                    <span class="label">Responsável:</span>
                    <span class="valor">${item.funcionario}</span>
                </div>
            </div>
            <div class="item-actions">
                <button class="btn-acao" onclick="visualizarLancamento(${item.id})">
                    <i class="fas fa-eye"></i> Visualizar
                </button>
                <button class="btn-acao" onclick="editarLancamento(${item.id})">
                    <i class="fas fa-edit"></i> Editar
                </button>
                ${item.status === 'aberta' ? `
                    <button class="btn-acao" onclick="deletarLancamento(${item.id})">
                        <i class="fas fa-trash"></i> Deletar
                    </button>
                ` : ''}
            </div>
        `;
        
        container.appendChild(itemDiv);
    });
}

async function carregarTiposFalha() {
    try {
        const response = await fetch(getNaoConformeActionUrl('/tipos-falha'));
        const dados = await response.json();
        
        if (dados.success) {
            const list = document.getElementById('tipo-falha-list');
            if (list) {
                list.innerHTML = '';
                dados.tipos.forEach(tipo => {
                    const option = document.createElement('option');
                    option.value = tipo;
                    list.appendChild(option);
                });
            }
        }
    } catch (erro) {
        console.error('Erro ao carregar tipos de falha:', erro);
    }
}

async function carregarSetores() {
    if (NC_SETOR_FIXO) {
        return;
    }

    try {
        const response = await fetch(getNaoConformeActionUrl('/setores'));
        const dados = await response.json();
        
        if (dados.success) {
            const list = document.getElementById('setores-list');
            if (list) {
                list.innerHTML = '';
                dados.setores.forEach(setor => {
                    const option = document.createElement('option');
                    option.value = setor;
                    list.appendChild(option);
                });
            }
        }
    } catch (erro) {
        console.error('Erro ao carregar setores:', erro);
    }
}

async function carregarProdutos() {
}

async function carregarFuncionarios() {
    try {
        const response = await fetch('/api/funcionarios');
        const dados = await response.json();
        
        if (dados.success) {
            const select = document.getElementById('form-funcionario');
            if (select) {
                select.innerHTML = '<option value="">Selecione o responsável</option>';
                dados.data.forEach(func => {
                    const option = document.createElement('option');
                    option.value = func.id;
                    option.textContent = func.nome_completo;
                    select.appendChild(option);
                });
            }
        }
    } catch (erro) {
        console.error('Erro ao carregar funcionários:', erro);
    }
}

// ==================== FORMULÁRIO ====================

async function salvarLancamento(e) {
    e.preventDefault();
    
    const formData = new FormData(document.getElementById('form-lancamento'));
    const dados = {};
    
    // Converter FormData para objeto
    for (let [key, value] of formData.entries()) {
        // Converter IDs vazios para null
        if ((key.endsWith('_id') || key === 'funcionario_id') && value === '') {
            dados[key] = null;
        } else {
            dados[key] = value;
        }
    }

    if (NC_SETOR && NC_SETOR_FIXO) {
        dados.setor = NC_SETOR;
    }

    // Incluir anexos no campo observações
    if (anexosLancamento && anexosLancamento.length > 0) {
        const obsTexto = dados.observacoes || '';
        const anexosParaSalvar = anexosLancamento.map(anexo => ({
            nome: anexo.nome,
            tipo: anexo.tipo || '',
            url: anexo.url || anexo.base64 || '',
            tamanho: anexo.tamanho || 0
        }));
        dados.observacoes = obsTexto + '\nAnexos: ' + JSON.stringify(anexosParaSalvar);
    }

    try {
        const isEdicao = modoEdicao && lancamentoAtual && lancamentoAtual.id;
        const url = isEdicao
            ? getNaoConformeActionUrl(`/${lancamentoAtual.id}`)
            : getNaoConformeActionUrl();
        const method = isEdicao ? 'PUT' : 'POST';

        const response = await fetch(url, {
            method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(dados)
        });
        
        const resultado = await response.json();
        
        if (resultado.success) {
            const numeroNc = resultado.numero_nc || (lancamentoAtual ? lancamentoAtual.numero_nc : '');
            const mensagem = isEdicao
                ? `NC #${numeroNc} atualizada com sucesso!`
                : `NC #${numeroNc} criada com sucesso!`;
            showPopup(mensagem, 'success', 'Sucesso');
            fecharModalLancamento();
            carregarLancamentos();
        } else {
            showPopup('Erro ao salvar: ' + resultado.error, 'error', 'Erro');
        }
    } catch (erro) {
        console.error('Erro ao salvar:', erro);
        showPopup('Erro ao salvar lançamento: ' + erro.message, 'error', 'Erro');
    }
}

async function editarLancamento(id) {
    const item = todosLancamentos.find(l => l.id === id);
    if (!item) {
        showPopup('Lançamento não encontrado', 'error', 'Erro');
        return;
    }

    lancamentoAtual = item;
    modoEdicao = true;

    const modal = document.getElementById('modal-lancamento');
    if (!modal) return;

    modal.style.display = 'flex';

    // Resetar anexos antes de carregar os do item
    resetAnexosUI();

    document.getElementById('form-lancamento').reset();
    document.getElementById('form-data').value = formatarDataParaInput(item.data_lancamento || item.data);
    document.getElementById('form-hora').value = item.hora_lancamento || item.hora || '';
    document.getElementById('form-setor').value = (NC_SETOR && NC_SETOR_FIXO) ? NC_SETOR : (item.setor || '');
    document.getElementById('form-tipo-falha').value = item.tipo_falha || '';
    document.getElementById('form-observacoes').value = carregarAnexosDeObservacoes(item.observacoes || '');
    document.getElementById('form-produto').value = item.descricao_produto || (item.produto !== 'N/A' ? item.produto : '');

    return;
}

function visualizarLancamento(id) {
    console.log('Visualizando NC ID:', id);
    const item = todosLancamentos.find(l => l.id === id);
    if (!item) {
        showPopup('Lançamento não encontrado', 'error', 'Erro');
        return;
    }
    
    lancamentoAtual = item;
    
    // Criar/atualizar modal de visualização
    let modalVis = document.getElementById('modal-visualizacao');
    if (!modalVis) {
        modalVis = document.createElement('div');
        modalVis.id = 'modal-visualizacao';
        modalVis.className = 'modal';
        document.body.appendChild(modalVis);
    }
    
    const statusClass = item.status === 'aberta' ? 'badge-warning' : 'badge-success';
    const statusTexto = item.status === 'aberta' ? 'Aberta' : 'Liberada';
    const parsedObs = parseObservacoesComAnexos(item.observacoes || '');
    _ncAnexosCache = [];
    const anexosHtml = (parsedObs.anexos && parsedObs.anexos.length)
        ? `
            <div class="detalhe-item" style="margin-bottom: 15px;">
                <strong>Anexos:</strong><br>
                <div style="margin-top: 8px; padding: 10px; background: #f5f5f5; border-radius: 5px;">
                    ${parsedObs.anexos.map(anexo => {
                        const nome = anexo.nome || anexo.name || 'anexo';
                        const url = anexo.url || anexo.path || '';
                        if (!url) return `<div>${nome}</div>`;
                        const idx = _ncAnexosCache.length;
                        _ncAnexosCache.push(url);
                        return `<div><a href="#" onclick="abrirAnexo(${idx}); return false;">${nome}</a></div>`;
                    }).join('')}
                </div>
            </div>
        `
        : '';
    
    modalVis.innerHTML = `
        <div class="modal-content">
            <div class="modal-header-nao-conforme">
                <h3><i class="fas fa-eye"></i> Detalhes da NC #${item.numero_nc}</h3>
                <button class="modal-close" onclick="fecharModalVisualizacao()">&times;</button>
            </div>
            <div style="padding: 25px;">
                <div class="detalhe-status" style="margin-bottom: 20px;">
                    <span class="badge ${statusClass}" style="font-size: 14px; padding: 8px 16px;">${statusTexto}</span>
                </div>
                
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Data/Hora:</strong> ${item.data} ${item.hora}
                </div>
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Máquina:</strong> ${item.maquina}
                </div>
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Produto:</strong> ${getProdutoDisplay(item)}
                </div>
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Setor:</strong> ${item.setor}
                </div>
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Tipo de Falha:</strong> ${item.tipo_falha}
                </div>
                ${parsedObs.texto ? `
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Observações:</strong><br>
                    <div style="margin-top: 8px; padding: 10px; background: #f5f5f5; border-radius: 5px;">
                        ${parsedObs.texto}
                    </div>
                </div>` : ''}
                ${anexosHtml}
                ${item.data_liberacao ? `
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Liberado em:</strong> ${item.data_liberacao} ${item.hora_liberacao || ''}
                </div>
                ${item.observacoes_liberacao ? `
                <div class="detalhe-item" style="margin-bottom: 15px;">
                    <strong>Observações da Liberação:</strong><br>
                    <div style="margin-top: 8px; padding: 10px; background: #e8f5e9; border-radius: 5px;">
                        ${item.observacoes_liberacao}
                    </div>
                </div>` : ''}
                ` : ''}
                
                <div style="margin-top: 25px; display: flex; gap: 10px; justify-content: flex-end; border-top: 1px solid #e0e0e0; padding-top: 20px;">
                    ${item.status === 'aberta' ? `
                        <button class="btn btn-success" onclick="editarLancamento(${item.id}); fecharModalVisualizacao();">
                            <i class="fas fa-edit"></i> Editar
                        </button>
                        <button class="btn btn-danger" onclick="if(confirm('Confirma exclusão desta NC?')) { deletarLancamento(${item.id}); fecharModalVisualizacao(); }">
                            <i class="fas fa-trash"></i> Deletar
                        </button>
                    ` : ''}
                    <button class="btn btn-secondary" onclick="fecharModalVisualizacao()">
                        <i class="fas fa-times"></i> Fechar
                    </button>
                </div>
            </div>
        </div>
    `;
    
    modalVis.style.display = 'flex';
}

function fecharModalVisualizacao() {
    const modal = document.getElementById('modal-visualizacao');
    if (modal) {
        modal.style.display = 'none';
    }
}

async function liberarLancamento(id) {
    if (!confirm('Confirma liberação deste produto?')) {
        return;
    }
    
    try {
        const response = await fetch(getNaoConformeActionUrl(`/${id}/liberar`), {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                observacoes_liberacao: ''
            })
        });
        
        const resultado = await response.json();
        
        if (resultado.success) {
            showPopup('Produto liberado com sucesso!', 'success', 'Sucesso');
            carregarLancamentos();
        } else {
            showPopup('Erro ao liberar: ' + resultado.error, 'error', 'Erro');
        }
    } catch (erro) {
        console.error('Erro ao liberar:', erro);
        showPopup('Erro ao liberar produto', 'error', 'Erro');
    }
}

async function deletarLancamento(id) {
    if (!confirm('Confirma exclusão desta NC?')) {
        return;
    }
    
    try {
        const response = await fetch(getNaoConformeActionUrl(`/${id}`), {
            method: 'DELETE'
        });
        
        const resultado = await response.json();
        
        if (resultado.success) {
            showPopup('NC deletada!', 'success', 'Sucesso');
            carregarLancamentos();
        } else {
            showPopup('Erro ao deletar: ' + resultado.error, 'error', 'Erro');
        }
    } catch (erro) {
        console.error('Erro ao deletar:', erro);
        showPopup('Erro ao deletar NC', 'error', 'Erro');
    }
}

// ==================== FILTROS ====================

function filtrarLista() {
    const termo = document.getElementById('busca')?.value?.toLowerCase() || '';
    const container = document.getElementById('lista-lancamentos');
    if (!container) return;
    
    if (!termo) {
        carregarLancamentos();
        return;
    }
    
    const itemsFiltrados = lancamentosExibidos.filter(item => 
        item.numero_nc.toString().includes(termo) ||
        (item.maquina && item.maquina.toLowerCase().includes(termo)) ||
        (item.produto && item.produto.toLowerCase().includes(termo)) ||
        (item.tipo_falha && item.tipo_falha.toLowerCase().includes(termo)) ||
        (item.setor && item.setor.toLowerCase().includes(termo)) ||
        (item.descricao_produto && item.descricao_produto.toLowerCase().includes(termo)) ||
        (item.observacoes && item.observacoes.toLowerCase().includes(termo))
    );
    
    renderizarLancamentosFiltrados(itemsFiltrados);
    
    // Esconder botão "Carregar Mais" quando há filtro ativo
    const botaoContainer = document.querySelector('.mostrar-mais-container');
    if (botaoContainer) {
        botaoContainer.style.display = 'none';
    }
}

function renderizarLancamentosFiltrados(dados) {
    const container = document.getElementById('lista-lancamentos');
    container.innerHTML = '';
    
    if (dados.length === 0) {
        container.innerHTML = '<p class="mensagem-vazia">Nenhum registro encontrado</p>';
        return;
    }
    
    dados.forEach(item => {
        const itemDiv = document.createElement('div');
        itemDiv.className = `lancamento-item status-${item.status}`;
        
        const statusClass = item.status === 'aberta' ? 'badge-warning' : 'badge-success';
        const statusTexto = item.status === 'aberta' ? 'Aberta' : 'Liberada';
        
        itemDiv.innerHTML = `
            <div class="item-header">
                <div class="item-titulo">
                    <h4>NC #${item.numero_nc}</h4>
                    <span class="badge ${statusClass}">${statusTexto}</span>
                </div>
                <div class="item-data">${item.data} ${item.hora}</div>
            </div>
            <div class="item-body">
                <div class="item-row">
                    <span class="label">Máquina:</span>
                    <span class="valor">${item.maquina}</span>
                </div>
                <div class="item-row">
                    <span class="label">Produto:</span>
                    <span class="valor">${getProdutoDisplay(item)}</span>
                </div>
                <div class="item-row">
                    <span class="label">Setor:</span>
                    <span class="valor">${item.setor}</span>
                </div>
                <div class="item-row">
                    <span class="label">Tipo de Falha:</span>
                    <span class="valor">${item.tipo_falha}</span>
                </div>
                <div class="item-row">
                    <span class="label">Responsável:</span>
                    <span class="valor">${item.funcionario}</span>
                </div>
            </div>
            <div class="item-actions">
                <button class="btn-acao" onclick="visualizarLancamento(${item.id})">
                    <i class="fas fa-eye"></i> Visualizar
                </button>
                <button class="btn-acao" onclick="editarLancamento(${item.id})">
                    <i class="fas fa-edit"></i> Editar
                </button>
                ${item.status === 'aberta' ? `
                    <button class="btn-acao" onclick="deletarLancamento(${item.id})">
                        <i class="fas fa-trash"></i> Deletar
                    </button>
                ` : ''}
            </div>
        `;
        
        container.appendChild(itemDiv);
    });
}

function filtrarPorData() {
    const dataInicio = document.getElementById('data-inicio')?.value;
    const dataFim = document.getElementById('data-fim')?.value;
    
    if (!dataInicio && !dataFim) {
        carregarLancamentos();
        return;
    }
    
    const itemsFiltrados = todosLancamentos.filter(item => {
        // Converter data do item (formato DD/MM/YYYY) para comparação
        const partes = item.data.split('/');
        const dataItem = new Date(partes[2], partes[1] - 1, partes[0]);
        
        if (dataInicio && dataFim) {
            const inicio = new Date(dataInicio);
            const fim = new Date(dataFim);
            return dataItem >= inicio && dataItem <= fim;
        } else if (dataInicio) {
            const inicio = new Date(dataInicio);
            return dataItem >= inicio;
        } else {
            const fim = new Date(dataFim);
            return dataItem <= fim;
        }
    });
    
    lancamentosExibidos = itemsFiltrados;
    lancamentosCache = itemsFiltrados;
    renderizarLancamentosFiltrados(itemsFiltrados);
    
    // Esconder botão "Carregar Mais" quando há filtro de data
    const botaoContainer = document.querySelector('.mostrar-mais-container');
    if (botaoContainer) {
        botaoContainer.style.display = 'none';
    }
}

function limparFiltroData() {
    const dataInicio = document.getElementById('data-inicio');
    const dataFim = document.getElementById('data-fim');
    const busca = document.getElementById('busca');
    
    if (dataInicio) dataInicio.value = '';
    if (dataFim) dataFim.value = '';
    if (busca) busca.value = '';
    
    carregarLancamentos();
}

// ==================== CANVAS ASSINATURA ====================

function setupCanvasAssinatura() {
    const canvas = document.getElementById('assinatura-canvas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    ctx.lineWidth = 3;
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#000';
    
    // Mouse events
    canvas.addEventListener('mousedown', (e) => {
        isDrawing = true;
        const rect = canvas.getBoundingClientRect();
        ctx.beginPath();
        ctx.moveTo(e.clientX - rect.left, e.clientY - rect.top);
    });
    
    canvas.addEventListener('mousemove', (e) => {
        if (!isDrawing) return;
        const rect = canvas.getBoundingClientRect();
        ctx.lineTo(e.clientX - rect.left, e.clientY - rect.top);
        ctx.stroke();
    });
    
    canvas.addEventListener('mouseup', () => {
        isDrawing = false;
    });
    
    canvas.addEventListener('mouseleave', () => {
        isDrawing = false;
    });
    
    // Touch events
    canvas.addEventListener('touchstart', (e) => {
        e.preventDefault();
        isDrawing = true;
        const rect = canvas.getBoundingClientRect();
        const touch = e.touches[0];
        ctx.beginPath();
        ctx.moveTo(touch.clientX - rect.left, touch.clientY - rect.top);
    }, { passive: false });
    
    canvas.addEventListener('touchmove', (e) => {
        e.preventDefault();
        if (!isDrawing) return;
        const rect = canvas.getBoundingClientRect();
        const touch = e.touches[0];
        ctx.lineTo(touch.clientX - rect.left, touch.clientY - rect.top);
        ctx.stroke();
    }, { passive: false });
    
    canvas.addEventListener('touchend', (e) => {
        e.preventDefault();
        isDrawing = false;
    }, { passive: false });
}

function limparAssinatura() {
    const canvas = document.getElementById('assinatura-canvas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
}

// ==================== ANEXOS ====================

let anexosLancamento = [];

function processarArquivos(files) {
    const lista = document.getElementById('anexos-lista');
    if (!lista) return;

    // Se não há anexos ainda, limpar placeholder
    if (anexosLancamento.length === 0) {
        lista.innerHTML = '';
    }

    // Adicionar novos arquivos aos existentes
    for (const file of files) {
        // Verificar se arquivo já existe
        const jaExiste = anexosLancamento.some(anexo => anexo.nome === file.name);
        if (jaExiste) {
            showPopup(`O arquivo "${file.name}" já foi adicionado.`, 'warning', 'Aviso');
            continue;
        }

        // Adicionar à lista visual
        const item = document.createElement('div');
        item.className = 'anexo-item';
        item.innerHTML = `
            <div class="anexo-info">
                <i class="fas fa-file"></i>
                <span class="anexo-nome">${file.name}</span>
                <span class="anexo-tamanho">(${(file.size / 1024).toFixed(1)} KB)</span>
            </div>
            <button type="button" class="btn-remover-anexo" onclick="removerAnexo('${file.name}')" title="Remover anexo">
                <i class="fas fa-times"></i>
            </button>
        `;
        lista.appendChild(item);

        // Converter para base64 e adicionar ao array
        const reader = new FileReader();
        reader.onload = function(e) {
            anexosLancamento.push({
                nome: file.name,
                tipo: file.type,
                base64: e.target.result,
                tamanho: file.size
            });
        };
        reader.readAsDataURL(file);
    }

    // Limpar o input para permitir adicionar o mesmo arquivo novamente se removido
    document.getElementById('file-input').value = '';
}

function removerAnexo(nomeArquivo) {
    // Remover do array
    anexosLancamento = anexosLancamento.filter(anexo => anexo.nome !== nomeArquivo);
    
    // Atualizar lista visual
    atualizarListaAnexos();
}

function atualizarListaAnexos() {
    const lista = document.getElementById('anexos-lista');
    if (!lista) return;

    if (anexosLancamento.length === 0) {
        lista.innerHTML = '<div class="anexo-placeholder">Nenhum anexo adicionado</div>';
        return;
    }

    lista.innerHTML = '';
    anexosLancamento.forEach(anexo => {
        const item = document.createElement('div');
        item.className = 'anexo-item';

        // Determinar ícone baseado no tipo de arquivo
        let icone = 'fa-file';
        if (anexo.tipo && anexo.tipo.startsWith('image/')) {
            icone = 'fa-file-image';
        } else if (anexo.tipo && anexo.tipo.includes('pdf')) {
            icone = 'fa-file-pdf';
        } else if (anexo.tipo && (anexo.tipo.includes('word') || anexo.tipo.includes('document'))) {
            icone = 'fa-file-word';
        }

        const tamanhoTexto = anexo.tamanho ? `(${(anexo.tamanho / 1024).toFixed(1)} KB)` : '';
        let nomeHtml;
        if (anexo.url) {
            const idx = _ncAnexosCache.length;
            _ncAnexosCache.push(anexo.url);
            nomeHtml = `<a href="#" onclick="abrirAnexo(${idx}); return false;">${anexo.nome}</a>`;
        } else {
            nomeHtml = anexo.nome;
        }

        item.innerHTML = `
            <div class="anexo-info">
                <i class="fas ${icone}"></i>
                <span class="anexo-nome">${nomeHtml}</span>
                <span class="anexo-tamanho">${tamanhoTexto}</span>
            </div>
            <button type="button" class="btn-remover-anexo" onclick="removerAnexo('${anexo.nome}')" title="Remover anexo">
                <i class="fas fa-times"></i>
            </button>
        `;
        lista.appendChild(item);
    });
}

// ==================== EXPORTAR FUNÇÕES ====================

// Exportar funções principais para window
window.novoLancamento = novoLancamento;
window.fecharModalLancamento = fecharModalLancamento;
window.salvarLancamento = salvarLancamento;
window.visualizarLancamento = visualizarLancamento;
window.fecharModalVisualizacao = fecharModalVisualizacao;
window.editarLancamento = editarLancamento;
window.liberarLancamento = liberarLancamento;
window.deletarLancamento = deletarLancamento;
window.filtrarLista = filtrarLista;
window.filtrarPorData = filtrarPorData;
window.limparFiltroData = limparFiltroData;
window.limparAssinatura = limparAssinatura;
window.processarArquivos = processarArquivos;
window.removerAnexo = removerAnexo;
window.atualizarListaAnexos = atualizarListaAnexos;
window.carregarLancamentos = carregarLancamentos;
window.carregarMaisLancamentos = carregarMaisLancamentos;
window.renderizarLancamentos = renderizarLancamentos;
