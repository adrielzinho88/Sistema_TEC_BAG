// celula-corte-grade.js - Interface em grade para Produção Célula Corte

let funcionariosCache = [];
let gradeAtual = null;

// Funções auxiliares para o modal
function abrirModal() {
    console.log('Abrindo modal...');
    
    const modal = document.getElementById('modalLancamento');
    
    // Atualizar o título do modal com o nome da máquina
    const nomeMaquina = document.getElementById('lanc-maquina').value;
    const modalTitle = modal.querySelector('.modal-title');
    if (nomeMaquina) {
        modalTitle.textContent = nomeMaquina;
    } else {
        modalTitle.textContent = 'Lançamento de Produção';
    }
    
    // Criar backdrop ANTES de mostrar o modal (para que fique atrás no z-order)
    if (!document.querySelector('.modal-backdrop')) {
        const backdrop = document.createElement('div');
        backdrop.className = 'modal-backdrop fade show';
        // Inserir o backdrop antes do modal no DOM
        modal.parentNode.insertBefore(backdrop, modal);
    }
    
    modal.style.display = 'block';
    modal.classList.add('show');
    document.body.classList.add('modal-open');
    
    // Adicionar handler de clique no próprio modal (não no backdrop)
    modal.onclick = function(e) {
        // Fechar apenas se clicar diretamente no modal (fundo), não nos filhos
        if (e.target === modal) {
            console.log('Clicou no fundo do modal, fechando...');
            fecharModal();
        }
    };
    
    // Focar no primeiro campo editável após um pequeno delay
    setTimeout(() => {
        const primeiroInput = modal.querySelector('input:not([disabled]), select:not([disabled]), textarea:not([disabled])');
        if (primeiroInput) {
            console.log('Focando no campo:', primeiroInput.id);
            primeiroInput.focus();
        }
    }, 150);
    
    console.log('Modal aberto com sucesso');
}

function fecharModal() {
    console.log('Fechando modal...');
    
    const modal = document.getElementById('modalLancamento');
    modal.style.display = 'none';
    modal.classList.remove('show');
    document.body.classList.remove('modal-open');
    modal.onclick = null; // Remover o handler
    
    // Remover backdrop
    const backdrop = document.querySelector('.modal-backdrop');
    if (backdrop) {
        backdrop.remove();
    }
    
    console.log('Modal fechado');
}

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    // Definir data de hoje como padrão
    const hoje = dataLocalISO();
    document.getElementById('filtro-data').value = hoje;
    
    // Carregar funcionários
    carregarFuncionarios();
    
    // Carregar grade inicial
    carregarGrade();
    
    // Event listeners para fechar o modal
    document.querySelectorAll('[data-dismiss="modal"]').forEach(btn => {
        btn.addEventListener('click', fecharModal);
    });
    
    // Fechar modal com ESC
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            const modal = document.getElementById('modalLancamento');
            if (modal.classList.contains('show')) {
                fecharModal();
            }
        }
    });
    
    // Prevenir propagação de cliques dentro do modal
    const modalContent = document.querySelector('.modal-content');
    if (modalContent) {
        modalContent.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }
});

// Máquinas que permitem múltiplos operadores
const maquinasMultiplosOperadores = ['IMP 01', 'IMP 02', 'MAQ 01', 'MAQ_01'];

// Verificar se a máquina permite múltiplos operadores
function permiteMultiplosOperadores(maquina) {
    if (!maquina) return false;
    const maquinaNormalizada = maquina.trim().toUpperCase();
    return maquinasMultiplosOperadores.some(m => maquinaNormalizada.includes(m.replace(' ', '')));
}

// Mostrar/esconder campos de operadores adicionais
function atualizarCamposOperadores() {
    const maquina = document.getElementById('lanc-maquina').value;
    const containerOperadores = document.getElementById('operadores-adicionais');
    
    if (containerOperadores) {
        if (permiteMultiplosOperadores(maquina)) {
            containerOperadores.style.display = 'block';
        } else {
            containerOperadores.style.display = 'none';
            // Limpar campos de operadores adicionais
            document.getElementById('lanc-funcionario2').value = '';
            document.getElementById('lanc-funcionario3').value = '';
        }
    }
}

// Carregar lista de funcionários
async function carregarFuncionarios() {
    try {
        const response = await fetch('/api/celula-corte/funcionarios');
        const result = await response.json();
        
        if (result.success) {
            funcionariosCache = result.data;
            preencherSelectFuncionarios();
        }
    } catch (error) {
        console.error('Erro ao carregar funcionários:', error);
    }
}

function preencherSelectFuncionarios() {
    const selects = [
        document.getElementById('lanc-funcionario'),
        document.getElementById('lanc-funcionario2'),
        document.getElementById('lanc-funcionario3')
    ];
    
    selects.forEach((select, index) => {
        if (!select) return;
        
        if (index === 0) {
            select.innerHTML = '<option value="">Selecione um operador...</option>';
        } else {
            select.innerHTML = '<option value="">Selecione (opcional)...</option>';
        }
        
        funcionariosCache.forEach(func => {
            const option = document.createElement('option');
            option.value = `${func.id}|${func.nome_completo}`;
            option.textContent = func.nome_completo;
            select.appendChild(option);
        });
    });
}

// Carregar grade de produção
async function carregarGrade() {
    const data = document.getElementById('filtro-data').value;
    const turno = document.getElementById('filtro-turno').value;
    
    if (!data) {
        showPopup('Selecione uma data', 'warning', 'Atenção');
        return;
    }
    
    try {
        let url = `/api/celula-corte/grade?data=${data}`;
        if (turno) url += `&turno=${turno}`;
        
        const response = await fetch(url);
        const result = await response.json();
        
        if (result.success) {
            gradeAtual = result.data;
            renderizarGrade(data);
        } else {
            throw new Error(result.error || 'Erro ao carregar grade');
        }
    } catch (error) {
        console.error('Erro:', error);
        showPopup(error.message, 'error', 'Erro');
    }
}

// Renderizar tabela em formato de grade
function renderizarGrade(data) {
    const headerMaquinas = document.getElementById('header-maquinas');
    const corpoGrade = document.getElementById('corpo-grade');
    const headerDataTitulo = document.getElementById('header-data-titulo');
    
    // Atualizar título com a data
    const dataFormatada = new Date(data + 'T00:00:00').toLocaleDateString('pt-BR');
    headerDataTitulo.textContent = `Produção - ${dataFormatada}`;
    
    // Obter máquinas disponíveis
    const maquinas = gradeAtual.maquinas.length > 0 
        ? gradeAtual.maquinas
        : ['MAQ FLAP', 'MAQ 04', 'MAQ 02', 'CORPO'];
    
    headerDataTitulo.colSpan = maquinas.length;
    
    // Renderizar cabeçalho de máquinas
    headerMaquinas.innerHTML = '<th>Horário</th>';
    maquinas.forEach(maquina => {
        headerMaquinas.innerHTML += `<th>${maquina}</th>`;
    });
    
    // Renderizar linhas dos horários
    corpoGrade.innerHTML = '';
    
    gradeAtual.horarios.forEach(([horaInicio, horaFim]) => {
        const horarioKey = `${horaInicio} - ${horaFim}`;
        const tr = document.createElement('tr');
        
        // Coluna de horário
        tr.innerHTML = `<td class="horario-col">${horarioKey}</td>`;
        
        // Colunas de máquinas
        maquinas.forEach(maquina => {
            const td = document.createElement('td');
            const celula = gradeAtual.grade[horarioKey]?.[maquina];
            
            if (celula) {
                // Célula preenchida
                td.className = 'celula-preenchida';
                
                // Montar lista de operadores
                let operadores = [celula.funcionario_nome];
                if (celula.funcionario2_nome) operadores.push(celula.funcionario2_nome);
                if (celula.funcionario3_nome) operadores.push(celula.funcionario3_nome);
                
                const operadoresTexto = operadores.join(', ');
                
                td.innerHTML = `
                    <span class="valor-producao">${celula.quantidade}</span>
                    <span class="operador-nome">${operadoresTexto}</span>
                    <button class="btn btn-sm btn-warning btn-editar-celula" 
                            onclick="editarCelula(${celula.id})">
                        <i class="fas fa-edit"></i>
                    </button>
                `;
                td.onclick = function() { editarCelula(celula.id); };
            } else {
                // Célula vazia
                td.className = 'celula-vazia';
                td.innerHTML = '<span style="color: #ccc;">-</span>';
                td.onclick = function() { 
                    novoCelula(data, horaInicio, horaFim, maquina); 
                };
            }
            
            tr.appendChild(td);
        });
        
        corpoGrade.appendChild(tr);
    });
    
    // Adicionar linha de totais
    const trTotal = document.createElement('tr');
    trTotal.className = 'total-row';
    trTotal.innerHTML = '<td>TOTAL PRODUZIDO</td>';
    
    maquinas.forEach(maquina => {
        const total = gradeAtual.totais[maquina] || 0;
        trTotal.innerHTML += `<td>${total}</td>`;
    });
    
    corpoGrade.appendChild(trTotal);
}

// Abrir modal para nova célula
function novoCelula(data, horaInicio, horaFim, maquina) {
    console.log('Abrindo modal para nova célula:', {data, horaInicio, horaFim, maquina});
    
    limparFormulario();
    
    document.getElementById('lanc-data').value = data;
    document.getElementById('lanc-horario').value = `${horaInicio}|${horaFim}`;
    document.getElementById('lanc-maquina').value = maquina;
    document.getElementById('lanc-turno').value = document.getElementById('filtro-turno').value || 'Turno A';
    
    // Desabilitar campos fixos (data e horário não podem ser alterados)
    document.getElementById('lanc-data').disabled = true;
    document.getElementById('lanc-horario').disabled = true;
    
    // Campos que devem ficar habilitados
    document.getElementById('lanc-turno').disabled = false;
    document.getElementById('lanc-funcionario').disabled = false;
    document.getElementById('lanc-quantidade').disabled = false;
    document.getElementById('lanc-tipo-produto').disabled = false;
    document.getElementById('lanc-lote').disabled = false;
    document.getElementById('lanc-observacoes').disabled = false;
    
    document.getElementById('btn-deletar-lancamento').style.display = 'none';
    
    // Atualizar visibilidade dos campos de operadores adicionais
    atualizarCamposOperadores();
    
    console.log('Campos do formulário configurados. Abrindo modal...');
    abrirModal();
}

// Editar célula existente
async function editarCelula(id) {
    try {
        const response = await fetch(`/api/celula-corte/lancamentos?data_inicio=2020-01-01&data_fim=2030-12-31`);
        const result = await response.json();
        
        if (result.success) {
            const lancamento = result.data.find(l => l.id === id);
            
            if (lancamento) {
                preencherFormulario(lancamento);
                document.getElementById('btn-deletar-lancamento').style.display = 'block';
                abrirModal();
            }
        }
    } catch (error) {
        console.error('Erro ao carregar lançamento:', error);
        showPopup('Erro ao carregar dados do lançamento', 'error', 'Erro');
    }
}

function preencherFormulario(lancamento) {
    console.log('Preenchendo formulário com:', lancamento);
    
    document.getElementById('lancamento-id').value = lancamento.id;
    document.getElementById('lanc-data').value = lancamento.data_lancamento;
    document.getElementById('lanc-turno').value = lancamento.turno;
    document.getElementById('lanc-horario').value = `${lancamento.hora_inicio}|${lancamento.hora_fim}`;
    document.getElementById('lanc-maquina').value = lancamento.maquina;
    document.getElementById('lanc-funcionario').value = `${lancamento.funcionario_id || ''}|${lancamento.funcionario_nome}`;
    
    // Preencher operadores adicionais se existirem
    if (lancamento.funcionario2_id && lancamento.funcionario2_nome) {
        document.getElementById('lanc-funcionario2').value = `${lancamento.funcionario2_id}|${lancamento.funcionario2_nome}`;
    } else {
        document.getElementById('lanc-funcionario2').value = '';
    }
    
    if (lancamento.funcionario3_id && lancamento.funcionario3_nome) {
        document.getElementById('lanc-funcionario3').value = `${lancamento.funcionario3_id}|${lancamento.funcionario3_nome}`;
    } else {
        document.getElementById('lanc-funcionario3').value = '';
    }
    
    document.getElementById('lanc-quantidade').value = lancamento.quantidade_produzida;
    document.getElementById('lanc-tipo-produto').value = lancamento.tipo_produto || '';
    document.getElementById('lanc-lote').value = lancamento.lote || '';
    document.getElementById('lanc-observacoes').value = lancamento.observacoes || '';
    
    // Desabilitar apenas os campos fixos (data e horário)
    document.getElementById('lanc-data').disabled = true;
    document.getElementById('lanc-horario').disabled = true;
    
    // Habilitar campos editáveis
    document.getElementById('lanc-turno').disabled = false;
    document.getElementById('lanc-funcionario').disabled = false;
    document.getElementById('lanc-quantidade').disabled = false;
    document.getElementById('lanc-tipo-produto').disabled = false;
    document.getElementById('lanc-lote').disabled = false;
    document.getElementById('lanc-observacoes').disabled = false;
    
    // Atualizar visibilidade dos campos de operadores adicionais
    atualizarCamposOperadores();
    
    console.log('Formulário preenchido e campos habilitados');
}

function limparFormulario() {
    document.getElementById('form-lancamento').reset();
    document.getElementById('lancamento-id').value = '';
    
    // Reabilitar campos
    document.getElementById('lanc-data').disabled = false;
    document.getElementById('lanc-horario').disabled = false;
}

// Salvar lançamento
async function salvarLancamento() {
    const id = document.getElementById('lancamento-id').value;
    const horario = document.getElementById('lanc-horario').value.split('|');
    const funcionario = document.getElementById('lanc-funcionario').value.split('|');
    
    const dados = {
        data_lancamento: document.getElementById('lanc-data').value,
        turno: document.getElementById('lanc-turno').value,
        hora_inicio: horario[0],
        hora_fim: horario[1],
        maquina: document.getElementById('lanc-maquina').value,
        funcionario_id: funcionario[0] ? parseInt(funcionario[0]) : null,
        funcionario_nome: funcionario[1] || '',
        quantidade_produzida: parseFloat(document.getElementById('lanc-quantidade').value) || 0,
        tipo_produto: document.getElementById('lanc-tipo-produto').value,
        lote: document.getElementById('lanc-lote').value,
        observacoes: document.getElementById('lanc-observacoes').value,
        usuario_registro: '{{ current_user.username if current_user.is_authenticated else "Sistema" }}'
    };
    
    // Adicionar operadores adicionais se a máquina permitir
    if (permiteMultiplosOperadores(dados.maquina)) {
        const funcionario2 = document.getElementById('lanc-funcionario2').value.split('|');
        const funcionario3 = document.getElementById('lanc-funcionario3').value.split('|');
        
        dados.funcionario2_id = funcionario2[0] ? parseInt(funcionario2[0]) : null;
        dados.funcionario2_nome = funcionario2[1] || null;
        dados.funcionario3_id = funcionario3[0] ? parseInt(funcionario3[0]) : null;
        dados.funcionario3_nome = funcionario3[1] || null;
    }
    
    try {
        let response;
        
        if (id) {
            // Atualizar
            response = await fetch(`/api/celula-corte/lancamentos/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(dados)
            });
        } else {
            // Criar novo
            response = await fetch('/api/celula-corte/lancamentos', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(dados)
            });
        }
        
        const result = await response.json();
        
        if (result.success) {
            showPopup(result.message, 'success', 'Sucesso');
            fecharModal();
            carregarGrade();
        } else {
            showPopup(result.error || 'Erro ao salvar', 'error', 'Erro');
        }
    } catch (error) {
        console.error('Erro ao salvar:', error);
        showPopup('Erro ao salvar lançamento', 'error', 'Erro');
    }
}

// Deletar lançamento
document.getElementById('btn-deletar-lancamento').addEventListener('click', async function() {
    const id = document.getElementById('lancamento-id').value;
    
    if (!confirm('Confirmar exclusão?\n\nEsta ação não poderá ser desfeita.')) {
        return;
    }
    
    {
        try {
            const response = await fetch(`/api/celula-corte/lancamentos/${id}`, {
                method: 'DELETE'
            });
            
            const result = await response.json();
            
            if (result.success) {
                showPopup(result.message, 'success', 'Deletado');
                fecharModal();
                carregarGrade();
            } else {
                showPopup(result.error, 'error', 'Erro');
            }
        } catch (error) {
            console.error('Erro:', error);
            showPopup('Erro ao deletar lançamento', 'error', 'Erro');
        }
    }
});

// Exportar para Excel
function exportarParaExcel() {
    const data = document.getElementById('filtro-data').value;
    
    if (!data || !gradeAtual) {
        showPopup('Carregue uma grade primeiro', 'warning', 'Atenção');
        return;
    }
    
    // Criar dados CSV
    const maquinas = gradeAtual.maquinas.length > 0 
        ? gradeAtual.maquinas 
        : ['MAQ FLAP', 'MAQ 04', 'MAQ 02', 'CORPO'];
    
    let csv = 'RAFIBAG - Produção Célula Corte\n';
    csv += `Data: ${new Date(data + 'T00:00:00').toLocaleDateString('pt-BR')}\n\n`;
    csv += 'Horário,' + maquinas.join(',') + '\n';
    
    gradeAtual.horarios.forEach(([horaInicio, horaFim]) => {
        const horarioKey = `${horaInicio} - ${horaFim}`;
        let linha = horarioKey;
        
        maquinas.forEach(maquina => {
            const celula = gradeAtual.grade[horarioKey]?.[maquina];
            linha += ',' + (celula ? celula.quantidade : '-');
        });
        
        csv += linha + '\n';
    });
    
    // Linha de totais
    csv += '\nTOTAL PRODUZIDO';
    maquinas.forEach(maquina => {
        const total = gradeAtual.totais[maquina] || 2;
        csv += ',' + total;
    });
    
    // Download
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `Producao_Celula_Corte_${data}.csv`;
    link.click();
}
