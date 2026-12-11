# Módulo de Leituras do Contador - Sistema TEC.BAG

## Visão Geral

Este módulo gerencia as **leituras do contador acumulativo** das máquinas de tecelagem no sistema TEC.BAG (Polijuta).

**Funcionalidades principais:**
- Registro de leituras de produção por máquina e turno
- Cálculo automático de metros e kg produzidos
- Associação com operador, urdumeiro e coringa
- Cálculo de eficiência baseado em metas
- Histórico de produção
- Suporte a treinamento

---

## Estrutura da Tabela

### **leituras_contador**

Armazena todas as leituras do contador das máquinas.

| Campo | Tipo | Descrição | Obrigatório |
|-------|------|-----------|-------------|
| `id` | INTEGER | Chave primária |
| `maquina_id` | INTEGER | FK para `maquinas_tec_bag` |
| `leitura_anterior` | DECIMAL(12,3) | Leitura anterior em metros | - |
| `leitura_atual` | DECIMAL(12,3) | Leitura atual em metros |
| `producao_metros` | DECIMAL(12,3) | Metros produzidos (calculado) | - |
| `producao_kg` | DECIMAL(12,3) | Kg produzidos (calculado) | - |
| `meta_producao_metros` | DECIMAL(12,3) | Meta do turno em metros | - |
| `turno` | VARCHAR(20) | Turno (1° Turno, 2° Turno, 3° Turno) |
| `data_leitura` | DATE | Data da leitura |
| `hora_leitura` | TIME | Hora da leitura | - |
| `data_hora_registro` | DATETIME | Data/hora de registro no sistema | Auto |
| `observacoes` | TEXT | Observações adicionais | - |
| `usuario_id` | INTEGER | FK para `user` (quem registrou) | - |
| `funcionario` | VARCHAR(100) | ID do operador principal | - |
| `urdumeiro` | VARCHAR(100) | ID do urdumeiro | - |
| `coringa` | VARCHAR(100) | ID do funcionário coringa | - |
| `gramatura` | DECIMAL(8,4) | Gramatura do tecido (g/m²) | - |
| `largura` | DECIMAL(6,3) | Largura do tecido (metros) | - |
| `tipo_tecido` | VARCHAR(50) | Tipo de tecido produzido | - |
| `em_treinamento` | BOOLEAN | Se operador estava em treinamento | - |

**Índices:**
- PRIMARY KEY (`id`)
- INDEX (`maquina_id`)
- INDEX (`data_leitura`)
- INDEX (`turno`)
- INDEX (`funcionario`)

---

## Modelo SQLAlchemy

```python
class LeituraContador(db.Model):
    """Modelo para leituras do contador acumulativo da máquina"""
    __tablename__ = 'leituras_contador'
    
    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'), nullable=False)
    leitura_anterior = db.Column(db.Numeric(12, 3))
    leitura_atual = db.Column(db.Numeric(12, 3), nullable=False)
    producao_metros = db.Column(db.Numeric(12, 3))
    producao_kg = db.Column(db.Numeric(12, 3))
    meta_producao_metros = db.Column(db.Numeric(12, 3))
    turno = db.Column(db.String(20), nullable=False)
    data_leitura = db.Column(db.Date, nullable=False)
    hora_leitura = db.Column(db.Time, nullable=True)
    data_hora_registro = db.Column(db.DateTime, default=datetime.now)
    observacoes = db.Column(db.Text)
    usuario_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    funcionario = db.Column(db.String(100))
    urdumeiro = db.Column(db.String(100))
    coringa = db.Column(db.String(100))
    gramatura = db.Column(db.Numeric(8, 4))
    largura = db.Column(db.Numeric(6, 3))
    tipo_tecido = db.Column(db.String(50))
    em_treinamento = db.Column(db.Boolean, default=False)
    
    # Relacionamentos
    maquina = db.relationship('Maquina', backref='leituras_contador', lazy=True)
    
    def to_dict(self):
        """Retorna representação em dicionário"""
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'leitura_atual': float(self.leitura_atual) if self.leitura_atual else None,
            'leitura_anterior': float(self.leitura_anterior) if self.leitura_anterior else None,
            'producao_metros': float(self.producao_metros) if self.producao_metros else None,
            'producao_kg': float(self.producao_kg) if self.producao_kg else None,
            'meta_producao_metros': float(self.meta_producao_metros) if self.meta_producao_metros else None,
            'turno': self.turno,
            'data_leitura': self.data_leitura.isoformat() if self.data_leitura else None,
            'hora_leitura': self.hora_leitura.isoformat() if self.hora_leitura else None,
            'data_hora_registro': self.data_hora_registro.isoformat() if self.data_hora_registro else None,
            'observacoes': self.observacoes,
            'usuario_id': self.usuario_id,
            'funcionario': self.funcionario,
            'urdumeiro': self.urdumeiro,
            'coringa': self.coringa,
            'gramatura': float(self.gramatura) if self.gramatura else None,
            'largura': float(self.largura) if self.largura else None,
            'tipo_tecido': self.tipo_tecido,
            'em_treinamento': self.em_treinamento
        }
```

---

## Rotas da API

### 1. Listar Leituras
```http
GET /leituras-contador?maquina_id=1&data_inicio=2026-03-01&data_fim=2026-03-15&turno=1° Turno
```

**Parâmetros (query):**
- `maquina_id` (opcional): ID da máquina
- `data_inicio` (opcional): Data inicial (YYYY-MM-DD)
- `data_fim` (opcional): Data final (YYYY-MM-DD)
- `turno` (opcional): Turno específico
- `limit` (opcional): Limite de resultados (padrão: 50)

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 123,
      "maquina_id": 1,
      "maquina_nome": "Tear 01",
      "leitura_atual": 156789.0,
      "leitura_anterior": 156500.0,
      "producao_metros": 289.0,
      "producao_kg": 125.4,
      "turno": "1° Turno",
      "data_leitura": "2026-03-16",
      "hora_leitura": "14:30:00",
      "funcionario": "45",
      "urdumeiro": "23",
      "coringa": "67",
      "gramatura": 435.0,
      "largura": 2.1,
      "tipo_tecido": "Big Bag",
      "em_treinamento": false
    }
  ]
}
```

### 2. Registrar Leitura
```http
POST /leituras
Content-Type: application/json
```

**Body:**
```json
{
  "maquina": 1,
  "leitura_atual": 156789,
  "turno": "1° Turno",
  "data_leitura": "2026-03-16",
  "hora_leitura": "14:30",
  "funcionario": "45",
  "urdumeiro": "23",
  "coringa": "67",
  "gramatura": 435,
  "largura": 2.1,
  "tipo_tecido": "Big Bag",
  "em_treinamento": false,
  "observacoes": "Produção normal"
}
```

**Validações:**
- `leitura_atual` deve ser maior que a leitura anterior
- `gramatura` deve estar nas gramaturas suportadas pela máquina
- `tipo_tecido` deve ser um tipo cadastrado
- Não permite leitura duplicada (mesma máquina, turno e data operacional)

**Resposta:**
```json
{
  "success": true,
  "data": {
    "id": 123,
    "leitura_atual": 156789.0,
    "producao_metros": 289.0,
    "producao_kg": 125.4,
    ...
  }
}
```

### 3. Última Leitura por Máquina
```http
GET /leituras/ultima/1?turno=1° Turno
```

**Parâmetros:**
- `turno` (opcional): Filtra pela última leitura do turno específico

**Resposta:**
```json
{
  "success": true,
  "data": {
    "id": 122,
    "leitura_atual": 156500.0,
    "funcionario": "45",
    "urdumeiro": "23",
    "coringa": "67",
    ...
  }
}
```

### 4. Última Leitura por Turno
```http
GET /leituras/ultima-turno/1° Turno
```

---

## Cálculos Automáticos

### Produção em Metros
```python
producao_metros = leitura_atual - leitura_anterior
```

### Produção em KG
```python
# Se gramatura < 10, assume que está em kg/m² (converte para g/m²)
gramatura_gm2 = gramatura * 1000 if gramatura < 10 else gramatura

# Fórmula: metros × largura × gramatura / 1000
producao_kg = (producao_metros × largura × gramatura_gm2) / 1000
```

**Exemplo:**
- Produção: 289 metros
- Largura: 2,10 metros
- Gramatura: 435 g/m²
- **KG = (289 × 2.1 × 435) / 1000 = 264,21 kg**

### Eficiência
```python
# Busca meta cadastrada para: turno + tipo_tecido + gramatura + largura
meta_metros = buscar_meta(turno, tipo_tecido, gramatura, largura)

# Calcula percentual
eficiencia = (producao_metros / meta_metros) × 100
```

---

## Interface JavaScript

### Formulário de Leituras

**Arquivo:** `app/static/js/leituras.js`

#### Estrutura da Linha
Cada tear tem uma linha na tabela com:
- **Tear**: Código/nome da máquina
- **Operador**: Select de operadores filtrados por turno
- **Treinamento**: Toggle sim/não
- **Urdumeiro**: Select de urdumeiros (função URDUMEIRO, TECELAO)
- **Coringa**: Select de coringas (função CORINGA, URDUMEIRO, TECELAO)
- **Tipo Tecido**: Select de tipos suportados pela máquina
- **Leitura Anterior**: Exibe valor automaticamente
- **Leitura Atual**: Input numérico
- **Metros**: Cálculo automático (atual - anterior)
- **Gramatura**: Select de gramaturas suportadas
- **Largura**: Input decimal
- **KG**: Cálculo automático
- **Eficiência**: Percentual vs meta
- **Status**: Pendente/Salvo/Erro

#### Funções Principais

**Carregar última leitura:**
```javascript
async function carregarUltimaLeituraLinha(row, maquina, turno = '', options = {})
```
- Busca última leitura da máquina
- Se turno informado, busca última do turno
- Preenche leitura anterior
- Preenche operador, urdumeiro, coringa do último lançamento

**Preencher dados do último lançamento:**
```javascript
function preencherDadosUltimoLancamentoLinha(row, maquina, leitura)
```
- Preenche operador (com fallback se não existir no select)
- Preenche urdumeiro
- Preenche coringa
- Preenche tipo de tecido
- Preenche gramatura e largura
- Marca se estava em treinamento

**Filtros de colaboradores:**
```javascript
function obterOperadoresFiltrados(turnoSelecionado)  // TECELAO, OPERADOR, URDUMEIRO, CORINGA
function obterUrdumeirosFiltrados(turnoSelecionado)  // TECELAO, URDUMEIRO, CORINGA
function obterCoringasFiltrados(turnoSelecionado)    // CORINGA, URDUMEIRO, TECELAO
```

**Cálculos em tempo real:**
```javascript
function atualizarCalculosLinha(row)
```
- Calcula metros produzidos
- Calcula KG (se gramatura e largura preenchidos)
- Busca meta e calcula eficiência
- Atualiza status da linha

**Validações:**
- Leitura atual > leitura anterior
- Gramatura suportada pela máquina
- Tipo de tecido cadastrado
- Turno obrigatório

#### Envio em Lote
```javascript
async function handleLeiturasSubmit(event)
```
- Percorre todas as linhas da tabela
- Valida cada leitura preenchida
- Envia em paralelo (Promise.allSettled)
- Mostra resultado individual por linha
- Atualiza histórico automaticamente

---

## Regras de Negócio

### 1. Turno Operacional
O sistema usa **turno operacional**, não turno corrido:
- **1° Turno**: 06:00 às 14:00 → pertence ao dia da leitura
- **2° Turno**: 14:00 às 22:00 → pertence ao dia da leitura
- **3° Turno**: 22:00 às 06:00 → pertence ao dia SEGUINTE

**Exemplo:**
- Leitura feita em 15/03/2026 às 23:30 no 3° Turno
- **data_leitura**: 16/03/2026 (dia seguinte)

### 2. Validação de Contador
```python
# Primeira leitura da máquina
if not ultima_leitura:
    leitura_anterior = maquina.contador_inicial or 0
    
# Validação
if leitura_atual <= leitura_anterior:
    raise ValueError("Leitura atual deve ser maior que anterior")
```

### 3. Gramaturas Permitidas
```python
# Máquina tem gramaturas_suportadas = "435,520,580"
gramaturas_permitidas = [435.0, 520.0, 580.0]

if gramatura not in gramaturas_permitidas:
    raise ValueError(f"Gramatura {gramatura} não suportada")
```

### 4. Leitura Única por Turno
Não permite:
- Mesma máquina
- Mesmo turno
- Mesma data operacional

### 5. Funcionários por Turno
Cada select filtra colaboradores pelo turno selecionado, mantendo lógica:
- **Operador**: TECELAO, OPERADOR, URDUMEIRO, CORINGA
- **Urdumeiro**: TECELAO, URDUMEIRO, CORINGA
- **Coringa**: CORINGA, URDUMEIRO, TECELAO

---

## Problemas Corrigidos

### Campo Coringa não Salvava (16/03/2026)
**Sintoma:** Campo visível mas não gravava no banco  
**Causa:** JavaScript não capturava o valor  
**Solução:** Ver [docs/CORRECAO_CAMPO_CORINGA.md](CORRECAO_CAMPO_CORINGA.md)

---

## Arquivos Relacionados

### Backend
- `app/models/Tecelagem.py` - Modelo `LeituraContador`
- `app/routes/producao.py` - Rotas da API

### Frontend
- `app/static/js/leituras.js` - Lógica do formulário
- `app/static/css/styles.css` - Estilos das leituras
- `app/templates/leituras.html` - Template HTML

### Scripts
- `scripts/add_coringa_leituras.py` - Adiciona coluna coringa
- `scripts/add_tipo_tecido_leituras.py` - Adiciona coluna tipo_tecido
- `scripts/add_em_treinamento_column.py` - Adiciona coluna em_treinamento

---

## Exemplo de Uso Completo

### 1. Acesso à Tela
```
http://localhost:5000/leituras
```

### 2. Preencher Formulário
1. Selecionar **Turno** (ex: 1° Turno)
2. Selecionar **Data** (ex: 16/03/2026)
3. Informar **Hora** (ex: 14:00)

### 3. Preencher Linhas
Para cada tear:
1. **Operador**: Seleciona do dropdown (filtrado por turno)
2. **Urdumeiro**: Opcional
3. **Coringa**: Opcional
4. **Tipo Tecido**: Seleciona tipo produzido
5. **Leitura Atual**: Digita valor do contador
6. **Gramatura** e **Largura**: Preenche automaticamente ou ajusta
7. Sistema calcula metros, KG e eficiência em tempo real

### 4. Salvar
Clica em "Salvar Leituras" → envia todas as linhas preenchidas

### 5. Confirmação
- Linhas com sucesso: Status "Salvo" (verde)
- Linhas com erro: Status com mensagem de erro (vermelho)
- Histórico atualiza automaticamente

---

## Performance

### Otimizações Aplicadas
- Bulk loading de funcionários (evita N+1)
- Cache de metas por chave (turno+tipo+gram+larg)
- Pré-carregamento de dados ao carregar página
- Debounce em cálculos automáticos

### Ver Mais
- [docs/OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md)

---

## Testes

### Teste Manual
1. Registrar leitura com todos os campos
2. Verificar cálculos automáticos
3. Salvar e conferir no banco
4. Recarregar página e verificar último valor
5. Trocar turno e verificar filtro de operadores

### Teste de Validação
1. Tentar leitura menor que anterior → deve dar erro
2. Tentar gramatura não suportada → deve dar erro
3. Tentar leitura duplicada → deve dar erro

### Query de Verificação
```sql
-- Ver últimas 10 leituras
SELECT 
    l.id,
    m.nome AS tear,
    l.leitura_atual,
    l.producao_metros,
    l.producao_kg,
    l.turno,
    l.data_leitura,
    f.nome_completo AS operador,
    u.nome_completo AS urdumeiro,
    c.nome_completo AS coringa
FROM leituras_contador l
LEFT JOIN maquinas_tec_bag m ON m.id = l.maquina_id
LEFT JOIN funcionarios f ON f.id = CAST(l.funcionario AS INTEGER)
LEFT JOIN funcionarios u ON u.id = CAST(l.urdumeiro AS INTEGER)
LEFT JOIN funcionarios c ON c.id = CAST(l.coringa AS INTEGER)
ORDER BY l.id DESC
LIMIT 10;
```

---

## Próximas Melhorias

- [ ] Export de leituras para Excel
- [ ] Gráficos de produção por tear
- [ ] Alertas de meta não atingida
- [ ] Histórico de eficiência por operador
- [ ] App mobile para lançamento
