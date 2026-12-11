/**
 * Conversor de Consumo - Extrusão
 * Gerenciamento de materiais e conversões
 */

let materiais = [];

// ============================================================
// INICIALIZAÇÃO
// ============================================================

document.addEventListener('DOMContentLoaded', function() {
    carregarMateriais();
});

// ============================================================
// CARREGAR DADOS
// ============================================================

async function carregarMateriais() {
    try {
        const response = await fetch('/api/extrusao/materiais');
        const data = await response.json();
        
        if (data.success) {
            materiais = data.data;
            renderizarTabelaMateriais();
        } else {
            mostrarErro('Erro ao carregar materiais: ' + data.message);
        }
    } catch (error) {
        console.error('Erro ao carregar materiais:', error);
        mostrarErro('Erro ao carregar materiais: ' + error.message);
    }
}

function renderizarTabelaMateriais() {
    const tbody = document.getElementById('tbody-materiais');
    
    if (materiais.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="4" class="text-center">
                    <i class="fas fa-inbox"></i> Nenhum material cadastrado
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = materiais.map(material => `
        <tr>
            <td><strong>${material.nome}</strong></td>
            <td>${material.unidade_medida}</td>
            <td style="text-align: center;">
                <strong>1 ${material.unidade_medida} = ${formatarNumero(material.peso_por_unidade)} KG</strong>
            </td>
            <td style="text-align: center;">
                <button class="btn btn-sm btn-info" onclick="editarMaterial(${material.id})" 
                        title="Editar">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="excluirMaterial(${material.id})" 
                        title="Excluir">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

// ============================================================
// MODAL MATERIAL
// ============================================================

function abrirModalMaterial(id = null) {
    const modal = document.getElementById('modal-material');
    const titulo = document.getElementById('modal-material-titulo');
    const form = document.getElementById('form-material');
    
    form.reset();
    document.getElementById('material-id').value = '';
    
    if (id) {
        // Modo edição
        const material = materiais.find(m => m.id === id);
        if (material) {
            titulo.innerHTML = '<i class="fas fa-edit"></i> Editar Material';
            document.getElementById('material-id').value = material.id;
            document.getElementById('material-nome').value = material.nome;
            document.getElementById('material-unidade').value = material.unidade_medida;
            document.getElementById('material-peso').value = material.peso_por_unidade;
            document.getElementById('material-observacoes').value = material.observacoes || '';
        }
    } else {
        // Modo criação
        titulo.innerHTML = '<i class="fas fa-plus"></i> Adicionar Material';
    }
    
    modal.style.display = 'flex';
}

function fecharModalMaterial() {
    document.getElementById('modal-material').style.display = 'none';
}

function editarMaterial(id) {
    abrirModalMaterial(id);
}

async function salvarMaterial() {
    const form = document.getElementById('form-material');
    
    if (!form.checkValidity()) {
        form.reportValidity();
        return;
    }
    
    const id = document.getElementById('material-id').value;
    const dados = {
        nome: document.getElementById('material-nome').value.trim(),
        unidade_medida: document.getElementById('material-unidade').value.trim(),
        peso_por_unidade: parseFloat(document.getElementById('material-peso').value),
        observacoes: document.getElementById('material-observacoes').value.trim() || null
    };
    
    try {
        let response;
        
        if (id) {
            // Atualizar
            response = await fetch(`/api/extrusao/materiais/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(dados)
            });
        } else {
            // Criar
            response = await fetch('/api/extrusao/materiais', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(dados)
            });
        }
        
        const data = await response.json();
        
        if (data.success) {
            mostrarSucesso(id ? 'Material atualizado com sucesso!' : 'Material cadastrado com sucesso!');
            fecharModalMaterial();
            await carregarMateriais();
        } else {
            mostrarErro('Erro: ' + data.message);
        }
    } catch (error) {
        console.error('Erro ao salvar material:', error);
        mostrarErro('Erro ao salvar material: ' + error.message);
    }
}

async function excluirMaterial(id) {
    const material = materiais.find(m => m.id === id);
    
    if (!confirm(`Deseja realmente excluir o material "${material.codigo}"?`)) {
        return;
    }
    
    try {
        const response = await fetch(`/api/extrusao/materiais/${id}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarSucesso('Material excluído com sucesso!');
            await carregarMateriais();
        } else {
            mostrarErro('Erro: ' + data.message);
        }
    } catch (error) {
        console.error('Erro ao excluir material:', error);
        mostrarErro('Erro ao excluir material: ' + error.message);
    }
}

// ============================================================
// UTILITÁRIOS
// ============================================================

function formatarNumero(valor) {
    return parseFloat(valor).toLocaleString('pt-BR', {
        minimumFractionDigits: 3,
        maximumFractionDigits: 3
    });
}

function mostrarSucesso(mensagem) {
    alert(mensagem);
}

function mostrarErro(mensagem) {
    alert(mensagem);
}

// Fechar modal ao clicar fora
window.onclick = function(event) {
    const modal = document.getElementById('modal-material');
    if (event.target === modal) {
        fecharModalMaterial();
    }
};
