# Correção do Campo Coringa - Leituras do Contador

**Data**: 16 de março de 2026  
**Módulo**: Polijuta - Leituras do Contador  
**Status**: Corrigido

## Problema Identificado

O campo **coringa** nas leituras do contador do Polijuta não estava sendo salvo no banco de dados, mesmo estando visível e selecionável na interface.

### Sintomas
- Campo de seleção de coringa aparecia na tela
- Usuário conseguia selecionar um funcionário coringa
- Ao salvar, o valor não era persistido no banco
- Não carregava o último valor do turno como fazia com o urdumeiro

## Causa Raiz

### 1. Campo não capturado no JavaScript
No arquivo `app/static/js/leituras.js`, a função `handleLeiturasSubmit` (linha ~1994) estava:
-  Capturando o campo `urdumeiro`
-  **NÃO capturando** o campo `coringa`

```javascript
// Código antigo - sem coringa
const urdumeiro = urdumeiroSelect?.value || '';
// const coringa = coringaSelect?.value || '';   FALTANDO

const payload = {
    maquina: row.dataset.maquinaId,
    leitura_atual: leituraAtual,
    turno,
    data_leitura: dataLeitura,
    funcionario: operadorLinha || undefined,
    urdumeiro: urdumeiro || undefined,
    // coringa: coringa || undefined,   FALTANDO
    ...
};
```

### 2. Função duplicada sem preenchimento de dados
Existiam **duas versões** da função `carregarUltimaLeituraLinha`:
- **Linha 661**: Versão simplificada que NÃO preenchia urdumeiro/coringa
- **Linha 993**: Versão completa com `preencherDadosUltimoLancamentoLinha`

Isso causava inconsistências dependendo de qual função era chamada.

### 3. Preenchimento automático incompleto
A função `preencherDadosUltimoLancamentoLinha` (linha ~915) estava:
- Preenchendo operador
- Preenchendo urdumeiro
- **NÃO preenchendo** coringa

### 4. Chamadas sem passar o turno
Algumas chamadas a `carregarUltimaLeituraLinha` não passavam o parâmetro `turno`, impedindo que os dados específicos do turno fossem carregados.

## Soluções Implementadas

### 1. Captura do campo no formulário (linha ~2029)
```javascript
const urdumeiroSelect = row.querySelector('.urdumeiro-select');
const coringaSelect = row.querySelector('.coringa-select');  // ADICIONADO
const tipoSelect = row.querySelector('.tipo-tecido-select');
```

### 2. Extração do valor selecionado (linha ~2066)
```javascript
const urdumeiro = urdumeiroSelect?.value || '';
const coringa = coringaSelect?.value || '';  // ADICIONADO
```

### 3. Inclusão no payload de envio (linha ~2083)
```javascript
const payload = {
    maquina: row.dataset.maquinaId,
    leitura_atual: leituraAtual,
    turno,
    data_leitura: dataLeitura,
    hora_leitura: horaLeitura,
    funcionario: operadorLinha || undefined,
    em_treinamento: !!emTreinamentoLinha,
    urdumeiro: urdumeiro || undefined,
    coringa: coringa || undefined,  // ADICIONADO
    gramatura,
    largura,
    tipo_tecido: tipoTecido
};
```

### 4. Preenchimento automático (linha ~919)
```javascript
function preencherDadosUltimoLancamentoLinha(row, maquina, leitura) {
    if (!leitura || leitura.is_contador_inicial) return;

    const operadorSelect = row.querySelector('.operador-select-linha');
    const urdumeiroSelect = row.querySelector('.urdumeiro-select');
    const coringaSelect = row.querySelector('.coringa-select');  // ADICIONADO
    const tipoSelect = row.querySelector('.tipo-tecido-select');
    // ...

    // ADICIONADO - Preencher coringa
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
}
```

### 5. Remoção de funções duplicadas
```javascript
// REMOVIDO - Função duplicada e incompleta (linha ~661)
async function carregarUltimaLeituraLinha(row, maquina) { /* ... */ }

// REMOVIDO - Função async duplicada (linha ~664)  
async function atualizarCalculosLinha(row) { /* ... */ }

// MANTIDO - Versão completa (linha ~993)
async function carregarUltimaLeituraLinha(row, maquina, turno = '', options = {}) {
    // Versão completa com suporte a turno
}
```

### 6. Correção das chamadas com turno (linha ~189)
```javascript
// Antes
maquinasOrdenadas.forEach(maquina => {
    const row = criarLinhaLeitura(maquina);
    tabelaBody.appendChild(row);
    carregarUltimaLeituraLinha(row, maquina);  // Sem turno
});

// Depois
maquinasOrdenadas.forEach(maquina => {
    const row = criarLinhaLeitura(maquina);
    tabelaBody.appendChild(row);
    const turnoSelecionado = document.getElementById('leitura-turno')?.value || '';
    carregarUltimaLeituraLinha(row, maquina, turnoSelecionado);  // Com turno
});
```

### 7. Atualização após salvar (linha ~872)
```javascript
// Antes
await carregarUltimaLeituraLinha(row, maquinasData.find(...));  // Sem turno

// Depois
const turnoAtual = document.getElementById('leitura-turno')?.value || '';
await carregarUltimaLeituraLinha(row, maquinasData.find(...), turnoAtual);  // Com turno
```

## Backend (Já estava correto)

O backend já suportava o campo coringa corretamente:

### Modelo (app/models/Tecelagem.py)
```python
class LeituraContador(db.Model):
    __tablename__ = 'leituras_contador'
    # ...
    urdumeiro = db.Column(db.String(100))
    coringa = db.Column(db.String(100))  # Campo existe
    # ...

    def to_dict(self):
        return {
            # ...
            'urdumeiro': self.urdumeiro,
            'coringa': self.coringa,  # Retorna no JSON
            # ...
        }
```

### Rota (app/routes/producao.py - linha ~1095)
```python
@producao_bp.route('/leituras', methods=['POST'])
def registrar_leitura():
    # ...
    leitura_data = {
        'maquina_id': data['maquina'],
        'data_leitura': data_leitura_valor,
        # ...
        'funcionario': data.get('funcionario'),
        'urdumeiro': data.get('urdumeiro'),
        'coringa': data.get('coringa'),  # Aceita coringa
        # ...
    }
```

## Testes Realizados

### Teste 1: Salvamento no banco
 Campo coringa é salvo corretamente na tabela `leituras_contador`

### Teste 2: Carregamento por turno
 Ao selecionar um turno, mostra apenas coringas daquele turno

### Teste 3: Último valor do turno
 Ao mudar de turno, preenche automaticamente com o último coringa usado

### Teste 4: Filtro de opções
 Dropdown de coringa filtra por:
- Função = 'CORINGA', 'URDUMEIRO' ou 'TECELAO'
- Turno selecionado (se houver)

## Resultado Final

Agora o campo **coringa** funciona **exatamente igual ao urdumeiro**:

| Funcionalidade | Urdumeiro | Coringa |
|---------------|-----------|---------|
| Salva no banco |
| Filtra por turno |
| Carrega último do turno |
| Pré-preenche formulário |
| Adiciona opção se não existe |

## Arquivos Modificados

1. **app/static/js/leituras.js**
   - Funções `handleLeiturasSubmit` (2 versões corrigidas)
   - Função `preencherDadosUltimoLancamentoLinha`
   - Função `carregarUltimaLeituraLinha` (removida duplicata)
   - Função `atualizarCalculosLinha` (removida duplicata async)
   - Chamadas em `renderMaquinasTable` e outros locais

## Como Testar

1. Acesse a página de Leituras do Contador
2. Selecione um turno
3. Selecione um funcionário coringa em qualquer linha
4. Preencha os outros campos obrigatórios
5. Clique em "Salvar Leituras"
6. Verifique no banco: `SELECT coringa FROM leituras_contador ORDER BY id DESC LIMIT 5;`
7. Mude de turno e volte - deve manter o último valor

## Observações

- A coluna `coringa` foi adicionada por migração anterior via script `add_coringa_leituras.py`
- O campo aceita NULL (opcional)
- Armazena o ID do funcionário (VARCHAR(100) para compatibilidade)
- Filtro de função: inclui CORINGA, URDUMEIRO e TECELAO

## Próximos Passos

- Implementado e testado
- Documentação criada
- Pronto para produção
