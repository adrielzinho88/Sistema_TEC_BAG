# Módulo de Refugos RAFIBAG

## 📋 Descrição

Módulo completo para registro e controle de refugos/não conformidades no sistema RAFIBAG. Permite registrar, rastrear e analisar refugos de produção com base nas máquinas cadastradas no sistema.

## 🎯 Funcionalidades

### ✅ Implementadas

- **Registro de Refugos**: Formulário completo para registro de refugos com:
  - Seleção de máquina RAFIBAG
  - Associação com funcionário/operador
  - Data, hora e turno do refugo
  - Tipo de produto e lote
  - Tipo de defeito e gravidade (Baixa, Média, Alta, Crítica)
  - Múltiplas unidades de medida: metros, kg e unidades
  - Descrição detalhada, causa raiz, ações corretivas e preventivas
  - Responsável pela análise

- **Visualização**: Lista de refugos com:
  - Filtros por período (hoje, semana, mês, todos)
  - Filtro por gravidade
  - Filtro por máquina
  - Cards informativos com todas as informações

- **Estatísticas**: Dashboard com:
  - Total de refugos registrados
  - Total em metros
  - Total em peso (kg)
  - Total em unidades

- **Gestão**: 
  - Editar refugos existentes
  - Excluir refugos (soft delete)
  - Histórico de registros

## 📁 Arquivos Criados

### Modelos
- `app/models/celula_corte.py`: Classe `RefugoRafibag` adicionada

### Rotas API
- `app/routes/refugos_rafibag.py`: 
  - `GET /api/refugos-rafibag` - Listar refugos com filtros
  - `POST /api/refugos-rafibag` - Criar novo refugo
  - `GET /api/refugos-rafibag/<id>` - Obter refugo específico
  - `PUT /api/refugos-rafibag/<id>` - Atualizar refugo
  - `DELETE /api/refugos-rafibag/<id>` - Excluir refugo (soft delete)
  - `GET /api/refugos-rafibag/estatisticas` - Estatísticas

### Templates
- `app/templates/refugos_rafibag.html`: Interface completa do módulo

### JavaScript
- `app/static/js/refugos_rafibag.js`: Lógica da interface

### Scripts de Migração
- `scripts/add_tabela_refugos_rafibag.py`: Script Python para criar tabela
- `scripts/add_tabela_refugos_rafibag.sql`: Script SQL direto

## 🗄️ Estrutura do Banco de Dados

### Tabela: `refugos_rafibag`

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | INTEGER | Chave primária |
| `maquina_id` | INTEGER | FK para `maquinas_rafibag.id` (obrigatório) |
| `funcionario_id` | INTEGER | FK para `funcionarios_rafibag.id` |
| `data_refugo` | DATE | Data do refugo (obrigatório) |
| `hora_refugo` | VARCHAR(5) | Hora no formato HH:MM |
| `turno` | VARCHAR(20) | Turno A, B ou C |
| `tipo_produto` | VARCHAR(100) | Tipo de produto |
| `tipo_defeito` | VARCHAR(100) | Tipo de defeito (obrigatório) |
| `quantidade_metros` | NUMERIC(10,2) | Quantidade em metros |
| `peso_kg` | NUMERIC(10,2) | Peso em quilogramas |
| `quantidade_unidades` | NUMERIC(10,2) | Quantidade em unidades |
| `gravidade` | VARCHAR(20) | BAIXA, MEDIA, ALTA, CRITICA |
| `descricao` | TEXT | Descrição detalhada |
| `causa_raiz` | TEXT | Causa raiz identificada |
| `acao_corretiva` | TEXT | Ações corretivas tomadas |
| `acao_preventiva` | TEXT | Ações preventivas |
| `lote` | VARCHAR(50) | Número do lote |
| `responsavel_analise` | VARCHAR(100) | Responsável pela análise |
| `data_registro` | TIMESTAMP | Data/hora do registro no sistema |
| `usuario_registro` | VARCHAR(100) | Usuário que registrou |
| `ativo` | BOOLEAN | Registro ativo (soft delete) |

### Índices
- `idx_refugos_rafibag_maquina` - Por máquina
- `idx_refugos_rafibag_funcionario` - Por funcionário
- `idx_refugos_rafibag_data` - Por data (descendente)
- `idx_refugos_rafibag_gravidade` - Por gravidade
- `idx_refugos_rafibag_ativo` - Por status ativo
- `idx_refugos_rafibag_data_ativo` - Composto (data + ativo)

### Constraints
- `chk_gravidade`: Valida gravidade (BAIXA, MEDIA, ALTA, CRITICA)
- `chk_pelo_menos_uma_quantidade`: Garante ao menos uma quantidade preenchida

## 🚀 Como Usar

### 1. Executar Migração do Banco

**Opção A - Script Python:**
```bash
python scripts/add_tabela_refugos_rafibag.py
```

**Opção B - Script SQL:**
```sql
-- Conectar ao PostgreSQL e executar:
\i scripts/add_tabela_refugos_rafibag.sql
```

### 2. Reiniciar a Aplicação

```bash
python main.py
```

### 3. Configurar Acesso

1. Acessar como administrador
2. Ir em Gerenciamento de Usuários
3. Conceder acesso à página "Lancamento de Refugo (Rafibag)" para os usuários/perfis desejados

### 4. Acessar o Módulo

- No menu lateral, em **RAFIBAG > Qualidade > Refugos RAFIBAG**
- Ou diretamente: `http://localhost:5000/refugos-rafibag`

## 📝 Fluxo de Uso

1. **Registrar Refugo:**
   - Selecionar data, hora e turno
   - Escolher máquina e operador (opcional)
   - Informar tipo de produto e defeito
   - Preencher ao menos uma quantidade (metros, kg ou unidades)
   - Classificar gravidade
   - Descrever o problema e ações tomadas
   - Salvar

2. **Consultar Refugos:**
   - Usar filtros de período, gravidade e máquina
   - Visualizar cards com informações completas
   - Ver estatísticas consolidadas

3. **Editar/Excluir:**
   - Clicar em "Editar" para modificar um refugo
   - Clicar em "Excluir" para remover (soft delete)

## 🔧 Integração com o Sistema

O módulo está totalmente integrado com:

- **Máquinas RAFIBAG**: Usa a tabela `maquinas_rafibag`
- **Funcionários RAFIBAG**: Usa a tabela `funcionarios_rafibag`
- **Sistema de Controle de Acesso**: Página `refugos_rafibag` configurada
- **Menu do Sistema**: Aparece em RAFIBAG > Produção Célula Corte

## 🔐 Segurança

- Soft delete: Registros não são excluídos permanentemente
- Auditoria: Registra usuário e data/hora de cada lançamento
- Controle de acesso por página
- Validações de campos obrigatórios
- Constraints de banco de dados

## 📊 API Endpoints

### Listar Refugos
```http
GET /api/refugos-rafibag?periodo=semana&gravidade=ALTA&maquina_id=5
```

### Criar Refugo
```http
POST /api/refugos-rafibag
Content-Type: application/json

{
  "maquina_id": 1,
  "funcionario_id": 2,
  "data_refugo": "2026-04-02",
  "hora_refugo": "14:30",
  "turno": "Turno A",
  "tipo_produto": "Big Bag",
  "tipo_defeito": "Costura defeituosa",
  "peso_kg": 15.5,
  "gravidade": "MEDIA",
  "descricao": "Costura com falhas",
  "acao_corretiva": "Retrabalho realizado"
}
```

### Obter Refugo
```http
GET /api/refugos-rafibag/1
```

### Atualizar Refugo
```http
PUT /api/refugos-rafibag/1
Content-Type: application/json

{
  "gravidade": "ALTA",
  "acao_preventiva": "Revisar configuração da máquina"
}
```

### Excluir Refugo
```http
DELETE /api/refugos-rafibag/1
```

### Estatísticas
```http
GET /api/refugos-rafibag/estatisticas?periodo=mes
```

## 🎨 Interface

A interface utiliza:
- Design moderno e responsivo
- Cards informativos com código de cores por gravidade
- Formulário em seções organizadas
- Dashboard com estatísticas visuais
- Filtros interativos
- Ícones Font Awesome

## 📈 Próximas Melhorias (Sugestões)

- [ ] Exportação para Excel/CSV
- [ ] Gráficos de análise (por defeito, por máquina, tendências)
- [ ] Relatórios PDF
- [ ] Dashboard analítico avançado
- [ ] Notificações para refugos críticos
- [ ] Upload de fotos do defeito
- [ ] Análise de Pareto de defeitos
- [ ] KPIs de qualidade

## 🐛 Troubleshooting

### Erro: Tabela não existe
```bash
python scripts/add_tabela_refugos_rafibag.py
```

### Erro: Máquinas não aparecem
Verificar se há máquinas cadastradas em "Máquinas RAFIBAG" com `ativo=True`

### Erro: Página não acessível
Verificar permissões do usuário em "Gerenciamento de Usuários"

## 👥 Autor

Sistema TEC.BAG - Módulo desenvolvido para controle de qualidade RAFIBAG

## 📄 Licença

Este módulo faz parte do Sistema TEC.BAG e segue a mesma licença do projeto principal.
