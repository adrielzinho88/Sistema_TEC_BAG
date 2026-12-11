// JavaScript específico para a página de produtos

document.addEventListener('DOMContentLoaded', function() {
    initializeProdutos();
});

function initializeProdutos() {
    console.log('Inicializando página de produtos...');
    
    setupEventListeners();
    loadProdutosList();
    
    console.log('Página de produtos inicializada!');
}

function setupEventListeners() {
    const produtoForm = document.getElementById('produto-form');
    if (produtoForm) {
        produtoForm.addEventListener('submit', handleProdutoSubmit);
    }
}

async function handleProdutoSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());
    
    try {
        if (!data.nome) {
            throw new Error('Nome do produto é obrigatório');
        }
        
        const response = await apiRequest('/produtos', {
            method: 'POST',
            body: JSON.stringify(data)
        });
        
        if (response.success) {
            showSuccess('Produto salvo com sucesso!');
            event.target.reset();
            loadProdutosList();
        } else {
            throw new Error(response.error || 'Erro ao salvar produto');
        }
    } catch (error) {
        console.error('Erro ao salvar produto:', error);
        showError(error.message);
    }
} 

async function loadProdutosList() {
    try {
        const response = await apiRequest('/produtos');
        
        if (response.success && response.data) {
            displayProdutos(response.data);
        } else {
            displayProdutos(getMockProdutos());
        }
    } catch (error) {
        console.warn('Erro ao carregar produtos:', error);
        displayProdutos(getMockProdutos());
    }
}

function getMockProdutos() {
    return [
        { id: 1, nome: 'Tecido Algodão', codigo: 'TC001', tipo: 'tecido', unidade_medida: 'metros' },
        { id: 2, nome: 'Fio Polipropileno', codigo: 'FP001', tipo: 'fio', unidade_medida: 'kg' }
    ];
}

function displayProdutos(produtos) {
    const container = document.getElementById('produtos-list');
    if (!container) return;
    
    if (produtos.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-box"></i>
                <h3>Nenhum produto encontrado</h3>
                <p>Cadastre o primeiro produto</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = produtos.map(produto => `
        <div class="record-item">
            <div class="record-header">
                <div class="record-title">
                    <i class="fas fa-box"></i>
                    <span>${produto.nome}</span>
                </div>
                <div class="record-meta">
                    <span class="record-code">${produto.codigo || 'S/Cód'}</span>
                </div>
            </div>
            <div class="record-content">
                <div class="record-data">
                    <div class="data-item">
                        <span class="data-label">Tipo:</span>
                        <span class="data-value">${produto.tipo || 'N/A'}</span>
                    </div>
                    <div class="data-item">
                        <span class="data-label">Unidade:</span>
                        <span class="data-value">${produto.unidade_medida || 'N/A'}</span>
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

function openProdutoModal() {
    showPopup('Modal de produto em desenvolvimento', 'info', 'Informação');
}