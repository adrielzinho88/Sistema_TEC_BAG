# Módulo de Produção Célula Corte - RAFIBAG

## 📋 Descrição

Módulo para gerenciamento de lançamentos de produção hora a hora da Célula de Corte do setor RAFIBAG.
Apresenta visualização em formato de **grade** com máquinas nas colunas e horários nas linhas, facilitando o acompanhamento da produção de cada equipamento.

## 🏭 Máquinas Padrão

O sistema gerencia a produção das seguintes máquinas:

- **MAQ FLAP** - Máquina de FLAP
- **MAQ 04** - Máquina 04
- **MAQ 02** - Máquina 02
- **CORPO** - Setor Corpo

## ⏰ Horários de Lançamento

O sistema permite lançamentos nos seguintes horários fixos:

- **07:00 - 08:00**
- **08:00 - 09:00**
- **09:00 - 10:00**
- **10:00 - 11:00**
- **11:00 - 12:00**
- **12:00 - 13:00**
- **13:00 - 14:00**
- **14:00 - 15:00**
- **15:00 - 16:00**
- **16:00 - 17:00**
- **17:00 - 17:48** ⭐ (último horário do dia)

## 🚀 Instalação

### 1. Criar as Tabelas no Banco de Dados

Execute o script de migração para criar as tabelas necessárias:

```powershell
# No terminal PowerShell, na raiz do projeto
python scripts/create_celula_corte_tables.py
```

Este script criará:
- Tabela `funcionarios_rafibag` - Cadastro de funcionários da célula de corte
- Tabela `lancamentos_celula_corte` - Lançamentos de produção hora a hora
- Índices para otimização de consultas
- Funcionários de exemplo para teste

### 2. Configurar Permissões de Acesso

1. Acesse o sistema como administrador
2. Vá em **Usuários** → **Gerenciar Acessos**
3. Na seção **RAFIBAG**, marque a opção:
   - ✅ **Produção Célula Corte (Rafibag)**
4. Salve as alterações

## 📖 Como Usar

### Acessar o Módulo

1. No menu lateral, clique em **# RAFIBAG**
2. Clique em **Produção Célula Corte** → **Lançamentos**

### Visualização em Grade

A interface exibe uma **grade** onde:
- **Linhas** = Horários (07:00-08:00 até 17:00-17:48)
- **Colunas** = Máquinas (MAQ FLAP, MAQ 04, MAQ 02, CORPO)
- **Células** = Quantidade produzida + Nome do operador
- **Última linha** = TOTAL PRODUZIDO por máquina

**Exemplo de visualização:**

```
HORÁRIO        | MAQ FLAP | MAQ 04 | MAQ 02 | CORPO |
---------------|----------|--------|--------|-------|
07:00 - 08:00  |   544    |  525   |  512   |  654  |
               |  João    | Maria  | Pedro  | Ana   |
08:00 - 09:00  |   245    |  785   |  654   |  258  |
---------------|----------|--------|--------|-------|
TOTAL PRODUZIDO|  1821    | 2396   | 1960   | 2551  |
```

### Registrar um Lançamento

**Opção 1: Clique em uma célula vazia**
1. Selecione a data e clique em **Buscar**
2. Clique em uma célula vazia (cinza) da grade
3. O modal abrirá com data, horário e máquina pré-selecionados

**Opção 2: Editar célula preenchida**
1. Clique em uma célula já preenchida (verde)
2. Modifique os dados conforme necessário

**Campos do formulário:**
- **Data**: Data do lançamento (pré-preenchida)
- **Turno**: Selecione o turno (A, B ou C)
- **Horário**: Intervalo de hora (pré-preenchido)
- **Máquina**: Equipamento (pré-preenchida)
- **Operador**: Selecione o funcionário responsável
- **Quantidade Produzida**: Digite a quantidade produzida naquele horário
- **Tipo de Produto** (opcional): Ex: "Big Bag 1000kg"
- **Lote** (opcional): Número do lote
- **Observações** (opcional): Informações adicionais

### Filtrar Lançamentos

Use os filtros no topo da tela:
- **Data**: Selecione o dia para visualizar
- **Turno**: Filtrar por turno específico (opcional)
- Clique em **Buscar** para atualizar a grade

### Exportar para Excel

1. Carregue a grade com a data desejada
2. Clique no botão **📄 Exportar Excel**
3. O arquivo CSV será baixado automaticamente

## 📊 Estrutura dos Dados

### Funcionários Rafibag

```python
{
    "id": 1,
    "nome_completo": "João Silva",
    "turno": "Turno A",
    "funcao": "Operador de Corte",
    "ativo": true
}
```

### Lançamento de Produção

```python
{
    "id": 1,
    "data_lancamento": "2026-03-16",
    "hora_inicio": "07:00",
    "hora_fim": "08:00",
    "turno": "Turno A",
    "maquina": "MAQ FLAP",
    "funcionario_id": 1,
    "funcionario_nome": "João Silva",
    "quantidade_produzida": 544,
    "unidade_medida": "unidades",
    "tipo_produto": "Big Bag 1000kg",
    "lote": "L2026001",
    "observacoes": "Produção normal"
}
```

## 🔗 Endpoints da API

### Funcionários

- `GET /api/celula-corte/funcionarios` - Lista funcionários ativos

### Máquinas

- `GET /api/celula-corte/maquinas` - Lista máquinas cadastradas/usadas

### Lançamentos

- `GET /api/celula-corte/lancamentos` - Lista lançamentos (com filtros opcionais)
- `POST /api/celula-corte/lancamentos` - Cria novo lançamento
- `PUT /api/celula-corte/lancamentos/{id}` - Atualiza lançamento
- `DELETE /api/celula-corte/lancamentos/{id}` - Exclui lançamento

### Grade e Horários

- `GET /api/celula-corte/grade?data=YYYY-MM-DD&turno=TurnoA` - Retorna dados em formato de grade
- `GET /api/celula-corte/horarios` - Lista horários disponíveis
- `GET /api/celula-corte/relatorio` - Gera relatório de produção

### Exemplo de Resposta da Grade

```json
{
  "success": true,
  "data": {
    "horarios": [
      ["07:00", "08:00"],
      ["08:00", "09:00"],
      ...
    ],
    "maquinas": ["MAQ FLAP", "MAQ 04", "MAQ 02", "CORPO"],
    "grade": {
      "07:00 - 08:00": {
        "MAQ FLAP": {
          "id": 1,
          "quantidade": 544,
          "funcionario_nome": "João Silva",
          "observacoes": null
        },
        "MAQ 04": {
          "id": 2,
          "quantidade": 525,
          "funcionario_nome": "Maria Santos",
          "observacoes": null
        }
      }
    },
    "totais": {
      "MAQ FLAP": 1821,
      "MAQ 04": 2396,
      "MAQ 02": 1960,
      "CORPO": 2551
    }
  }
}
```

## 📁 Arquivos Criados

### Backend
- `app/models/celula_corte.py` - Modelos de dados (LancamentoCelulaCorte)
- `app/routes/celula_corte.py` - Rotas da API REST (9 endpoints)

### Frontend
- `app/templates/celula_corte_grade.html` - Interface em formato de grade
- `app/static/js/celula-corte-grade.js` - Lógica JavaScript para grade interativa

### Migração
- `scripts/create_celula_corte_tables.sql` - Script SQL com criação de tabela e índices
- `scripts/create_celula_corte_tables.py` - Script Python executor
- `scripts/show_sql_celula_corte.py` - Script alternativo (exibe SQL)

### Configuração
- Modificações em `app/__init__.py` - Registro de rotas e blueprint
- Modificações em `app/access_control.py` - Controle de acesso
- Modificações em `app/templates/base.html` - Menu lateral RAFIBAG

## ✅ Checklist de Instalação

- [ ] Execute `python scripts/create_celula_corte_tables.py`
- [ ] Configure permissões de acesso para os usuários
- [ ] Cadastre funcionários da célula de corte (se necessário)
- [ ] Teste criar um lançamento de produção
- [ ] Teste os filtros e relatórios

## 🔍 Solução de Problemas

### Erro ao criar tabelas
```
❌ Erro ao criar tabelas
```
**Solução**: Verifique se o arquivo `scripts/create_celula_corte_tables.sql` existe e se o banco de dados está acessível.

### Não consigo acessar o módulo
**Solução**: Verifique se o usuário tem permissão de acesso configurada em **Usuários** → **Gerenciar Acessos**.

### Funcionários não aparecem no select
**Solução**: Cadastre funcionários ou execute o script de migração que insere funcionários de exemplo.

## 📞 Suporte

Para dúvidas ou problemas, consulte a documentação técnica do sistema.
