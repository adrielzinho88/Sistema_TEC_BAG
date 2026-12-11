// JavaScript para Gerenciamento de Máquinas de Acabamento
let maquinasData = [];
let maquinaEmEdicao = null;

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

// Carregar máquinas
async function carregarMaquinas() {
    try {
        const response = await apiRequest('/acabamento/maquinas');
        maquinasData = response.data || [];
        atualizarDashboard();
        renderizarTabela();
    } catch (error) {
        console.error('Erro ao carregar máquinas:', error);
        mostrarMensagem('Erro ao carregar máquinas', 'error');
    }
}

// Atualizar dashboard
function atualizarDashboard() {
    const ativas = maquinasData.filter(m => m.ativo && m.status === 'Operando').length;
    const manutencao = maquinasData.filter(m => m.ativo && m.status === 'Manutenção').length;
    const paradas = maquinasData.filter(m => m.ativo && m.status === 'Parada').length;
    const total = maquinasData.filter(m => m.ativo).length;
    
    const elemAtivas = document.getElementById('total-ativas');
    const elemManutencao = document.getElementById('total-manutencao');
    const elemParadas = document.getElementById('total-paradas');
    const elemTotal = document.getElementById('total-maquinas');
    
    if (elemAtivas) elemAtivas.textContent = ativas;
    if (elemManutencao) elemManutencao.textContent = manutencao;
    if (elemParadas) elemParadas.textContent = paradas;
    if (elemTotal) elemTotal.textContent = total;
}

// Renderizar tabela
function renderizarTabela() {
    const tbody = document.getElementById('tabela-maquinas');
    const filtroBusca = document.getElementById('filtro-busca')?.value.toLowerCase() || '';
    const filtroStatus = document.getElementById('filtro-status')?.value || '';
    
    let maquinasFiltradas = maquinasData.filter(m => {
        const matchBusca = !filtroBusca || 
            m.nome.toLowerCase().includes(filtroBusca) || 
            m.codigo.toLowerCase().includes(filtroBusca);
        const matchStatus = !filtroStatus || m.status === filtroStatus;
        return matchBusca && matchStatus;
    });
    
    if (maquinasFiltradas.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="text-center">Nenhuma máquina encontrada</td></tr>';
        return;
    }
    
    tbody.innerHTML = maquinasFiltradas.map(maquina => `
        <tr>
            <td><strong>${maquina.codigo}</strong></td>
            <td>${maquina.nome}</td>
            <td>${maquina.tipo || '-'}</td>
            <td>${maquina.capacidade_hora ? maquina.capacidade_hora.toFixed(2) : '-'}</td>
            <td>${maquina.meta_diaria ? maquina.meta_diaria.toFixed(2) : '-'}</td>
            <td>
                <span class="status-badge ${maquina.status.toLowerCase().replace('ç', 'c').replace('ã', 'a')}">
                    ${maquina.status}
                </span>
            </td>
            <td>
                <button class="btn btn-sm btn-info" onclick="editarMaquina(${maquina.id})">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="excluirMaquina(${maquina.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

// Modal
function abrirModalMaquina() {
    maquinaEmEdicao = null;
    document.getElementById('modal-titulo').textContent = 'Nova Máquina';
    document.getElementById('form-maquina').reset();
    document.getElementById('maquina-id').value = '';
    document.getElementById('maquina-ativo').checked = true;
    document.getElementById('modal-maquina').classList.add('show');
}

function fecharModalMaquina() {
    document.getElementById('modal-maquina').classList.remove('show');
    maquinaEmEdicao = null;
}

// Editar máquina
function editarMaquina(id) {
    const maquina = maquinasData.find(m => m.id === id);
    if (!maquina) return;
    
    maquinaEmEdicao = maquina;
    document.getElementById('modal-titulo').textContent = 'Editar Máquina';
    document.getElementById('maquina-id').value = maquina.id;
    document.getElementById('maquina-codigo').value = maquina.codigo;
    document.getElementById('maquina-nome').value = maquina.nome;
    document.getElementById('maquina-tipo').value = maquina.tipo || '';
    document.getElementById('maquina-status').value = maquina.status;
    document.getElementById('maquina-capacidade').value = maquina.capacidade_hora || '';
    document.getElementById('maquina-meta').value = maquina.meta_diaria || '';
    document.getElementById('maquina-observacoes').value = maquina.observacoes || '';
    document.getElementById('maquina-ativo').checked = maquina.ativo;
    
    document.getElementById('modal-maquina').classList.add('show');
}

// Salvar máquina
async function salvarMaquina() {
    const form = document.getElementById('form-maquina');
    
    if (!form.checkValidity()) {
        form.reportValidity();
        return;
    }
    
    const dados = {
        codigo: document.getElementById('maquina-codigo').value.trim(),
        nome: document.getElementById('maquina-nome').value.trim(),
        tipo: document.getElementById('maquina-tipo').value,
        status: document.getElementById('maquina-status').value,
        capacidade_hora: parseFloat(document.getElementById('maquina-capacidade').value) || null,
        meta_diaria: parseFloat(document.getElementById('maquina-meta').value) || null,
        observacoes: document.getElementById('maquina-observacoes').value.trim(),
        ativo: document.getElementById('maquina-ativo').checked
    };
    
    try {
        const id = document.getElementById('maquina-id').value;
        const url = id ? `/acabamento/maquinas/${id}` : '/acabamento/maquinas';
        const method = id ? 'PUT' : 'POST';
        
        const response = await apiRequest(url, {
            method: method,
            body: JSON.stringify(dados)
        });
        
        if (response.success) {
            mostrarMensagem(response.message || 'Máquina salva com sucesso!', 'success');
            fecharModalMaquina();
            await carregarMaquinas();
        } else {
            mostrarMensagem(response.message || 'Erro ao salvar máquina', 'error');
        }
    } catch (error) {
        console.error('Erro ao salvar máquina:', error);
        mostrarMensagem('Erro ao salvar máquina', 'error');
    }
}

// Excluir máquina
async function excluirMaquina(id) {
    if (!confirm('Tem certeza que deseja excluir esta máquina?')) return;
    
    try {
        const response = await apiRequest(`/acabamento/maquinas/${id}`, {
            method: 'DELETE'
        });
        
        if (response.success) {
            mostrarMensagem('Máquina excluída com sucesso!', 'success');
            await carregarMaquinas();
        } else {
            mostrarMensagem(response.message || 'Erro ao excluir máquina', 'error');
        }
    } catch (error) {
        console.error('Erro ao excluir máquina:', error);
        mostrarMensagem('Erro ao excluir máquina', 'error');
    }
}

// Mensagens
function mostrarMensagem(mensagem, tipo = 'info') {
    // Implementação simples - pode ser melhorada
    alert(mensagem);
}

// Event Listeners
document.addEventListener('DOMContentLoaded', function() {
    carregarMaquinas();
    
    // Filtros
    const filtroBusca = document.getElementById('filtro-busca');
    if (filtroBusca) {
        filtroBusca.addEventListener('input', renderizarTabela);
    }
    
    const filtroStatus = document.getElementById('filtro-status');
    if (filtroStatus) {
        filtroStatus.addEventListener('change', renderizarTabela);
    }
    
    // Fechar modal clicando fora
    const modal = document.getElementById('modal-maquina');
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                fecharModalMaquina();
            }
        });
    }
});
