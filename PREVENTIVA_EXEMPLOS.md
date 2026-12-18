# 📖 Exemplos de Uso - Sistema de Preventivas

## Exemplo 1: Criar Modelo "RQ10.004 - Controle de Botoeiras e Motores"

### Passo 1: Acessar formulário de criação
```
GET http://localhost:5000/preventiva/modelos/novo
```

### Passo 2: Enviar POST com dados do modelo
```bash
POST /preventiva/modelos/novo
Content-Type: application/x-www-form-urlencoded

codigo=RQ10.004
&titulo=Controle de Execução - Botoeiras e Motores
&tipo_manutencao_id=1  # (ID da tabela tipo_manutencao, ex: Elétrica)
&setor=Sala de Máquinas
&intervalo_dias=7      # Executar a cada 7 dias
&intervalo_horas=      # (deixar vazio se usar dias)
&intervalo_ciclos=     # (deixar vazio se usar dias)
&responsavel_padrao=João da Manutenção
&duracao_estimada_minutos=60
&descricao=Verificação semanal de botoeiras de emergência e estado dos motores
```

**Resposta (sucesso):**
```
HTTP 302 (Redirect para /preventiva/modelos/1/editar)
Flash: "Modelo 'RQ10.004' criado com sucesso"
```

---

## Exemplo 2: Adicionar Itens ao Checklist

### Item 1: Verificação SIM/NÃO
```bash
POST /preventiva/modelos/1/itens/novo
Content-Type: application/x-www-form-urlencoded

numero_item=1
&descricao=Verificar funcionamento de botoeiras de emergência
&tipo_resposta=SIM_NAO
&valor_esperado=SIM
&obrigatorio=on
```

### Item 2: Verificação de Tensão (VALOR_NUMÉRICO)
```bash
POST /preventiva/modelos/1/itens/novo

numero_item=2
&descricao=Tensão da rede (V)
&tipo_resposta=VALOR_NUMERICO
&valor_minimo=220
&valor_maximo=240
&valor_esperado=230
&obrigatorio=on
```

### Item 3: Verificação de Temperatura
```bash
POST /preventiva/modelos/1/itens/novo

numero_item=3
&descricao=Temperatura do motor principal (°C)
&tipo_resposta=TEMPERATURA
&valor_minimo=50
&valor_maximo=80
&valor_esperado=65
&obrigatorio=on
```

### Item 4: Observações (LIVRE)
```bash
POST /preventiva/modelos/1/itens/novo

numero_item=4
&descricao=Observações gerais
&tipo_resposta=LIVRE
&obrigatorio=
```

---

## Exemplo 3: Visualizar Modelo Criado

```bash
GET /preventiva/modelos/1/detalhe
```

**Resposta (HTML com):**
- Dados do modelo (código, título, intervalo)
- Tabela com 4 itens do checklist
- Status: "Aguardando primeira execução"
- Link para "Criar Execução"

---

## Exemplo 4: Criar Execução

### Passo 1: Acessar formulário
```bash
GET /preventiva/execucoes/nova
```

Exibe dropdown com modelos disponíveis:
```
- RQ10.004 - Controle de Execução - Botoeiras e Motores
- RQ10.005 - Verificação de Hidráulica
- (outros...)
```

### Passo 2: Enviar POST
```bash
POST /preventiva/execucoes/nova
Content-Type: application/x-www-form-urlencoded

modelo_preventiva_id=1
&numero_os=OS-20250110-001
&data_planejamento=2025-01-10
&tecnico_responsavel=João da Manutenção
```

**Resposta:**
```
HTTP 302 (Redirect para /preventiva/execucoes/1/registrar)
Flash: "Execução criada. Preencha o checklist agora"
Status da execução: "Pendente"
```

---

## Exemplo 5: Registrar Execução (Preencher Checklist)

```bash
POST /preventiva/execucoes/1/registrar
Content-Type: application/x-www-form-urlencoded

data_execucao=2025-01-10
&hora_inicio=08:30
&hora_fim=09:30
&resposta_1=SIM           # Item 1: Botoeiras - SIM
&resposta_2=228           # Item 2: Tensão - 228 V (dentro de 220-240)
&resposta_3=72            # Item 3: Temperatura - 72°C (dentro de 50-80)
&resposta_4=Motor operando normalmente, sem ruídos anormais  # Item 4: Obs
```

**Validação Automática:**
```
Item 1: SIM = "SIM" esperado ✅ CONFORME
Item 2: 228 está entre 220-240 ✅ CONFORME
Item 3: 72 está entre 50-80 ✅ CONFORME
Item 4: Texto preenchido ✅ CONFORME

Conformidade Geral: 100% (4/4 itens OK)
Duração: 60 minutos (09:30 - 08:30)
```

**Resposta (sucesso):**
```
HTTP 302 (Redirect para /preventiva/execucoes/1)
Flash: "Execução registrada com sucesso. Conformidade: 100%"
Status da execução: "Concluída"
```

---

## Exemplo 6: Registrar Execução com Problemas

### Mesmo endpoint, mas com falhas:

```bash
POST /preventiva/execucoes/2/registrar
Content-Type: application/x-www-form-urlencoded

data_execucao=2025-01-17
&hora_inicio=08:00
&hora_fim=08:45
&resposta_1=NÃO            # Item 1: Botoeiras - NÃO ❌ ERRO!
&resposta_2=215            # Item 2: Tensão - 215 V (abaixo de 220) ❌ ERRO!
&resposta_3=85             # Item 3: Temperatura - 85°C (acima de 80) ❌ ERRO!
&resposta_4=              # Item 4: Obs - vazio ❌ ERRO!
```

**Validação Automática:**
```
Item 1: NÃO ≠ "SIM" esperado ❌ NÃO CONFORME
Item 2: 215 < 220 ❌ NÃO CONFORME
Item 3: 85 > 80 ❌ NÃO CONFORME
Item 4: Vazio (obrigatório) ❌ NÃO CONFORME

Conformidade Geral: 0% (0/4 itens OK)
Duração: 45 minutos (08:45 - 08:00)
```

**Resposta (sucesso da operação):**
```
HTTP 302 (Redirect para /preventiva/execucoes/2)
Flash: "Execução registrada. Atenção: Conformidade baixa (0%)"
Status da execução: "Concluída" (mas com problemas)
Itens não-conformes destacados em VERMELHO
```

---

## Exemplo 7: Visualizar Resultado com Problemas

```bash
GET /preventiva/execucoes/2
```

**Tabela de Resultados:**
```
Item | Descrição                              | Resposta | Esperado | Status
-----|----------------------------------------|----------|----------|--------
1    | Verificar funcionamento botoeiras      | NÃO      | SIM      | ❌
2    | Tensão da rede (V)                     | 215      | 220-240  | ❌
3    | Temperatura do motor (°C)              | 85       | 50-80    | ❌
4    | Observações gerais                     | (vazio)  | Livre    | ❌

Conformidade Geral: 0% (0/4 OK)
Status: Concluída (COM PROBLEMAS)
Recomendação: Revisar itens não-conformes
```

**Alertas:**
- Visível para supervisores/gerentes
- Possibilidade de agendamento de nova execução

---

## Exemplo 8: Listar Execuções

```bash
GET /preventiva/execucoes
```

**Resultado (tabela com):**
```
O.S.           | Modelo                    | Técnico           | Data       | Status      | Conformidade
----------------|---------------------------|-------------------|------------|-------------|-------------
OS-20250110-001 | RQ10.004 - Botoeiras      | João              | 2025-01-10 | Concluída   | 100% ✅
OS-20250117-002 | RQ10.004 - Botoeiras      | Maria             | 2025-01-17 | Concluída   | 0%   ❌
OS-20250124-003 | RQ10.005 - Hidráulica     | Pedro             | 2025-01-24 | Pendente    | —
OS-20250131-004 | RQ10.004 - Botoeiras      | (atrasada)        | 2025-01-07 | Atrasada    | —
```

---

## Exemplo 9: Dashboard de Relatórios

```bash
GET /preventiva/relatorios
```

**Dados Exibidos:**
```
CONFORMIDADE GERAL (últimos 30 dias)
├─ Modelos executados: 12
├─ Total de itens verificados: 180
├─ Itens em conformidade: 165 (91.7%)
└─ Itens com problemas: 15 (8.3%)

PREVENTIVAS ATRASADAS
├─ RQ10.004 (Botoeiras) - 2 dias atrasada
├─ RQ10.005 (Hidráulica) - 5 dias atrasada
└─ RQ10.006 (Segurança) - 1 dia atrasada

ITENS MAIS PROBLEMÁTICOS
├─ Tensão da rede (3 falhas)
├─ Temperatura do motor (2 falhas)
└─ Verificação visual (1 falha)

DURAÇÃO MÉDIA
├─ Estimada: 60 minutos
├─ Real: 55 minutos
└─ Diferença: -5 minutos (5% mais rápido)
```

---

## Exemplo 10: Consultas HTTP via cURL

### Listar todos os modelos
```bash
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:5000/preventiva/modelos
```

### Criar novo modelo
```bash
curl -X POST -H "Authorization: Bearer TOKEN" \
  -d "codigo=RQ10.004&titulo=Botoeiras" \
  http://localhost:5000/preventiva/modelos/novo
```

### Registrar execução
```bash
curl -X POST -H "Authorization: Bearer TOKEN" \
  -d "resposta_1=SIM&resposta_2=228&data_execucao=2025-01-10&hora_inicio=08:30&hora_fim=09:30" \
  http://localhost:5000/preventiva/execucoes/1/registrar
```

---

## 📊 Tabela de Tipos de Resposta

| Tipo | Exemplo | Valor Esperado | Resposta Válida | Conformidade |
|------|---------|----------------|-----------------|--------------|
| SIM_NAO | "Funciona?" | SIM | SIM, NÃO | SIM = ✅, NÃO = ❌ |
| VALOR_NUMERICO | "Tensão (V)?" | 230 | 228 (Min:220 Max:240) | 220-240 = ✅, outros = ❌ |
| TEMPERATURA | "Temp (°C)?" | 65 | 72 (Min:50 Max:80) | 50-80 = ✅, outros = ❌ |
| LIVRE | "Observações?" | (qualquer) | "Tudo OK" | Preenchido = ✅, vazio = ❌ |
| N/A | "Não aplicável" | (qualquer) | (qualquer) | Sempre = ✅ |

---

## 🔐 Permissões (Access Control)

Cada página requer permissão no usuário:

```
preventiva_modelos        → Pode visualizar modelos
preventiva_modelos_criar  → Pode criar/editar modelos
preventiva_modelos_itens  → Pode gerenciar itens
preventiva_execucoes      → Pode visualizar execuções
preventiva_execucoes_criar → Pode criar execuções
preventiva_registrar      → Pode registrar execuções
preventiva_ver            → Pode visualizar resultados
preventiva_relatorios     → Pode acessar dashboard
```

---

## ⚠️ Casos de Erro Comum

### Erro: "Código já existe"
```
POST /preventiva/modelos/novo
codigo=RQ10.004  ← Mesmo código cadastrado anteriormente
```
**Solução:** Usar código diferente ou editar modelo existente

### Erro: "Tipo de manutenção inválido"
```
POST /preventiva/modelos/novo
tipo_manutencao_id=999  ← ID não existe na tabela tipo_manutencao
```
**Solução:** Usar ID válido da tabela (1-6 padrão)

### Erro: "Execução sem modelo"
```
POST /preventiva/execucoes/nova
modelo_preventiva_id=  ← Campo vazio
```
**Solução:** Selecionar modelo na dropdown

### Aviso: "Conformidade 0%"
```
Resposta item 1: 215 V (esperado 220-240)  ← Fora da faixa
```
**Ação:** Revisar item ou parametrização do item

---

## 📈 Próximas Consultas Úteis

```python
# Conformidade média do mês
ModeloPreventiva.query.filter(...).avg(ExecutaoPreventiva.conformidade_geral)

# Preventivas atrasadas
ExecutaoPreventiva.query.filter(status='Atrasada')

# Itens mais problemáticos
RespostaItemPreventiva.query.filter(conforme=False).count()

# Tempo médio de execução
ExecutaoPreventiva.query.avg(duracao_minutos)
```
