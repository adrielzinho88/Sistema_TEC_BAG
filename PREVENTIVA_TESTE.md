# 🧪 Teste Manual - Sistema de Preventivas

**Documento para validar a implementação**

---

## ✅ Pré-requisitos

- [ ] PostgreSQL rodando (porta 5432)
- [ ] `.env` com `DATABASE_URL` configurado
- [ ] Tabelas criadas via script: `python scripts/criar_tabelas_preventiva.py`
- [ ] Flask rodando: `python main.py`
- [ ] Usuário logado com permissões de preventiva

---

## 🧪 Teste 1: Listar Modelos (Vazio Inicialmente)

**URL:** `http://localhost:5000/preventiva/modelos`

**Validar:**
- [ ] Página carrega sem erros
- [ ] Lista exibe "Nenhum modelo encontrado"
- [ ] Botão "Novo Modelo" visível
- [ ] Filtros por setor e tipo funcionam
- [ ] Paginação ativa (mesmo que vazia)

---

## 🧪 Teste 2: Criar Primeiro Modelo

**URL:** `http://localhost:5000/preventiva/modelos/novo`

**Preencher:**
```
Código:                RQ10.004
Título:                Controle de Execução - Botoeiras e Motores
Descrição:             Verificação semanal de segurança
Tipo de Manutenção:    Elétrica
Setor:                 Sala de Máquinas
Intervalo:             7 dias
Responsável Padrão:    João da Manutenção
Duração Estimada:      60 minutos
```

**Validar:**
- [ ] Formulário valida campos obrigatórios
- [ ] Ao enviar, redireciona para página de edição
- [ ] Flash mensagem: "Modelo 'RQ10.004' criado com sucesso"
- [ ] Modelo aparece em `/preventiva/modelos`

---

## 🧪 Teste 3: Adicionar Itens ao Checklist

**URL:** `http://localhost:5000/preventiva/modelos/1/editar`

**Adicionar Item 1 (SIM/NÃO):**
```
Número:          1
Descrição:       Verificar funcionamento de botoeiras de emergência
Tipo Resposta:   SIM_NAO
Valor Esperado:  SIM
Obrigatório:     ✓
```

**Validar:**
- [ ] Item aparece na tabela
- [ ] Número sequencial correto

**Adicionar Item 2 (Valor Numérico):**
```
Número:          2
Descrição:       Tensão da rede (V)
Tipo Resposta:   VALOR_NUMERICO
Valor Mínimo:    220
Valor Máximo:    240
Valor Esperado:  230
Obrigatório:     ✓
```

**Validar:**
- [ ] Item adicionado com faixa de valores
- [ ] Ordem mantida (1, 2)

**Adicionar Item 3 (Temperatura):**
```
Número:          3
Descrição:       Temperatura do motor (°C)
Tipo Resposta:   TEMPERATURA
Valor Mínimo:    50
Valor Máximo:    80
Valor Esperado:  65
Obrigatório:     ✓
```

**Validar:**
- [ ] Tipo específico para temperatura funciona
- [ ] Min/max preenchidos corretamente

**Adicionar Item 4 (Texto Livre):**
```
Número:          4
Descrição:       Observações gerais
Tipo Resposta:   LIVRE
Obrigatório:     (deixar em branco)
```

**Validar:**
- [ ] Campo de min/max desabilitado para LIVRE
- [ ] 4 itens totais exibidos

---

## 🧪 Teste 4: Visualizar Modelo Detalhado

**URL:** `http://localhost:5000/preventiva/modelos/1/detalhe`

**Validar:**
- [ ] Dados do modelo exibidos:
  - Código: RQ10.004
  - Título: Controle de Execução...
  - Tipo: Elétrica
  - Setor: Sala de Máquinas
  - Intervalo: 7 dias
  - Duração: 60 minutos
- [ ] Tabela com 4 itens do checklist
- [ ] Colunas: Nº, Descrição, Tipo, Min, Max, Esperado, Ações
- [ ] Status: "Aguardando primeira execução"
- [ ] Botão "Criar Execução" visível

---

## 🧪 Teste 5: Criar Execução

**URL:** `http://localhost:5000/preventiva/execucoes/nova`

**Preencher:**
```
Modelo:                  RQ10.004 - Controle de Execução...
O.S. (Ordem de Serviço): OS-20250110-001
Data Planejada:          2025-01-10
Técnico Responsável:     João Silva
```

**Validar:**
- [ ] Dropdown de modelos carrega RQ10.004
- [ ] Duração estimada preenchida: 60 minutos
- [ ] Ao enviar, redireciona para registrar execução
- [ ] Flash: "Execução criada. Preencha o checklist agora"

---

## 🧪 Teste 6: Registrar Execução (Caso Sucesso - 100%)

**URL:** `http://localhost:5000/preventiva/execucoes/1/registrar`

**Validar Formulário:**
- [ ] Tabela com 4 itens exibida
- [ ] Item 1 (SIM_NAO): Radio buttons [SIM] [NÃO]
- [ ] Item 2 (VALOR_NUMERICO): Input numérico com dicas (220-240)
- [ ] Item 3 (TEMPERATURA): Input numérico com dicas (50-80)
- [ ] Item 4 (LIVRE): Textarea

**Preencher (Caso de Sucesso):**
```
Item 1 Resposta:  SIM           ← Esperado: SIM ✅
Item 2 Resposta:  228           ← Entre 220-240 ✅
Item 3 Resposta:  72            ← Entre 50-80 ✅
Item 4 Resposta:  Tudo normal   ← Preenchido ✅
Data Execução:    2025-01-10
Hora Início:      08:30
Hora Fim:         09:30
```

**Enviar e Validar:**
- [ ] Redireciona para `/preventiva/execucoes/1`
- [ ] Flash: "Execução registrada com sucesso. Conformidade: 100%"
- [ ] Status muda para "Concluída"
- [ ] Duração calculada: 60 minutos (09:30 - 08:30)

---

## 🧪 Teste 7: Visualizar Resultado (100% Conformidade)

**URL:** `http://localhost:5000/preventiva/execucoes/1`

**Validar Resumo:**
```
O.S.:              OS-20250110-001
Modelo:            RQ10.004 - Controle...
Técnico:           João Silva
Data Planejada:    2025-01-10 (na hora) ✅
Data Execução:     2025-01-10
Duração Estimada:  60 minutos
Duração Real:      60 minutos
Conformidade:      100% (4/4 itens OK)
Status:            Concluída
```

**Validar Tabela de Resultados:**
```
Item | Descrição           | Resposta | Min-Max    | Status
-----|---------------------|----------|------------|--------
1    | Botoeiras           | SIM      | Esperado   | ✅ OK
2    | Tensão (V)          | 228      | 220-240    | ✅ OK
3    | Temperatura (°C)    | 72       | 50-80      | ✅ OK
4    | Observações         | Tudo ... | (qualquer) | ✅ OK
```

- [ ] Todos os itens com fundo VERDE
- [ ] Conformidade geral em VERDE: 100%
- [ ] Sem avisos/alertas

---

## 🧪 Teste 8: Criar Segunda Execução (Caso Falha - 0%)

**URL:** `http://localhost:5000/preventiva/execucoes/nova`

**Preencher:**
```
Modelo:         RQ10.004
O.S.:           OS-20250117-002
Data:           2025-01-17
Técnico:        Maria Silva
```

**Enviar e Registrar (com falhas):**

**URL:** `http://localhost:5000/preventiva/execucoes/2/registrar`

```
Item 1 Resposta:  NÃO            ← Esperado: SIM ❌
Item 2 Resposta:  215            ← Fora de 220-240 ❌
Item 3 Resposta:  85             ← Fora de 50-80 ❌
Item 4 Resposta:  (deixar vazio) ← Obrigatório ❌
Data Execução:    2025-01-17
Hora Início:      08:00
Hora Fim:         08:45
```

**Enviar e Validar:**
- [ ] Redireciona para `/preventiva/execucoes/2`
- [ ] Flash: "Execução registrada. Atenção: Conformidade baixa (0%)"
- [ ] Status: "Concluída" (mas com problemas)
- [ ] Duração: 45 minutos (08:45 - 08:00)
- [ ] Conformidade: 0% (0/4 itens)

---

## 🧪 Teste 9: Visualizar Resultado (0% Conformidade)

**URL:** `http://localhost:5000/preventiva/execucoes/2`

**Validar Tabela de Resultados:**
```
Item | Descrição           | Resposta | Min-Max    | Status
-----|---------------------|----------|------------|--------
1    | Botoeiras           | NÃO      | SIM        | ❌ ERRO
2    | Tensão (V)          | 215      | 220-240    | ❌ ERRO
3    | Temperatura (°C)    | 85       | 50-80      | ❌ ERRO
4    | Observações         | (vazio)  | (qualquer) | ❌ ERRO
```

**Validar:**
- [ ] Todos os itens com fundo VERMELHO
- [ ] Conformidade geral em VERMELHO: 0%
- [ ] Alerta: "⚠️ 4 itens com problemas"
- [ ] Recomendação: "Revisar não-conformidades"

---

## 🧪 Teste 10: Listar Execuções

**URL:** `http://localhost:5000/preventiva/execucoes`

**Validar Tabela:**
```
O.S.                | Modelo                   | Técnico  | Status    | Conformidade
--------------------|--------------------------|----------|-----------|-------------
OS-20250110-001     | RQ10.004 - Botoeiras     | João     | Concluída | 100% ✅
OS-20250117-002     | RQ10.004 - Botoeiras     | Maria    | Concluída | 0%   ❌
```

**Validar:**
- [ ] Ambas execuções listadas
- [ ] Status correto para cada uma
- [ ] Conformidade exibida com cor (verde/vermelho)
- [ ] Link para visualizar cada execução
- [ ] Paginação ativa

---

## 🧪 Teste 11: Dashboard de Relatórios

**URL:** `http://localhost:5000/preventiva/relatorios`

**Validar Estatísticas:**
```
CONFORMIDADE GERAL (últimos 30 dias)
├─ Total de execuções: 2
├─ Itens verificados: 8
├─ Itens OK: 4 (50%)
└─ Itens com problemas: 4 (50%)

PREVENTIVAS POR STATUS
├─ Concluídas: 2
├─ Pendentes: 0
├─ Atrasadas: 0

DURAÇÃO MÉDIA
├─ Estimada: 60 minutos
├─ Real: 52,5 minutos (média entre 60 e 45)

ITENS MAIS PROBLEMÁTICOS
├─ Observações gerais: 1 falha
├─ Tensão da rede: 1 falha
├─ Botoeiras: 1 falha
└─ Temperatura do motor: 1 falha
```

**Validar:**
- [ ] Gráfico de conformidade (%).
- [ ] Tabela de itens problemáticos
- [ ] Duração real vs estimada
- [ ] Sem erros JavaScript

---

## 🧪 Teste 12: Filtros em Modelos

**URL:** `http://localhost:5000/preventiva/modelos?setor=Sala%20de%20Máquinas`

**Validar:**
- [ ] Filtra por setor selecionado
- [ ] Exibe apenas RQ10.004
- [ ] Campo de filtro mantém valor

**URL:** `http://localhost:5000/preventiva/modelos?tipo=1`

**Validar:**
- [ ] Filtra por tipo (1 = Elétrica)
- [ ] Exibe apenas modelos elétricos

---

## 🧪 Teste 13: Validação de Formulário

**URL:** `http://localhost:5000/preventiva/modelos/novo`

**Tentar enviar vazio:**
- [ ] Flash: "Código, Título, Tipo e Setor são obrigatórios"
- [ ] Redireciona sem criar

**Tentar código duplicado (RQ10.004):**
- [ ] Flash: 'Código "RQ10.004" já existe'
- [ ] Redireciona sem criar

---

## 🧪 Teste 14: Edição de Modelo

**URL:** `http://localhost:5000/preventiva/modelos/1/editar`

**Modificar:**
```
Título: (adicionar) - [versão atualizada]
Intervalo: 14 dias (antes era 7)
```

**Enviar e Validar:**
- [ ] Flash: "Modelo atualizado com sucesso"
- [ ] Dados refletem em `/preventiva/modelos/1/detalhe`
- [ ] Campo `atualizado_por` = usuário logado
- [ ] Campo `atualizado_em` = agora()

---

## 🧪 Teste 15: Edição de Item

**URL:** `http://localhost:5000/preventiva/modelos/1/editar`

**Clique em "Editar" para Item 2:**
```
Valor Mínimo: 215 (antes era 220)
Valor Máximo: 245 (antes era 240)
```

**Validar:**
- [ ] Formulário preenchido com dados atuais
- [ ] Ao salvar, flash: "Item atualizado"
- [ ] Tabela reflete as mudanças

---

## 🧪 Teste 16: Deleção (Soft Delete)

**URL:** `http://localhost:5000/preventiva/modelos/1/deletar`

**Validar:**
- [ ] Flash: "Modelo marcado como inativo"
- [ ] Modelo NÃO aparece mais em `/preventiva/modelos`
- [ ] Dados permanecem no banco (soft delete, coluna `ativo=False`)

---

## 🧪 Teste 17: Integração com Access Control

**Como admin logado:**
1. Acesso a `/preventiva/modelos` ✅
2. Acesso a `/preventiva/execucoes` ✅
3. Acesso a `/preventiva/relatorios` ✅

**Como usuário sem permissão:**
1. Acesso a `/preventiva/modelos` → Redireciona ou erro 403
2. Menu lateral mostra/oculta preventiva conforme permissão

---

## 🧪 Teste 18: Cálculo de Duração

**Registrar Execução:**
```
Hora Início: 08:30
Hora Fim:    09:45
```

**Validar:**
- [ ] Duração calculada: 75 minutos (1 hora 15 min)
- [ ] Campo `duracao_minutos` = 75
- [ ] Exibido em relatórios

---

## 🧪 Teste 19: Semana ISO

**Registrar Execução com data:**
```
Data: 2025-01-10 (segunda-feira da semana 2)
```

**Validar:**
- [ ] Campo `numero_semana` = 2
- [ ] Relatórios agrupam por semana ISO
- [ ] Comparação com outras execuções da mesma semana

---

## 🧪 Teste 20: Auditoria

**Verificar campos de auditoria:**
- [ ] `criado_por` = usuário que criou
- [ ] `criado_em` = data/hora de criação
- [ ] `atualizado_por` = usuário que editou
- [ ] `atualizado_em` = data/hora de atualização

**Consultar banco:**
```sql
SELECT id, codigo, criado_por, criado_em, atualizado_por, atualizado_em
FROM modelo_preventiva
WHERE id = 1;
```

**Validar:**
- [ ] Campos preenchidos com timezone correto
- [ ] Usar `agora()`, não `datetime.now()`

---

## 📝 Resumo de Validação

| # | Teste | Status | Notas |
|---|-------|--------|-------|
| 1 | Listar modelos (vazio) | ⏳ | |
| 2 | Criar modelo | ⏳ | |
| 3 | Adicionar 4 itens | ⏳ | |
| 4 | Visualizar modelo | ⏳ | |
| 5 | Criar execução | ⏳ | |
| 6 | Registrar (100% OK) | ⏳ | |
| 7 | Ver resultado (100%) | ⏳ | |
| 8 | Criar 2ª execução | ⏳ | |
| 9 | Ver resultado (0%) | ⏳ | |
| 10 | Listar execuções | ⏳ | |
| 11 | Dashboard | ⏳ | |
| 12 | Filtros | ⏳ | |
| 13 | Validação | ⏳ | |
| 14 | Edição modelo | ⏳ | |
| 15 | Edição item | ⏳ | |
| 16 | Deleção | ⏳ | |
| 17 | Access control | ⏳ | |
| 18 | Duração | ⏳ | |
| 19 | Semana ISO | ⏳ | |
| 20 | Auditoria | ⏳ | |

---

## 🚀 Resultado Final

Marcar como ✅ APROVADO quando todos os 20 testes passarem.

**Data do Teste:** _______________  
**Testador:** _______________  
**Resultado:** ⏳ Aguardando...
