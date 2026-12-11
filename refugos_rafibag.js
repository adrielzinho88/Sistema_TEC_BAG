// JavaScript para página de Refugos RAFIBAG - Versão Simplificada com Modal

let maquinasRafibag = [];
let editandoRefugoId = null;

// Mapeamento de tipos de refugo por código de máquina
const tiposRefugoPorMaquina = {
    'MAQ 03': ['Refugo Laminado Leve', 'Refugo Fundo Convencional', 'Refugo Fundo Laminado'],
    'MAQ 09': ['Refugo Laminado Leve', 'Refugo Fundo Convencional', 'Refugo Fundo Laminado'],
    'MAQ 02': ['Refugo Laminado Leve'],
    'MAQ 04': ['Refugo Fundo Convencional'],
    'IMP 01': ['Refugo Corpo Colorido'],
    'IMP 02': ['Refugo Corpo Colorido'],
    'MAQ_01': ['Refugo de Tecelagem', 'Refugo de Corte'],
    'MAQ 01': ['Refugo de Tecelagem', 'Refugo de Corte']
};

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    console.log('Inicializando página de Refugos RAFIBAG (Modal Simplificado)...');
    initializeRefugos();
});

async function initializeRefugos() {
    // Definir data atual
    const hoje = new Date().toISOString().split('T')[0];
    document.getElementById('refugo-data').value = hoje;
    
    // Carregar dados iniciais
    await carregarMaquinas();
    await carregarRefugos();
    await carregarEstatisticas();
    
    console.log('Página de Refugos RAFIBAG inicializada!');
}

// Função para atualizar dados baseados nos filtros
async function aplicarFiltros() {
    await carregarRefugos();
    await carregarEstatisticas();
}

// FUNÇÕES DO MODAL
function abrirModalRefugo() {
    editandoRefugoId = null;
    document.getElementById('modal-title').textContent = 'Novo Refugo';
    document.getElementById('btn-salvar-text').textContent = 'Salvar';
    
    // Limpar formulário
    document.getElementById('refugo-form').reset();
    const hoje = new Date().toISOString().split('T')[0];
    document.getElementById('refugo-data').value = hoje;
    document.getElementById('refugo-turno').value = 'Horário Comercial';
    
    // Limpar e ocultar select de tipo de refugo
    const containerTipo = document.getElementById('container-tipo-refugo');
    const selectTipo = document.getElementById('refugo-tipo');
    if (containerTipo) containerTipo.style.display = 'none';
    if (selectTipo) selectTipo.innerHTML = '<option value="">Selecione o tipo</option>';
    
    // Abrir modal
    document.getElementById('modal-refugo').classList.add('active');
}

function fecharModalRefugo() {
    document.getElementById('modal-refugo').classList.remove('active');
    editandoRefugoId = null;
}

async function salvarRefugo() {
    const data = document.getElementById('refugo-data').value;
    const maquinaId = document.getElementById('refugo-maquina').value;
    const tipoRefugo = document.getElementById('refugo-tipo').value;
    const pesoKg = document.getElementById('refugo-peso-kg').value;
    const descricao = document.getElementById('refugo-descricao').value;
    
    // Validação
    if (!data) {
        showNotification('Informe a data do refugo', 'error');
        return;
    }
    if (!maquinaId) {
        showNotification('Selecione uma máquina', 'error');
        return;
    }
    
    // Validar tipo de refugo se o container estiver visível
    const containerTipo = document.getElementById('container-tipo-refugo');
    if (containerTipo && containerTipo.style.display !== 'none' && !tipoRefugo) {
        showNotification('Selecione o tipo de refugo', 'error');
        return;
    }
    
    if (!pesoKg || parseFloat(pesoKg) <= 0) {
        showNotification('Informe o peso em kg', 'error');
        return;
    }
    
    const payload = {
        data_refugo: data,
        maquina_id: parseInt(maquinaId),
        turno: 'Horário Comercial',
        peso_kg: parseFloat(pesoKg),
        descricao: descricao || null,
        tipo_defeito: tipoRefugo || 'Refugo de Corte',
        gravidade: 'MEDIA',
        usuario_registro: window.currentUser?.username || 'Sistema'
    };
    
    try {
        let response;
        if (editandoRefugoId) {
            response = await apiRequest(`/refugos-rafibag/${editandoRefugoId}`, {
                method: 'PUT',
                body: JSON.stringify(payload)
            });
        } else {
            response = await apiRequest('/refugos-rafibag', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
        }
        
        if (response.success) {
            showNotification(response.message || 'Refugo salvo com sucesso!', 'success');
            fecharModalRefugo();
            await carregarRefugos();
            await carregarEstatisticas();
        } else {
            showNotification(response.error || 'Erro ao salvar refugo', 'error');
        }
    } catch (error) {
        console.error('Erro ao salvar refugo:', error);
        showNotification('Erro ao salvar refugo', 'error');
    }
}

// Fechar modal ao clicar fora
document.addEventListener('click', function(e) {
    const modal = document.getElementById('modal-refugo');
    if (e.target === modal) {
        fecharModalRefugo();
    }
});

// Tecla Esc para fechar modal
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        fecharModalRefugo();
    }
});

// Atualizar tipos de refugo conforme máquina selecionada
function atualizarTiposRefugo() {
    const selectMaquina = document.getElementById('refugo-maquina');
    const selectTipo = document.getElementById('refugo-tipo');
    const containerTipo = document.getElementById('container-tipo-refugo');
    
    if (!selectMaquina || !selectTipo || !containerTipo) return;
    
    const maquinaId = selectMaquina.value;
    if (!maquinaId) {
        containerTipo.style.display = 'none';
        selectTipo.innerHTML = '<option value="">Selecione o tipo</option>';
        return;
    }
    
    // Encontrar a máquina selecionada
    const maquina = maquinasRafibag.find(m => m.id == maquinaId);
    if (!maquina) {
        containerTipo.style.display = 'none';
        return;
    }
    
    // Buscar tipos de refugo pelo código da máquina
    const codigo = maquina.codigo.trim().toUpperCase();
    let tiposDisponiveis = null;
    
    // Verificar mapeamento direto e variações
    for (const [key, tipos] of Object.entries(tiposRefugoPorMaquina)) {
        if (codigo === key.toUpperCase() || codigo.includes(key.toUpperCase()) || key.toUpperCase().includes(codigo)) {
            tiposDisponiveis = tipos;
            break;
        }
    }
    
    if (tiposDisponiveis && tiposDisponiveis.length > 0) {
        // Preencher o select com os tipos disponíveis
        selectTipo.innerHTML = '<option value="">Selecione o tipo</option>';
        tiposDisponiveis.forEach(tipo => {
            const option = document.createElement('option');
            option.value = tipo;
            option.textContent = tipo;
            selectTipo.appendChild(option);
        });
        containerTipo.style.display = 'block';
    } else {
        // Nenhum tipo específico - ocultar select
        containerTipo.style.display = 'none';
        selectTipo.innerHTML = '<option value="">Selecione o tipo</option>';
    }
}

async function carregarMaquinas() {
    try {
        console.log('🔍 Carregando máquinas da Célula de Corte...');
        
        // Buscar máquinas da Célula de Corte (com acento para ILIKE funcionar)
        const response = await apiRequest('/maquinas-rafibag?setor=célula de corte');
        
        console.log('📊 Quantidade de máquinas encontradas:', response.data ? response.data.length : 0);
        
        if (response.success && response.data) {
            maquinasRafibag = response.data.sort((a, b) => 
                (a.codigo || a.nome).localeCompare(b.codigo || b.nome, 'pt-BR', { numeric: true })
            );
            
            // Preencher select de máquina no formulário
            const selectMaquina = document.getElementById('refugo-maquina');
            if (selectMaquina) {
                selectMaquina.innerHTML = '<option value="">Selecione a máquina</option>';
                maquinasRafibag.forEach(maquina => {
                    const option = document.createElement('option');
                    option.value = maquina.id;
                    option.textContent = `${maquina.codigo} - ${maquina.nome}`;
                    selectMaquina.appendChild(option);
                });
            }
            
            // Preencher filtro de máquinas
            const filtroMaquina = document.getElementById('filtro-maquina');
            if (filtroMaquina) {
                filtroMaquina.innerHTML = '<option value="">Todas Máquinas</option>';
                maquinasRafibag.forEach(maquina => {
                    const option = document.createElement('option');
                    option.value = maquina.id;
                    option.textContent = `${maquina.codigo} - ${maquina.nome}`;
                    filtroMaquina.appendChild(option);
                });
            }
        } else {
            console.warn('⚠️ Nenhuma máquina encontrada');
            if (response.error) {
                showNotification(`Erro ao carregar máquinas: ${response.error}`, 'error');
            }
        }
    } catch (error) {
        console.error('❌ Erro ao carregar máquinas:', error);
        showNotification('Erro ao carregar máquinas', 'error');
    }
}

async function carregarRefugos() {
    try {
        const periodo = document.getElementById('filtro-periodo')?.value || 'semana';
        const maquinaId = document.getElementById('filtro-maquina')?.value || '';
        
        // Montar endpoint com os parâmetros que a API espera
        let endpoint = '/refugos-rafibag?';
        endpoint += `periodo=${periodo}&`;
        if (maquinaId) endpoint += `maquina_id=${maquinaId}&`;
        
        console.log('📡 Carregando refugos com endpoint:', endpoint);
        
        const response = await apiRequest(endpoint);
        
        console.log('📊 Resposta da API:', response);
        
        if (response.success && response.data) {
            console.log('✅ Total de refugos recebidos:', response.data.length);
            exibirRefugos(response.data);
        } else {
            console.warn('⚠️ Nenhum refugo retornado ou erro na resposta');
            exibirRefugos([]);
        }
    } catch (error) {
        console.error('❌ Erro ao carregar refugos:', error);
        exibirRefugos([]);
    }
}

function exibirRefugos(refugos) {
    const tbody = document.getElementById('refugos-tbody');
    if (!tbody) {
        console.error('❌ Elemento refugos-tbody não encontrado!');
        return;
    }
    
    console.log('📋 Exibindo refugos na tabela:', refugos.length, 'itens');
    
    if (refugos.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; padding: 2rem; color: #999;"><i class="fas fa-exclamation-triangle" style="font-size: 2rem; margin-bottom: 1rem; display: block;"></i>Nenhum refugo registrado no período selecionado</td></tr>';
        return;
    }
    
    // Log do primeiro item para debug
    if (refugos.length > 0) {
        console.log('🔍 Exemplo de refugo:', refugos[0]);
    }
    
    tbody.innerHTML = refugos.map(refugo => {
        const dataFormatada = formatarData(refugo.data_refugo);
        const maquina = `${refugo.maquina_codigo || ''} - ${refugo.maquina_nome || 'N/A'}`.trim().replace(/^-\s*/, '');
        const tipoRefugo = refugo.tipo_defeito || '-';
        const pesoKg = refugo.peso_kg ? `${refugo.peso_kg.toFixed(2)} kg` : '-';
        const observacoes = refugo.descricao || '-';
        const turno = refugo.turno || '-';
        
        return `<tr><td>${dataFormatada}</td><td>${maquina}</td><td><span class="badge badge-info">${tipoRefugo}</span></td><td>${turno}</td><td><strong>${pesoKg}</strong></td><td style="max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${observacoes}">${observacoes}</td><td><div class="refugo-actions"><button class="btn btn-sm btn-secondary btn-icon" onclick="editarRefugo(${refugo.id})" title="Editar"><i class="fas fa-edit"></i></button><button class="btn btn-sm btn-error btn-icon" onclick="excluirRefugo(${refugo.id})" title="Excluir"><i class="fas fa-trash"></i></button></div></td></tr>`;
    }).join('');
    
    console.log('✅ Tabela de refugos atualizada com sucesso');
}

async function carregarEstatisticas() {
    try {
        const periodo = document.getElementById('filtro-periodo')?.value || 'semana';
        const response = await apiRequest(`/refugos-rafibag/estatisticas?periodo=${periodo}`);
        
        if (response.success && response.data) {
            const stats = response.data;
            
            document.getElementById('stat-total-refugos').textContent = stats.total_refugos || 0;
            document.getElementById('stat-total-kg').textContent = `${(stats.total_kg || 0).toFixed(2)} kg`;
            
            const mediaKg = stats.total_refugos > 0 ? (stats.total_kg / stats.total_refugos) : 0;
            document.getElementById('stat-media-kg').textContent = `${mediaKg.toFixed(2)} kg`;
            
            document.getElementById('stat-hoje').textContent = `${(stats.hoje_kg || 0).toFixed(2)} kg`;
        }
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

async function editarRefugo(id) {
    try {
        const response = await apiRequest(`/refugos-rafibag/${id}`);
        
        if (response.success && response.data) {
            const refugo = response.data;
            editandoRefugoId = id;
            
            // Preencher formulário
            document.getElementById('refugo-data').value = refugo.data_refugo;
            document.getElementById('refugo-maquina').value = refugo.maquina_id;
            
            // Atualizar tipos de refugo baseado na máquina
            atualizarTiposRefugo();
            
            // Aguardar um momento para o select ser preenchido antes de definir o valor
            setTimeout(() => {
                if (refugo.tipo_defeito) {
                    document.getElementById('refugo-tipo').value = refugo.tipo_defeito;
                }
            }, 100);
            
            document.getElementById('refugo-peso-kg').value = refugo.peso_kg || '';
            document.getElementById('refugo-descricao').value = refugo.descricao || '';
            
            // Atualizar modal
            document.getElementById('modal-title').textContent = 'Editar Refugo';
            document.getElementById('btn-salvar-text').textContent = 'Atualizar';
            
            // Abrir modal
            document.getElementById('modal-refugo').classList.add('active');
            
            showNotification('Refugo carregado para edição', 'info');
        }
    } catch (error) {
        console.error('Erro ao carregar refugo:', error);
        showNotification('Erro ao carregar refugo para edição', 'error');
    }
}

async function excluirRefugo(id) {
    if (!confirm('Tem certeza que deseja excluir este refugo?')) {
        return;
    }
    
    try {
        const response = await apiRequest(`/refugos-rafibag/${id}`, {
            method: 'DELETE'
        });
        
        if (response.success) {
            showNotification(response.message || 'Refugo excluído com sucesso!', 'success');
            await carregarRefugos();
            await carregarEstatisticas();
        } else {
            showNotification(response.error || 'Erro ao excluir refugo', 'error');
        }
    } catch (error) {
        console.error('Erro ao excluir refugo:', error);
        showNotification('Erro ao excluir refugo', 'error');
    }
}

function exportarRefugos() {
    showNotification('Funcionalidade de exportação em desenvolvimento', 'info');
}

function formatarData(dataStr) {
    if (!dataStr) return 'N/A';
    const data = new Date(dataStr + 'T00:00:00');
    return data.toLocaleDateString('pt-BR');
}

function showNotification(message, type = 'info') {
    if (window.showNotification) {
        window.showNotification(message,  type);
        return;
    }
    
    alert(message);
}
