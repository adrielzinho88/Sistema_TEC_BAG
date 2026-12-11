// JavaScript para Gerenciamento de Funcionários de Acabamento
let funcionariosData = [];
let funcionarioEmEdicao = null;

// Helper para requisições API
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

// Carregar funcionários
async function carregarFuncionarios() {
    try {
        const response = await apiRequest('/acabamento/funcionarios');
        funcionariosData = response.data || [];
        atualizarDashboard();
        renderizarTabela();
    } catch (error) {
        console.error('Erro ao carregar funcionários:', error);
        mostrarMensagem('Erro ao carregar funcionários', 'error');
    }
}

// Atualizar dashboard
function atualizarDashboard() {
    const ativos = funcionariosData.filter(f => f.ativo).length;
    const treinamento = funcionariosData.filter(f => f.ativo && f.em_treinamento).length;
    const turnoA = funcionariosData.filter(f => f.ativo && f.turno === 'Turno A').length;
    const total = funcionariosData.filter(f => f.ativo).length;
    
    const elemAtivos = document.getElementById('total-ativos');
    const elemTreinamento = document.getElementById('total-treinamento');
    const elemTurnoA = document.getElementById('total-turno-a');
    const elemTotal = document.getElementById('total-funcionarios');
    
    if (elemAtivos) elemAtivos.textContent = ativos;
    if (elemTreinamento) elemTreinamento.textContent = treinamento;
    if (elemTurnoA) elemTurnoA.textContent = turnoA;
    if (elemTotal) elemTotal.textContent = total;
}

// Renderizar tabela
function renderizarTabela() {
    const tbody = document.getElementById('tabela-funcionarios');
    const filtroBusca = document.getElementById('filtro-busca')?.value.toLowerCase() || '';
    const filtroTurno = document.getElementById('filtro-turno')?.value || '';
    const filtroFuncao = document.getElementById('filtro-funcao')?.value || '';
    
    let funcionariosFiltrados = funcionariosData.filter(f => {
        const matchBusca = !filtroBusca || 
            f.nome_completo.toLowerCase().includes(filtroBusca) ||
            (f.email && f.email.toLowerCase().includes(filtroBusca));
        const matchTurno = !filtroTurno || f.turno === filtroTurno;
        const matchFuncao = !filtroFuncao || f.funcao === filtroFuncao;
        return matchBusca && matchTurno && matchFuncao;
    });
    
    if (funcionariosFiltrados.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center">Nenhum funcionário encontrado</td></tr>';
        return;
    }
    
    tbody.innerHTML = funcionariosFiltrados.map(func => `
        <tr>
            <td><strong>${func.nome_completo}</strong></td>
            <td>${func.funcao || '-'}</td>
            <td>${func.turno || '-'}</td>
            <td>${func.email || '-'}</td>
            <td>
                ${func.em_treinamento ? '<span class="treinamento-badge"><i class="fas fa-graduation-cap"></i> Sim</span>' : '-'}
            </td>
            <td>
                <span class="status-badge ${func.ativo ? 'ativo' : 'inativo'}">
                    ${func.ativo ? 'Ativo' : 'Inativo'}
                </span>
            </td>
            <td>
                <button class="btn btn-sm btn-info" onclick="editarFuncionario(${func.id})">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="excluirFuncionario(${func.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

// Modal
function abrirModalFuncionario() {
    funcionarioEmEdicao = null;
    document.getElementById('modal-titulo').textContent = 'Novo Funcionário';
    document.getElementById('form-funcionario').reset();
    document.getElementById('funcionario-id').value = '';
    document.getElementById('funcionario-ativo').checked = true;
    const emTreinamento = document.getElementById('funcionario-em-treinamento');
    if (emTreinamento) emTreinamento.checked = false;
    document.getElementById('funcionario-setor').value = 'ACABAMENTO';
    document.getElementById('modal-funcionario').classList.add('show');
}

function fecharModalFuncionario() {
    document.getElementById('modal-funcionario').classList.remove('show');
    funcionarioEmEdicao = null;
}

// Editar funcionário
function editarFuncionario(id) {
    const funcionario = funcionariosData.find(f => f.id === id);
    if (!funcionario) return;
    
    funcionarioEmEdicao = funcionario;
    document.getElementById('modal-titulo').textContent = 'Editar Funcionário';
    document.getElementById('funcionario-id').value = funcionario.id;
    document.getElementById('funcionario-nome').value = funcionario.nome_completo;
    document.getElementById('funcionario-email').value = funcionario.email || '';
    document.getElementById('funcionario-funcao').value = funcionario.funcao || '';
    document.getElementById('funcionario-turno').value = funcionario.turno || '';
    document.getElementById('funcionario-setor').value = funcionario.setor || 'ACABAMENTO';
    const emTreinamento = document.getElementById('funcionario-em-treinamento');
    if (emTreinamento) emTreinamento.checked = funcionario.em_treinamento;
    document.getElementById('funcionario-ativo').checked = funcionario.ativo;
    
    document.getElementById('modal-funcionario').classList.add('show');
}

// Salvar funcionário
async function salvarFuncionario() {
    const form = document.getElementById('form-funcionario');
    
    if (!form.checkValidity()) {
        form.reportValidity();
        return;
    }
    
    const emTreinamentoElem = document.getElementById('funcionario-em-treinamento');
    const dados = {
        nome_completo: document.getElementById('funcionario-nome').value.trim(),
        email: document.getElementById('funcionario-email').value.trim() || null,
        funcao: document.getElementById('funcionario-funcao').value || null,
        turno: document.getElementById('funcionario-turno').value,
        setor: document.getElementById('funcionario-setor').value || 'ACABAMENTO',
        em_treinamento: emTreinamentoElem ? emTreinamentoElem.checked : false,
        ativo: document.getElementById('funcionario-ativo').checked
    };
    
    try {
        const id = document.getElementById('funcionario-id').value;
        const url = id ? `/acabamento/funcionarios/${id}` : '/acabamento/funcionarios';
        const method = id ? 'PUT' : 'POST';
        
        const response = await apiRequest(url, {
            method: method,
            body: JSON.stringify(dados)
        });
        
        if (response.success) {
            mostrarMensagem(response.message || 'Funcionário salvo com sucesso!', 'success');
            fecharModalFuncionario();
            await carregarFuncionarios();
        } else {
            mostrarMensagem(response.message || 'Erro ao salvar funcionário', 'error');
        }
    } catch (error) {
        console.error('Erro ao salvar funcionário:', error);
        mostrarMensagem('Erro ao salvar funcionário', 'error');
    }
}

// Excluir funcionário
async function excluirFuncionario(id) {
    if (!confirm('Tem certeza que deseja excluir este funcionário?')) return;
    
    try {
        const response = await apiRequest(`/acabamento/funcionarios/${id}`, {
            method: 'DELETE'
        });
        
        if (response.success) {
            mostrarMensagem('Funcionário excluído com sucesso!', 'success');
            await carregarFuncionarios();
        } else {
            mostrarMensagem(response.message || 'Erro ao excluir funcionário', 'error');
        }
    } catch (error) {
        console.error('Erro ao excluir funcionário:', error);
        mostrarMensagem('Erro ao excluir funcionário', 'error');
    }
}

// Mensagens
function mostrarMensagem(mensagem, tipo = 'info') {
    // Remover notificação anterior se existir
    const notificacaoExistente = document.querySelector('.notification-toast');
    if (notificacaoExistente) {
        notificacaoExistente.remove();
    }
    
    // Criar elemento de notificação
    const notification = document.createElement('div');
    notification.className = `notification-toast notification-${tipo}`;
    
    // Definir ícone baseado no tipo
    let icone = 'fa-info-circle';
    if (tipo === 'success') icone = 'fa-check-circle';
    else if (tipo === 'error') icone = 'fa-times-circle';
    else if (tipo === 'warning') icone = 'fa-exclamation-triangle';
    
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas ${icone}"></i>
            <span>${mensagem}</span>
        </div>
    `;
    
    // Adicionar ao body
    document.body.appendChild(notification);
    
    // Animar entrada
    setTimeout(() => notification.classList.add('show'), 10);
    
    // Remover após 3 segundos
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Event Listeners
document.addEventListener('DOMContentLoaded', function() {
    carregarFuncionarios();
    
    // Filtros
    const filtroBusca = document.getElementById('filtro-busca');
    if (filtroBusca) {
        filtroBusca.addEventListener('input', renderizarTabela);
    }
    
    const filtroTurno = document.getElementById('filtro-turno');
    if (filtroTurno) {
        filtroTurno.addEventListener('change', renderizarTabela);
    }
    
    const filtroFuncao = document.getElementById('filtro-funcao');
    if (filtroFuncao) {
        filtroFuncao.addEventListener('change', renderizarTabela);
    }
    
    // Fechar modal clicando fora
    const modal = document.getElementById('modal-funcionario');
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                fecharModalFuncionario();
            }
        });
    }
});
