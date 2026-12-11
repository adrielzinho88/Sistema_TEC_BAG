// JavaScript para Lançamentos de Acabamento
let maquinasData = [];
let funcionariosData = [];
let tiposTecidosData = [];
let lancamentosData = [];

// Funções auxiliares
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

function turnoNormalizado(valor) {
    return String(valor || '')
        .trim()
        .toUpperCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '');
}

// API Request Helper
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Request Error:', error);
        throw error;
    }
}

// Carregamento de dados
async function carregarMaquinas() {
    try {
        const response = await apiRequest('/acabamento/maquinas');
        maquinasData = response.data || [];
        console.log('Máquinas carregadas:', maquinasData.length);
    } catch (error) {
        console.error('Erro ao carregar máquinas:', error);
        mostrarMensagem('Erro ao carregar máquinas', 'error');
        maquinasData = [];
    }
}

async function carregarFuncionarios() {
    try {
        const response = await apiRequest('/acabamento/funcionarios');
        funcionariosData = response.data || [];
        console.log('Funcionários carregados:', funcionariosData.length);
    } catch (error) {
        console.error('Erro ao carregar funcionários:', error);
        mostrarMensagem('Erro ao carregar funcionários', 'error');
        funcionariosData = [];
    }
}

async function carregarTiposTecidos() {
    try {
        const response = await apiRequest('/tipos-tecidos/ativos');
        tiposTecidosData = response.data || [];
        console.log('Tipos de tecido carregados:', tiposTecidosData.length);
    } catch (error) {
        console.error('Erro ao carregar tipos de tecidos:', error);
        mostrarMensagem('Erro ao carregar tipos de tecidos', 'error');
        tiposTecidosData = [];
    }
}

// Filtros de funcionários por turno
function obterFuncionariosFiltrados(turnoSelecionado = '') {
    if (!turnoSelecionado) return funcionariosData.filter(f => f.ativo);
    
    const turnoRef = turnoNormalizado(turnoSelecionado);
    
    return funcionariosData.filter(funcionario => {
        if (!funcionario.ativo) return false;
        const turno = turnoNormalizado(funcionario.turno);
        return turno === turnoRef;
    });
}

// Preencher selects
function preencherOperadoresSelect(select, turnoSelecionado = '') {
    select.innerHTML = '<option value="">Selecionar Operador</option>';
    
    const funcionarios = obterFuncionariosFiltrados(turnoSelecionado);
    
    funcionarios.forEach(func => {
        const option = document.createElement('option');
        option.value = func.id;
        option.textContent = `${func.nome_completo} ${func.em_treinamento ? '(Em Treinamento)' : ''}`;
        option.dataset.emTreinamento = func.em_treinamento;
        select.appendChild(option);
    });
}

function preencherTiposTecidosSelect(select) {
    select.innerHTML = '<option value="">Selecionar Tipo de Tecido</option>';
    
    tiposTecidosData.forEach(tipo => {
        const option = document.createElement('option');
        option.value = tipo.id;
        option.textContent = tipo.nome;
        select.appendChild(option);
    });
}

// Criar linha da tabela
function criarLinhaLancamento(maquina) {
    const row = document.createElement('tr');
    row.dataset.maquinaId = maquina.id;
    
    // Coluna Máquina
    const maquinaCell = document.createElement('td');
    maquinaCell.textContent = maquina.nome;
    maquinaCell.style.fontWeight = '600';
    
    // Coluna Operador
    const operadorCell = document.createElement('td');
    const operadorSelect = document.createElement('select');
    operadorSelect.className = 'lancamento-input operador-select';
    operadorSelect.required = true;
    preencherOperadoresSelect(operadorSelect, document.getElementById('lancamento-turno')?.value || '');
    operadorSelect.addEventListener('change', function() {
        const selectedOption = this.options[this.selectedIndex];
        const emTreinamento = selectedOption.dataset.emTreinamento === 'true';
        const checkbox = row.querySelector('.em-treinamento-checkbox');
        if (checkbox) {
            checkbox.checked = emTreinamento;
        }
    });
    operadorCell.appendChild(operadorSelect);
    
    // Coluna Em Treinamento
    const treinamentoCell = document.createElement('td');
    const treinamentoCheckbox = document.createElement('input');
    treinamentoCheckbox.type = 'checkbox';
    treinamentoCheckbox.className = 'em-treinamento-checkbox';
    treinamentoCell.appendChild(treinamentoCheckbox);
    
    // Coluna Tipo de Tecido
    const tipoTecidoCell = document.createElement('td');
    const tipoTecidoInput = document.createElement('input');
    tipoTecidoInput.type = 'text';
    tipoTecidoInput.className = 'lancamento-input tipo-tecido';
    tipoTecidoInput.required = true;
    tipoTecidoCell.appendChild(tipoTecidoInput);
    
    // Coluna Quantidade
    const quantidadeCell = document.createElement('td');
    const quantidadeInput = document.createElement('input');
    quantidadeInput.type = 'number';
    quantidadeInput.className = 'lancamento-input quantidade-input';
    quantidadeInput.placeholder = '0';
    quantidadeInput.min = '0';
    quantidadeInput.step = '1';
    quantidadeInput.required = true;
    quantidadeCell.appendChild(quantidadeInput);
    
    // Coluna Unidade
    const unidadeCell = document.createElement('td');
    const unidadeSelect = document.createElement('select');
    unidadeSelect.className = 'lancamento-input unidade-select';
    unidadeSelect.innerHTML = `
        <option value="unidades">Unidades</option>
        <option value="kg">Kg</option>
        <option value="metros">Metros</option>
    `;
    unidadeCell.appendChild(unidadeSelect);
    
    // Coluna Observações
    const observacoesCell = document.createElement('td');
    const observacoesInput = document.createElement('input');
    observacoesInput.type = 'text';
    observacoesInput.className = 'lancamento-input observacoes-input';
    observacoesInput.placeholder = 'Observações...';
    observacoesCell.appendChild(observacoesInput);
    
    row.appendChild(maquinaCell);
    row.appendChild(operadorCell);
    row.appendChild(treinamentoCell);
    row.appendChild(tipoTecidoCell);
    row.appendChild(quantidadeCell);
    row.appendChild(unidadeCell);
    row.appendChild(observacoesCell);
    
    return row;
}

// Renderizar tabela de lançamentos
function renderizarTabela() {
    const tbody = document.getElementById('lancamentos-tabela-body');
    tbody.innerHTML = '';
    
    if (maquinasData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="table-loading">Nenhuma máquina encontrada</td></tr>';
        return;
    }
    
    maquinasData.forEach(maquina => {
        if (maquina.ativo) {
            tbody.appendChild(criarLinhaLancamento(maquina));
        }
    });
}

// Atualizar operadores quando o turno mudar
document.addEventListener('DOMContentLoaded', function() {
    const turnoSelect = document.getElementById('lancamento-turno');
    
    if (turnoSelect) {
        turnoSelect.addEventListener('change', function() {
            const turnoSelecionado = this.value;
            const operadorSelects = document.querySelectorAll('.operador-select');
            
            operadorSelects.forEach(select => {
                const valorAtual = select.value;
                preencherOperadoresSelect(select, turnoSelecionado);
                
                // Tentar manter a seleção se ainda estiver disponível
                if (valorAtual) {
                    const optionExists = Array.from(select.options).some(opt => opt.value === valorAtual);
                    if (optionExists) {
                        select.value = valorAtual;
                    }
                }
            });
        });
    }
});

// Coletar dados do formulário
function coletarDadosLancamentos() {
    const turno = document.getElementById('lancamento-turno').value;
    const dataLancamento = document.getElementById('data-lancamento').value;
    const horaLancamento = document.getElementById('hora-lancamento').value;
    
    if (!turno || !dataLancamento) {
        mostrarMensagem('Por favor, preencha Turno e Data', 'warning');
        return null;
    }
    
    const rows = document.querySelectorAll('#lancamentos-tabela-body tr');
    const lancamentos = [];
    
    rows.forEach(row => {
        const maquinaId = row.dataset.maquinaId;
        const operadorSelect = row.querySelector('.operador-select');
        const tipoTecidoSelect = row.querySelector('.tipo-tecido-select');
        const quantidadeInput = row.querySelector('.quantidade-input');
        const unidadeSelect = row.querySelector('.unidade-select');
        const emTreinamentoCheckbox = row.querySelector('.em-treinamento-checkbox');
        const observacoesInput = row.querySelector('.observacoes-input');
        
        const quantidade = parseFloat(quantidadeInput.value);
        
        // Só inclui se tiver quantidade preenchida
        if (quantidade > 0 && operadorSelect.value && tipoTecidoSelect.value) {
            lancamentos.push({
                maquina_id: parseInt(maquinaId),
                funcionario_id: parseInt(operadorSelect.value),
                em_treinamento: emTreinamentoCheckbox.checked,
                tipo_tecido: tipoTecidoSelect.value,
                quantidade_produzida: quantidade,
                unidade_medida: unidadeSelect.value,
                observacoes: observacoesInput.value.trim(),
                turno: turno,
                data_lancamento: dataLancamento,
                hora_lancamento: horaLancamento || null
            });
        }
    });
    
    if (lancamentos.length === 0) {
        mostrarMensagem('Preencha pelo menos um lançamento com quantidade, operador e tipo de tecido', 'warning');
        return null;
    }
    
    return lancamentos;
}

// Submeter formulário
async function submeterLancamentos(event) {
    event.preventDefault();
    
    const lancamentos = coletarDadosLancamentos();
    if (!lancamentos) return;
    
    try {
        const response = await apiRequest('/acabamento/lancamentos', {
            method: 'POST',
            body: JSON.stringify({ lancamentos })
        });
        
        if (response.success) {
            mostrarMensagem('Lançamentos salvos com sucesso!', 'success');
            limparFormulario();
            await carregarHistorico();
        } else {
            mostrarMensagem(response.message || 'Erro ao salvar lançamentos', 'error');
        }
    } catch (error) {
        console.error('Erro ao submeter lançamentos:', error);
        mostrarMensagem('Erro ao salvar lançamentos', 'error');
    }
}

// Limpar formulário
function limparFormulario() {
    document.getElementById('lancamento-acabamento-form').reset();
    renderizarTabela();
}

// Carregar histórico
async function carregarHistorico(dataInicio = null, dataFim = null) {
    try {
        let url = '/acabamento/lancamentos';
        const params = new URLSearchParams();
        
        if (dataInicio) params.append('data_inicio', dataInicio);
        if (dataFim) params.append('data_fim', dataFim);
        
        if (params.toString()) url += '?' + params.toString();
        
        const response = await apiRequest(url);
        lancamentosData = response.data || [];
        renderizarHistorico();
    } catch (error) {
        console.error('Erro ao carregar histórico:', error);
        mostrarMensagem('Erro ao carregar histórico', 'error');
    }
}

// Renderizar histórico
function renderizarHistorico() {
    const tbody = document.getElementById('historico-lancamentos');
    tbody.innerHTML = '';
    
    if (lancamentosData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="text-center">Nenhum lançamento encontrado</td></tr>';
        return;
    }
    
    lancamentosData.forEach(lancamento => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${formatDate(lancamento.data_lancamento)}</td>
            <td>${lancamento.turno || '-'}</td>
            <td>${lancamento.maquina_nome || '-'}</td>
            <td>${lancamento.funcionario_nome || '-'}</td>
            <td>${lancamento.tipo_produto || '-'}</td>
            <td>${lancamento.quantidade_produzida || 0}</td>
            <td>${lancamento.unidade_medida || '-'}</td>
            <td>${lancamento.em_treinamento ? '<i class="fas fa-check text-success"></i>' : '-'}</td>
            <td>
                <button class="btn btn-sm btn-info" onclick="editarLancamento(${lancamento.id})">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="excluirLancamento(${lancamento.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Funções de ação
function editarLancamento(id) {
    // TODO: Implementar edição
    mostrarMensagem('Funcionalidade de edição em desenvolvimento', 'info');
}

async function excluirLancamento(id) {
    if (!confirm('Deseja realmente excluir este lançamento?')) return;
    
    try {
        const response = await apiRequest(`/acabamento/lancamentos/${id}`, {
            method: 'DELETE'
        });
        
        if (response.success) {
            mostrarMensagem('Lançamento excluído com sucesso!', 'success');
            await carregarHistorico();
        } else {
            mostrarMensagem(response.message || 'Erro ao excluir lançamento', 'error');
        }
    } catch (error) {
        console.error('Erro ao excluir lançamento:', error);
        mostrarMensagem('Erro ao excluir lançamento', 'error');
    }
}

// Mensagens de feedback
function mostrarMensagem(mensagem, tipo = 'info') {
    // Implementação simples - pode ser melhorada com biblioteca de notificações
    alert(mensagem);
}

// Inicialização
async function inicializar() {
    console.log('Inicializando sistema de lançamentos de acabamento...');
    
    // Definir data padrão como hoje
    const hoje = dataLocalISO();
    document.getElementById('data-lancamento').value = hoje;
    document.getElementById('filtro-data-inicio').value = hoje;
    document.getElementById('filtro-data-fim').value = hoje;
    
    // Carregar dados
    await Promise.all([
        carregarMaquinas(),
        carregarFuncionarios(),
        carregarTiposTecidos()
    ]);
    
    // Renderizar tabela
    renderizarTabela();
    
    // Carregar histórico
    await carregarHistorico();
    
    console.log('Sistema inicializado com sucesso!');
}

// Event Listeners
document.addEventListener('DOMContentLoaded', function() {
    inicializar();
    
    // Form submit
    const form = document.getElementById('lancamento-acabamento-form');
    if (form) {
        form.addEventListener('submit', submeterLancamentos);
    }
    
    // Botão cancelar
    const btnCancelar = document.getElementById('cancelar-form');
    if (btnCancelar) {
        btnCancelar.addEventListener('click', limparFormulario);
    }
    
    // Filtro de histórico
    const btnFiltrar = document.getElementById('filtrar-historico');
    if (btnFiltrar) {
        btnFiltrar.addEventListener('click', function() {
            const dataInicio = document.getElementById('filtro-data-inicio').value;
            const dataFim = document.getElementById('filtro-data-fim').value;
            carregarHistorico(dataInicio, dataFim);
        });
    }
});
