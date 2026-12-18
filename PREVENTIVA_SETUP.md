# Setup - Sistema de Manutenção Preventiva

## Status
✅ **Modelos SQLAlchemy criados**  
✅ **Rotas Flask implementadas**  
✅ **Templates HTML desenvolvidos**  
✅ **Integração com access_control realizada**  
⏳ **Aguardando PostgreSQL rodando**

---

## Pré-requisitos

1. **PostgreSQL rodando** na porta 5432
2. **Variável de ambiente DATABASE_URL** configurada em `.env`:
   ```
   DATABASE_URL=postgresql://user:senha@localhost:5432/sistema_tec
   ```

---

## Passo 1: Iniciar PostgreSQL

```bash
# Windows (via Services)
net start PostgreSQL-13  # ou sua versão

# Ou via WSL/Docker
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres
```

---

## Passo 2: Criar Tabelas

Após PostgreSQL estar rodando:

```bash
cd C:\Users\pcm\Desktop\Sistema_TEC._BAG
python scripts/criar_tabelas_preventiva.py
```

Isso criará:
- `tipo_manutencao` (Elétrica, Mecânica, etc)
- `modelo_preventiva` (Templates reutilizáveis)
- `item_preventiva` (Itens do checklist)
- `execucao_preventiva` (Registros de execução)
- `resposta_item_preventiva` (Respostas individuais)

---

## Passo 3: Iniciar a Aplicação

```bash
python main.py
```

A aplicação levantará em `http://localhost:5000`

---

## Passo 4: Acessar o Sistema

### Rotas Disponíveis

| Rota | Descrição |
|------|-----------|
| `/preventiva/modelos` | Listar modelos de preventiva |
| `/preventiva/modelos/novo` | Criar novo modelo |
| `/preventiva/modelos/<id>` | Editar modelo |
| `/preventiva/modelos/<id>/detalhe` | Visualizar modelo com últimas execuções |
| `/preventiva/modelos/<id>/itens/novo` | Adicionar item ao checklist |
| `/preventiva/modelos/<id>/itens/<item_id>` | Editar item |
| `/preventiva/execucoes` | Listar execuções |
| `/preventiva/execucoes/nova` | Criar nova execução |
| `/preventiva/execucoes/<id>/registrar` | Preencher checklist |
| `/preventiva/execucoes/<id>` | Visualizar execução com resultados |
| `/preventiva/relatorios` | Dashboard com estatísticas |

---

## Fluxo de Uso

### 1. Criar Modelo de Preventiva

1. Acesso `/preventiva/modelos/novo`
2. Preencher:
   - **Código**: Ex. `RQ10.004`
   - **Título**: Ex. "Controle de Execução - Botoeiras e Motores"
   - **Tipo de Manutenção**: Elétrica, Mecânica, etc
   - **Setor**: Sala de Máquinas, Manutenção, etc
   - **Intervalo**: Dias/Horas/Ciclos
   - **Duração Estimada**: Minutos
3. Salvar

### 2. Adicionar Itens ao Checklist

1. Acesso `/preventiva/modelos/<id>/itens/novo`
2. Para cada linha do Excel:
   - **Número do Item**: 1, 2, 3...
   - **Descrição**: "Verificar botoeiras de emergência", etc
   - **Tipo de Resposta**: 
     - `SIM_NAO`: Resposta yes/no (Ex: "Verificar funcionamento?")
     - `VALOR_NUMERICO`: Valor com min/max (Ex: "Tensão (V)? Min: 220, Max: 240")
     - `TEMPERATURA`: Temperatura com faixa (Ex: "Temperatura (°C)? Min: 50, Max: 80")
     - `LIVRE`: Texto livre (Ex: "Observações")
     - `N/A`: Não aplicável
   - **Obrigatório**: Sim/Não
   - **Valor Esperado**: SIM (para SIM_NAO), número (para VALOR_NUMERICO, TEMPERATURA), ou deixar em branco

### 3. Executar Preventiva

1. Acesso `/preventiva/execucoes/nova`
2. Selecionar modelo
3. Preencher:
   - **O.S. (Ordem de Serviço)**: Código da OS
   - **Data de Planejamento**: Quando deveria ter sido executada
   - **Técnico Responsável**: Nome do técnico
4. Salvar

### 4. Registrar Execução

1. Acesso `/preventiva/execucoes`
2. Localizar execução com status "Pendente"
3. Clicar em "Registrar Execução"
4. Para cada item:
   - Responder conforme tipo de resposta
   - Sistema valida automaticamente conformidade
5. Preencher:
   - **Data de Execução**: Quando foi realmente executada
   - **Hora de Início**: Horário que iniciou
   - **Hora de Fim**: Horário que terminou
6. Salvar

### 5. Visualizar Resultados

1. Acesso `/preventiva/execucoes`
2. Clicar na execução para ver:
   - Conformidade geral (% de itens OK)
   - Itens com problemas (destacados em vermelho)
   - Duração real vs estimada
   - Atraso vs data planejada

---

## Validação Automática

O sistema valida conformidade automaticamente:

- **SIM_NAO**: Passa se resposta = "SIM"
- **VALOR_NUMERICO**: Passa se valor está entre min e max
- **TEMPERATURA**: Passa se temperatura está entre min e max
- **LIVRE**: Passa se preenchido (qualquer texto)
- **N/A**: Sempre passa (marcado como "Não Aplicável")

---

## Tipos de Resposta - Exemplos

### SIM/NÃO
```
Item: Verificar funcionamento de botoeiras?
Tipo: SIM_NAO
Valor Esperado: SIM
Resposta: SIM → ✅ CONFORME
Resposta: NÃO → ❌ NÃO CONFORME
```

### Valor Numérico (Tensão)
```
Item: Tensão da rede (V)
Tipo: VALOR_NUMERICO
Min: 220
Max: 240
Valor Esperado: 230
Resposta: 228 → ✅ CONFORME (está entre 220-240)
Resposta: 215 → ❌ NÃO CONFORME (abaixo de 220)
```

### Temperatura
```
Item: Temperatura do motor (°C)
Tipo: TEMPERATURA
Min: 50
Max: 80
Valor Esperado: 65
Resposta: 72 → ✅ CONFORME (está entre 50-80)
Resposta: 95 → ❌ NÃO CONFORME (acima de 80)
```

### Texto Livre
```
Item: Observações gerais
Tipo: LIVRE
Resposta: "Motor apresenta ruído anormal" → ✅ PREENCHIDO
Resposta: "" (vazio) → ❌ NÃO PREENCHIDO
```

---

## Estrutura de Modelos SQLAlchemy

### TipoManutencao
Tipos de manutenção (Elétrica, Mecânica, Hidráulica, etc)

### ModeloPreventiva
Template reutilizável com metadados (código, intervalo, duração)
- 1:N com ItemPreventiva (um modelo tem vários itens)
- 1:N com ExecutaoPreventiva (um modelo foi executado várias vezes)

### ItemPreventiva
Linhas do checklist com tipo de resposta esperada
- N:1 com ModeloPreventiva
- 1:N com RespostaItemPreventiva (item recebeu várias respostas ao longo do tempo)

### ExecutaoPreventiva
Registro de quando foi executada (O.S., datas, técnico, status)
- N:1 com ModeloPreventiva
- 1:N com RespostaItemPreventiva (armazena todas as respostas dessa execução)

### RespostaItemPreventiva
Respostas individuais com validação de conformidade automática
- N:1 com ExecutaoPreventiva
- N:1 com ItemPreventiva

---

## Campos de Data/Hora

Todas as datas usam `agora()` e `hoje()` de `app/utils/timezone.py` para garantir timezone correto:

```python
from app.utils.timezone import agora, hoje

# Nunca fazer:
from datetime import datetime
datetime.now()  # ❌ Errado

# Sempre fazer:
agora()  # ✅ Correto
hoje()   # ✅ Correto
```

---

## Access Control

As seguintes páginas foram adicionadas a `app/access_control.py`:

```python
'preventiva_modelos': 'Preventivas - Modelos',
'preventiva_modelos_criar': 'Preventivas - Criar Modelo',
'preventiva_modelos_editar': 'Preventivas - Editar Modelo',
'preventiva_modelos_itens': 'Preventivas - Gerenciar Itens',
'preventiva_execucoes': 'Preventivas - Execuções',
'preventiva_execucoes_criar': 'Preventivas - Criar Execução',
'preventiva_registrar': 'Preventivas - Registrar Execução',
'preventiva_ver': 'Preventivas - Visualizar Execução',
'preventiva_relatorios': 'Preventivas - Relatórios',
```

---

## Troubleshooting

### Erro: "connection to server at localhost port 5432 failed"
**Solução**: PostgreSQL não está rodando. Inicie o serviço PostgreSQL.

### Erro: "ImportError: cannot import name 'require_access'"
**Status**: ✅ Corrigido - removido decorador não-existente

### Tabelas já existem?
Execute o script novamente:
```bash
python scripts/criar_tabelas_preventiva.py
```

O script usa `IF NOT EXISTS` então é seguro rodar múltiplas vezes.

---

## Arquivos Criados

```
app/
  models/
    preventivas.py                    # 5 modelos SQLAlchemy
  routes/
    preventivas.py                    # 15+ rotas Flask
  templates/
    preventiva_modelos.html           # Listagem de modelos
    preventiva_modelo_form.html       # Criar/editar modelo
    preventiva_modelo_detalhe.html    # Visualizar modelo
    preventiva_execucoes.html         # Listagem de execuções
    preventiva_execucao_form.html     # Criar execução
    preventiva_registrar_execucao.html # Preencher checklist
    preventiva_ver_execucao.html      # Visualizar resultados
    preventiva_relatorios.html        # Dashboard
scripts/
  criar_tabelas_preventiva.py         # Script de migração
```

---

## Próximas Etapas (Futuro)

- [ ] Importar modelos do Excel automaticamente
- [ ] Relatórios por período (semanal, mensal, anual)
- [ ] Alertas para preventivas atrasadas
- [ ] Integração com sistema de OS
- [ ] Export para Excel/PDF
- [ ] Gráficos de conformidade por setor/tipo
- [ ] Histórico de não-conformidades
