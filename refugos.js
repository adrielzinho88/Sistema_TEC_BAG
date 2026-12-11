//  - Sistema TEC.BAG - Lançamento de Aparas (Polijuta)
console.log('Inicializando página de aparas...');

document.addEventListener('DOMContentLoaded', () => {
    initializeAparas();
    console.log('Página de aparas inicializada!');
});

function initializeAparas() {
    // Carregar dados iniciais
    carregarAparas();
    atualizarEstatisticas();

    // Filtros (radio buttons)
    document.querySelectorAll('input[name="filtro-periodo"]').forEach(radio => {
        radio.addEventListener('change', () => {
            carregarAparas();
            atualizarEstatisticas();
        });
    });

    // Fechar modal ao clicar fora
    const modal = document.getElementById('modal-apara');
    if (modal) {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                fecharModalApara();
            }
        });
    }
}

// Funções do Modal
function abrirModalApara(aparaId = null) {
    const modal = document.getElementById('modal-apara');
    const modalTitle = document.getElementById('modal-title');
    const btnSalvarText = document.getElementById('btn-salvar-text');
    
    // Resetar formulário
    document.getElementById('apara-form')?.reset();
    document.getElementById('apara-id').value = '';
    
    // Configurar data e hora padrão
    const dataInput = document.getElementById('apara-data');
    const horaInput = document.getElementById('apara-hora');
    
    if (dataInput && !aparaId) {
        dataInput.valueAsDate = new Date();
    }
    
    if (horaInput && !aparaId) {
        const now = new Date();
        horaInput.value = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;
    }
    
    if (aparaId) {
        modalTitle.textContent = 'Editar Lançamento de Apara';
        btnSalvarText.textContent = 'Atualizar';
        carregarAparaParaEdicao(aparaId);
    } else {
        modalTitle.textContent = 'Novo Lançamento de Aparas';
        btnSalvarText.textContent = 'Salvar';
    }
    
    modal.style.display = 'flex';
    setTimeout(() => modal.classList.add('active'), 10);
}

function fecharModalApara() {
    const modal = document.getElementById('modal-apara');
    modal.classList.remove('active');
    setTimeout(() => {
        modal.style.display = 'none';
        document.getElementById('apara-form')?.reset();
    }, 300);
}

async function carregarAparaParaEdicao(id) {
    try {
        const response = await apiRequest(`/refugos/${id}`);
        const apara = response.data;
        
        if (apara) {
            document.getElementById('apara-id').value = apara.id;
            document.getElementById('apara-data').value = apara.data_refugo;
            document.getElementById('apara-hora').value = apara.hora_refugo || '';
            document.getElementById('apara-turno').value = apara.turno || '';
            document.getElementById('apara-peso-kg').value = apara.peso_kg || '';
            document.getElementById('apara-descricao').value = apara.descricao || '';
            document.getElementById('apara-acao-corretiva').value = apara.acao_corretiva || '';
        }
    } catch (error) {
        console.error('Erro ao carregar apara:', error);
        showNotification('Erro ao carregar dados da apara', 'error');
        fecharModalApara();
    }
}

async function salvarApara() {
    const form = document.getElementById('apara-form');
    
    if (!form.checkValidity()) {
        form.reportValidity();
        return;
    }
    
    const aparaId = document.getElementById('apara-id')?.value;
    const formData = new FormData(form);
    
    const aparaData = {
        data_refugo: formData.get('data_apara'),
        hora_refugo: formData.get('hora_apara'),
        turno: formData.get('turno'),
        peso_kg: formData.get('peso_kg') ? parseFloat(formData.get('peso_kg')) : null,
        descricao: formData.get('observacoes'),
        acao_corretiva: formData.get('acao_corretiva')
    };
    
    try {
        const method = aparaId ? 'PUT' : 'POST';
        const url = aparaId ? `/refugos/${aparaId}` : '/refugos';
        
        await apiRequest(url, {
            method: method,
            body: JSON.stringify(aparaData),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const mensagem = aparaId ? 'Apara atualizada com sucesso!' : 'Apara registrada com sucesso!';
        showNotification(mensagem, 'success');
        
        fecharModalApara();
        carregarAparas();
        atualizarEstatisticas();
        
    } catch (error) {
        console.error('Erro ao salvar apara:', error);
        showNotification(`Erro ao salvar apara: ${error.message || 'Erro desconhecido'}`, 'error');
    }
}

function getPeriodoSelecionado() {
    const checked = document.querySelector('input[name="filtro-periodo"]:checked');
    return checked ? checked.value : 'semana';
}

async function carregarAparas() {
    try {
        const periodo = getPeriodoSelecionado();
        
        let url = `/refugos?periodo=${periodo}`;
        
        const response = await apiRequest(url);
        const aparas = response.data || [];
        
        displayAparas(aparas);
        
        console.log('Aparas carregadas:', aparas.length);
    } catch (error) {
        console.error('Erro ao carregar aparas:', error);
        showNotification('Erro ao carregar aparas', 'error');
    }
}

function displayAparas(aparas) {
    const tbody = document.getElementById('aparas-tbody');
    
    if (!aparas || aparas.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" style="text-align: center; padding: 2rem;">
                    <div class="empty-state">
                        <i class="fas fa-inbox" style="font-size: 3rem; color: #ccc; margin-bottom: 1rem;"></i>
                        <p style="color: #999;">Nenhuma apara registrada</p>
                    </div>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = aparas.map(apara => `
        <tr>
            <td>${formatDate(apara.data_refugo)}</td>
            <td>${apara.hora_refugo || '--:--'}</td>
            <td>${apara.turno || 'N/A'}</td>
            <td><strong>${apara.peso_kg ? apara.peso_kg.toFixed(2) : '0.00'} kg</strong></td>
            <td>
                ${apara.descricao ? `<span title="${apara.descricao}">${truncateText(apara.descricao, 50)}</span>` : '<em style="color: #999;">Sem observações</em>'}
            </td>
            <td>
                <button class="btn btn-sm btn-secondary" onclick="abrirModalApara(${apara.id})" title="Editar">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="excluirApara(${apara.id})" title="Excluir">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

async function atualizarEstatisticas() {
    try {
        const periodo = getPeriodoSelecionado();
        const response = await apiRequest(`/refugos/estatisticas?periodo=${periodo}`);
        const stats = response.data || {};
        
        document.getElementById('stat-total').textContent = stats.total_refugos || 0;
        document.getElementById('stat-peso').textContent = `${(stats.total_peso || 0).toFixed(2)} kg`;
        const turnos = stats.total_turnos || {};
        document.getElementById('stat-turno-a').textContent = `${(turnos.turno_a || 0).toFixed(2)} kg`;
        document.getElementById('stat-turno-b').textContent = `${(turnos.turno_b || 0).toFixed(2)} kg`;
        document.getElementById('stat-turno-c').textContent = `${(turnos.turno_c || 0).toFixed(2)} kg`;
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

async function excluirApara(id) {
    if (!confirm('Tem certeza que deseja excluir este registro de apara?')) {
        return;
    }
    
    try {
        await apiRequest(`/refugos/${id}`, { method: 'DELETE' });
        showNotification('Apara excluída com sucesso!', 'success');
        carregarAparas();
        atualizarEstatisticas();
    } catch (error) {
        console.error('Erro ao excluir apara:', error);
        showNotification('Erro ao excluir apara', 'error');
    }
}

async function exportarAparas() {
    try {
        const periodo = document.getElementById('filtro-periodo')?.value || 'semana';
        showNotification('Gerando exportação...', 'info');
        
        // A implementação depende do endpoint do backend
        window.open(`/refugos/exportar?periodo=${periodo}`, '_blank');
        
    } catch (error) {
        console.error('Erro ao exportar:', error);
        showNotification('Erro ao exportar aparas', 'error');
    }
}

// Funções auxiliares
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    try {
        const date = new Date(dateString + 'T00:00:00');
        return date.toLocaleDateString('pt-BR');
    } catch (e) {
        return dateString;
    }
}

function truncateText(text, maxLength) {
    if (!text) return '';
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}
