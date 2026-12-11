# Otimizações N+1 Aplicadas

## Problema Identificado
- **Sintoma**: pgAdmin4 mostrando 15 tuples fetched / 1.200 tuples returned (ratio 80:1)
- **Causa Raiz**: 26 padrões N+1 identificados no código, causando centenas de queries redundantes
- **Impacto**: Picos de carga no banco mesmo sem usuários ativos, risco de travamento

## Análise Realizada
Criamos ferramentas de diagnóstico:
- `scripts/analisar_n1_queries.py` - Análise estática que encontrou 26 problemas
- `scripts/diagnostico_n1_queries.py` - Monitor runtime com alertas de performance
- `app/utils/query_monitor.py` - Utilitário de monitoramento de queries

## Otimizações Aplicadas

### 1. app/__init__.py - Otimizações de Infraestrutura
**Problema**: Schema checks executando em toda requisição
**Solução**:
- Cache global `_SCHEMA_CHECKED` para executar verificação apenas 1x
- Suporte a `SKIP_SCHEMA_CHECK=1` para desabilitar em produção
- Pool de conexões otimizado: `pool_size=5, max_overflow=10, pool_recycle=3600`
- Teardown handlers para limpeza automática de sessões

```python
# Antes: verificação a cada request
ensure_schema_compatibility()  # Executava sempre

# Depois: cache com flag global
if not _SCHEMA_CHECKED and not skip_check:
    ensure_schema_compatibility()
    _SCHEMA_CHECKED = True
```

### 2. app/routes/producao.py (linha ~1220) - Bulk Load Funcionários
**Problema**: Loop buscando funcionário por ID individualmente
**Impacto**: 100 leituras = 100 queries de funcionários
**Solução**: Bulk loading com `.filter(id.in_(ids))`

```python
# Antes (N+1):
for leitura in resultados:
    funcionario = Funcionario.query.get(leitura.funcionario)  # N queries

# Depois (otimizado):
funcionario_ids = list(set([l.funcionario for l in resultados]))
funcionarios = Funcionario.query.filter(Funcionario.id.in_(funcionario_ids)).all()
funcionarios_dict = {f.id: f for f in funcionarios}  # 1 query
```

### 3. app/routes/acabamento.py (linha ~89) - Batch Lancamentos
**Problema**: Criação de lançamentos em batch buscando funcionário por ID
**Impacto**: 50 lançamentos = 50 queries
**Solução**: Pré-carregamento de todos os funcionários

```python
# Antes: query dentro do loop de criação
for item in items:
    funcionario = FuncionarioAcabamento.query.get(item['funcionario_id'])

# Depois: bulk load antes do loop
funcionario_ids = [item['funcionario_id'] for item in items]
funcionarios = FuncionarioAcabamento.query.filter(id.in_(ids)).all()
funcionarios_dict = {f.id: f for f in funcionarios}
```

### 4. app/routes/metas.py (linhas 549-750) - CRÍTICO - Ranking de Operadores
**Problema**: Loop de cálculo de bônus com 3 queries por operador
**Impacto**: 100 operadores × 3 queries = 300+ queries por requisição
**Esta era a CAUSA PRINCIPAL do ratio 80:1**

#### Queries Eliminadas:

**a) leituras_individuais** (linha 628)
```python
# Antes: query dentro do loop
for item in ranking:
    leituras = LeituraContador.query.filter(
        LeituraContador.funcionario == item.id,
        LeituraContador.turno == turno_operador,
        ...
    ).all()  # 100 queries!

# Depois: bulk load + index
# ANTES DO LOOP:
funcionario_ids = [item.id for item in ranking]
todas_leituras = LeituraContador.query.filter(
    LeituraContador.funcionario.in_(funcionario_ids),
    ...
).all()  # 1 query

leituras_por_func_turno = defaultdict(list)
for leitura in todas_leituras:
    key = (leitura.funcionario, leitura.turno)
    leituras_por_func_turno[key].append(leitura)

# DENTRO DO LOOP:
key = (item.id, turno_operador)
leituras_individuais = leituras_por_func_turno.get(key, [])  # O(1) lookup
```

**b) leituras_modal** (linha 656)
```python
# Antes: segunda query dentro do loop
leituras_modal_query = LeituraContador.query.filter(
    LeituraContador.funcionario == item.id,
    ...
).all()  # Mais 100 queries!

# Depois: reutiliza mesmo dicionário
key = (item.id, turno_operador)
leituras_modal = leituras_por_func_turno.get(key, [])
leituras_modal = [l for l in leituras_modal if l.producao_metros is not None]
```

**c) tipos_produzidos** (linha 692)
```python
# Antes: terceira query dentro do loop
tipos_produzidos = db.session.query(LeituraContador.tipo_tecido).distinct().filter(
    LeituraContador.funcionario == item.id,
    ...
).all()  # Mais 100 queries!

# Depois: bulk load com set
# ANTES DO LOOP:
tipos_query = db.session.query(
    LeituraContador.funcionario,
    LeituraContador.turno,
    LeituraContador.tipo_tecido
).distinct().filter(
    LeituraContador.funcionario.in_(funcionario_ids),
    ...
).all()  # 1 query

tipos_por_func_turno = defaultdict(set)
for func_id, turno, tipo in tipos_query:
    if tipo:
        tipos_por_func_turno[(func_id, turno)].add(tipo)

# DENTRO DO LOOP:
key = (item.id, turno_operador)
tipos_produzidos_set = tipos_por_func_turno.get(key, set())
tipos_produzidos_list = list(tipos_produzidos_set)
```

#### Resultado da Otimização em metas.py:
- **Antes**: 3 queries × 100 operadores = ~300 queries
- **Depois**: 2 queries (independente do número de operadores)
- **Redução**: ~99% menos queries
- **Complexidade**: O(N²) → O(N)

## Métricas Esperadas

### Antes das Otimizações:
- Tuples fetched: 15
- Tuples returned: 1.200
- Ratio: 80:1 (CRÍTICO)
- Queries por requisição /metas: 300+
- Tempo de resposta: Lento, com picos

### Depois das Otimizações (Estimado):
- Tuples fetched: 30-50
- Tuples returned: 30-50  
- Ratio: ~1:1 (SAUDÁVEL)
- Queries por requisição /metas: 2-5
- Tempo de resposta: Melhora significativa

## Problemas Remanescentes

O analisador estático identificou **26 padrões N+1** no total. Foram corrigidos os mais críticos.

### CORRIGIDO - Background Jobs (CRÍTICO)
**app/routes/producao.py** - Rotas de Paradas com Polling Periódico
- **Linha 2302** - GET `/paradas` (rafibag/tecelagem)
- **Linha 3301** - GET `/paradas-polijuta` 

**Problema Identificado:**
- JavaScript em [manutencao.js](app/static/js/manutencao.js#L986) executa `setInterval` a cada 30 segundos
- Chama `/paradas-polijuta?status=Em Andamento` ou `/paradas?status=Em Andamento`
- Cada requisição retornava até 50 paradas (per_page=50)
- **Lazy loading** em `ParadaMaquina.to_dict()` e `ParadaMaquinaPolijuta.to_dict()`:
  - Acesso a `self.maquina.nome`, `self.maquina.codigo`, `self.maquina.status` → 1 query por parada
  - Acesso a `self.funcionario.nome_completo` → 1 query por parada
- **50 paradas × 2 queries = 100 queries A CADA 30 SEGUNDOS**
- **Mesmo sem usuários ativos**, causing picos constantes de tuples no pgAdmin4

**Solução Aplicada:**
```python
# Antes:
query = ParadaMaquinaPolijuta.query

# Depois:
from sqlalchemy.orm import joinedload

query = ParadaMaquinaPolijuta.query.options(
    joinedload(ParadaMaquinaPolijuta.maquina),
    joinedload(ParadaMaquinaPolijuta.funcionario)
)
```

**Impacto:**
- 100 queries → 1 query (com JOINs) a cada 30 segundos
- **Redução de 99% nas queries periódicas**
- Elimina picos de tuples quando sistema está ocioso
- Models `ParadaMaquina` e `ParadaMaquinaPolijuta` ambos corrigidos

### Pendentes de Correção:
1. **app/routes/metas.py** - Linha 317 - Primeiro loop `for item in ranking`
   - 3 queries por item: tipo_tecido, gramatura, largura
   - Impacto: médio (menos usado que o segundo loop)

2. **app/routes/producao.py** - 5 padrões adicionais identificados
   - Diversos loops com `.all()` seguidos de iteração
   - Requerem análise caso a caso

3. **Outros arquivos**:
   - nao_conforme.py: 1 padrão
   - tipos_tecidos.py: 1 padrão (linha 332)
   - atas.py, atas_supra.py, funcionarios.py: 3 padrões

## Como Validar as Otimizações

### 1. Verificar Ratio no pgAdmin4
```sql
-- Ver estatísticas de tuples
SELECT 
    datname,
    tup_fetched,
    tup_returned,
    tup_fetched::float / NULLIF(tup_returned, 0) as ratio
FROM pg_stat_database
WHERE datname = 'seu_banco';
```

### 2. Usar Diagnostic Tool
```bash
# Executar app com monitoramento
python scripts/diagnostico_n1_queries.py

# Alertas automáticos se:
# - Mais de 50 queries por request
# - Request demora mais de 500ms
```

### 3. Teste de Carga
```bash
# Acessar endpoint crítico
curl http://localhost:5000/metas?periodo=mensal&data_referencia=2024-01

# Verificar logs - deve mostrar ~2-3 queries em vez de 300+
```

## Padrão de Otimização (Template)

Para corrigir outros N+1 no futuro:

```python
# ANTES ( N+1 Problem):
for item in lista:
    relacionado = Model.query.filter(Model.campo == item.valor).all()
    # Usa relacionado...

# DEPOIS ( Otimizado):
# 1. Bulk load ANTES do loop
valores = [item.valor for item in lista]
todos_relacionados = Model.query.filter(Model.campo.in_(valores)).all()

# 2. Index em dicionário
relacionados_por_valor = defaultdict(list)
for obj in todos_relacionados:
    relacionados_por_valor[obj.campo].append(obj)

# 3. Lookup O(1) DENTRO do loop
for item in lista:
    relacionado = relacionados_por_valor.get(item.valor, [])
    # Usa relacionado...
```

## Ferramentas Criadas

1. **scripts/analisar_n1_queries.py**
   - Análise estática com regex
   - Encontra padrões: query em loop, list comprehension com query, lazy loading
   - Uso: `python scripts/analisar_n1_queries.py`

2. **scripts/diagnostico_n1_queries.py**
   - Monitor runtime
   - Ativa event listeners do SQLAlchemy
   - Alerta em tempo real sobre problemas
   - Uso: `python scripts/diagnostico_n1_queries.py` (roda Flask em debug)

3. **app/utils/query_monitor.py**
   - Utilitário importável
   - Pode ser ativado em qualquer rota com `activate_query_monitor(app)`
   - Conta queries e mede tempo de execução

## Próximos Passos

1. **CONCLUÍDO**: Otimizar metas.py loop principal (linha 617)
2. **PENDENTE**: Otimizar metas.py primeiro loop (linha 317)
3. **PENDENTE**: Corrigir 5 padrões N+1 em producao.py
4. **PENDENTE**: Revisar outros 18 padrões identificados
5. **PENDENTE**: Adicionar testes de performance automatizados
6. **PENDENTE**: Documentar guidelines de código para evitar N+1 futuro

## Data de Aplicação
2024 - Otimizações aplicadas em sessão de debugging intensivo

## Referências
- [SQLAlchemy N+1 Query Problem](https://docs.sqlalchemy.org/en/14/orm/loading_relationships.html)
- [Eager Loading vs Lazy Loading](https://docs.sqlalchemy.org/en/14/orm/loading_relationships.html#what-kind-of-loading-to-use)
