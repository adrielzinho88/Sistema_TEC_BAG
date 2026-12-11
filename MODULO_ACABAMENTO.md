# Módulo de Acabamento - Sistema TEC.BAG

## Visão Geral

Este módulo gerencia o setor de **Acabamento** no sistema TEC.BAG, incluindo máquinas, funcionários e lançamentos de produção.

## Estrutura das Tabelas

### 1. **maquinas_acabamento**

Armazena informações sobre as máquinas do setor de acabamento.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | INTEGER | Chave primária |
| `codigo` | VARCHAR(20) | Código único da máquina (ex: ACAB-001) |
| `nome` | VARCHAR(100) | Nome da máquina |
| `tipo` | VARCHAR(50) | Tipo: Cortadeira, Costura, Impressão, Soldagem, etc. |
| `capacidade_hora` | DECIMAL(8,2) | Capacidade em unidades por hora |
| `meta_diaria` | DECIMAL(10,2) | Meta de produção diária |
| `status` | VARCHAR(30) | Status: Operando, Parada, Manutenção |
| `observacoes` | TEXT | Observações adicionais |
| `ativo` | BOOLEAN | Se a máquina está ativa no sistema |
| `criado_em` | TIMESTAMP | Data/hora de criação do registro |

**Exemplo de dados:**
```python
MaquinaAcabamento(
    codigo='ACAB-001',
    nome='Cortadeira Automática 1',
    tipo='Cortadeira',
    capacidade_hora=500,
    meta_diaria=4000,
    status='Operando'
)
```

---

### 2. **funcionarios_acabamento**

Armazena informações sobre os funcionários do setor de acabamento.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | INTEGER | Chave primária |
| `nome_completo` | VARCHAR(150) | Nome completo do funcionário |
| `email` | VARCHAR(120) | E-mail (único, opcional) |
| `turno` | VARCHAR(50) | Turno de trabalho (1º, 2º, 3º) |
| `funcao` | VARCHAR(80) | Função: Cortador, Costureiro, Operador, etc. |
| `setor` | VARCHAR(30) | Setor (padrão: ACABAMENTO) |
| `ativo` | BOOLEAN | Se o funcionário está ativo |
| `criado_em` | TIMESTAMP | Data/hora de criação do registro |
| `em_treinamento` | BOOLEAN | Se está em treinamento |
| `data_inicio_treinamento` | TIMESTAMP | Data de início do treinamento |
| `user_id` | INTEGER | FK para tabela `user` (opcional) |

**Exemplo de dados:**
```python
FuncionarioAcabamento(
    nome_completo='João Silva Acabamento',
    funcao='Cortador',
    turno='1º Turno',
    setor='ACABAMENTO',
    ativo=True
)
```

---

### 3. **lancamentos_acabamento**

Armazena os lançamentos de produção do setor de acabamento.

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | INTEGER | Chave primária |
| `maquina_id` | INTEGER | FK para `maquinas_acabamento` |
| `funcionario_id` | INTEGER | FK para `funcionarios_acabamento` (opcional) |
| `funcionario_nome` | VARCHAR(100) | Nome do operador (redundância para histórico) |
| `data_lancamento` | DATE | Data do lançamento |
| `hora_lancamento` | TIME | Hora do lançamento |
| `turno` | VARCHAR(20) | Turno (1º, 2º, 3º) |
| `data_hora_registro` | TIMESTAMP | Data/hora de registro no sistema |
| `quantidade_produzida` | DECIMAL(12,2) | Quantidade produzida |
| `unidade_medida` | VARCHAR(20) | Unidade (unidades, peças, kg, etc.) |
| `tipo_produto` | VARCHAR(100) | Tipo de produto trabalhado |
| `lote` | VARCHAR(50) | Número do lote |
| `meta_producao` | DECIMAL(12,2) | Meta do turno |
| `eficiencia` | DECIMAL(5,2) | % de eficiência calculada |
| `quantidade_refugo` | DECIMAL(12,2) | Quantidade de refugo gerado |
| `quantidade_retrabalho` | DECIMAL(12,2) | Quantidade para retrabalho |
| `observacoes` | TEXT | Observações adicionais |
| `usuario_id` | INTEGER | FK para `user` (quem registrou) |
| `em_treinamento` | BOOLEAN | Se o operador estava em treinamento |

**Exemplo de dados:**
```python
LancamentoAcabamento(
    maquina_id=1,
    funcionario_id=1,
    data_lancamento=date.today(),
    turno='1º Turno',
    quantidade_produzida=3500,
    unidade_medida='unidades',
    tipo_produto='Sacos PP',
    meta_producao=4000,
    eficiencia=87.5
)
```

---

## Como Usar

### Criar as Tabelas

```bash
# Via script Python
python scripts/create_acabamento_tables.py

# Via SQL direto (se preferir)
sqlite3 database/TEC_BAG.db < scripts/create_acabamento_tables.sql
# ou para PostgreSQL:
psql -U postgres -d TEC_BAG.PSQL -f scripts/create_acabamento_tables.sql
```

### Inserir Dados de Exemplo

```bash
python scripts/seed_acabamento_dados.py
```

---

## Modelos Python

Os modelos estão definidos em `app/models/acabamento.py`:

- **MaquinaAcabamento**: Modelo para máquinas
- **FuncionarioAcabamento**: Modelo para funcionários
- **LancamentoAcabamento**: Modelo para lançamentos de produção

### Exemplo de Uso

```python
from app.models.acabamento import MaquinaAcabamento, LancamentoAcabamento
from datetime import date

# Criar novo lançamento
lancamento = LancamentoAcabamento(
    maquina_id=1,
    funcionario_id=1,
    data_lancamento=date.today(),
    turno='1º Turno',
    quantidade_produzida=3500,
    meta_producao=4000
)

# Calcular eficiência automaticamente
lancamento.calcular_eficiencia()  # Retorna 87.5%

db.session.add(lancamento)
db.session.commit()

# Consultar produção por período
producao_mes = LancamentoAcabamento.query.filter(
    LancamentoAcabamento.data_lancamento >= inicio_mes,
    LancamentoAcabamento.data_lancamento <= fim_mes
).all()
```

---

## Índices Criados

Para melhorar a performance das consultas:

- `idx_maquinas_acabamento_codigo`: Índice no código da máquina
- `idx_maquinas_acabamento_status`: Índice no status da máquina
- `idx_funcionarios_acabamento_nome`: Índice no nome do funcionário
- `idx_funcionarios_acabamento_turno`: Índice no turno
- `idx_lancamentos_acabamento_data`: Índice na data de lançamento
- `idx_lancamentos_acabamento_maquina`: Índice no ID da máquina
- `idx_lancamentos_acabamento_funcionario`: Índice no ID do funcionário
- `idx_lancamentos_acabamento_turno`: Índice no turno

---

## Arquivos Relacionados

```
app/
├── models/
│   └── acabamento.py          # Modelos SQLAlchemy
scripts/
├── create_acabamento_tables.py    # Script para criar tabelas (Python)
├── create_acabamento_tables.sql   # Script para criar tabelas (SQL)
└── seed_acabamento_dados.py       # Script para inserir dados de exemplo
```

---

## Status da Implementação

- [x] Modelos criados (`app/models/acabamento.py`)
- [x] Script de criação de tabelas (Python)
- [x] Script de criação de tabelas (SQL)
- [x] Script de seed de dados
- [x] Tabelas criadas no banco de dados
- [x] Dados de exemplo inseridos
- [ ] Rotas da API (próximo passo)
- [ ] Interface web (próximo passo)

---

## Próximos Passos

1. **Criar rotas da API** para CRUD de máquinas, funcionários e lançamentos
2. **Criar interface web** para gerenciar o módulo de acabamento
3. **Criar relatórios** de produção por máquina, funcionário e turno
4. **Integrar com dashboard** principal do sistema

---

## Suporte

Se encontrar problemas:

1. Verifique se o banco de dados está rodando
2. Verifique se a variável `DATABASE_URL` está configurada
3. Verifique os logs de erro no terminal

Para mais informações, consulte a documentação principal do sistema.
