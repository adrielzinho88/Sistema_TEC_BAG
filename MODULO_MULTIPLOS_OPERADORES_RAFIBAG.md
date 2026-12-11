# Múltiplos Operadores - Célula de Corte RAFIBAG

## Visão Geral

Esta funcionalidade permite que as máquinas **IMP 01**, **IMP 02** e **MAQ 01** tenham até **3 operadores** trabalhando simultaneamente no mesmo horário.

## Máquinas Afetadas

- **IMP 01** (Carimbadeira 01)
- **IMP 02** (Carimbadeira 02)
- **MAQ 01** / **MAQ_01**

## Como Usar

### 1. Ao Criar Novo Lançamento

1. Clique em uma célula vazia na grade de produção
2. Selecione a máquina (IMP 01, IMP 02 ou MAQ 01)
3. **Os campos de Operador 2 e Operador 3 aparecerão automaticamente**
4. Preencha os dados:
   - **Operador 1**: Obrigatório
   - **Operador 2**: Opcional
   - **Operador 3**: Opcional
5. Informe a quantidade produzida
6. Salve o lançamento

### 2. Ao Editar Lançamento Existente

1. Clique na célula preenchida
2. Os campos de operadores serão exibidos automaticamente se a máquina permitir múltiplos operadores
3. Altere os operadores conforme necessário
4. Salve as alterações

### 3. Visualização na Grade

Quando um lançamento tiver múltiplos operadores, eles serão exibidos separados por vírgula:

```
Quantidade: 150
Operadores: João Silva, Maria Santos, Pedro Costa
```

## Migração do Banco de Dados

### Opção 1: Script Python (Recomendado)

```bash
# Ativar ambiente virtual
.venv\Scripts\activate

# Executar script
python scripts/add_operadores_adicionais_celula_corte.py
```

### Opção 2: SQL Direto

Execute o arquivo SQL no PostgreSQL:

```bash
psql -U seu_usuario -d seu_banco -f scripts/add_operadores_adicionais_celula_corte.sql
```

## Estrutura do Banco de Dados

### Novas Colunas Adicionadas

Tabela: `lancamentos_celula_corte`

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `funcionario2_id` | INTEGER | ID do segundo operador |
| `funcionario2_nome` | VARCHAR(100) | Nome do segundo operador |
| `funcionario3_id` | INTEGER | ID do terceiro operador |
| `funcionario3_nome` | VARCHAR(100) | Nome do terceiro operador |

### Foreign Keys

- `funcionario2_id` → `funcionarios_rafibag.id`
- `funcionario3_id` → `funcionarios_rafibag.id`

## Regras de Negócio

1. **Operador 1 é sempre obrigatório** para qualquer lançamento
2. **Operadores 2 e 3 são opcionais** e só aparecem nas máquinas específicas
3. **Outras máquinas** (MAQ 02, MAQ 03, MAQ 04, etc.) continuam com apenas 1 operador
4. **Validação automática**: Os campos são exibidos/ocultados conforme a máquina selecionada

## Exemplo de Uso

### Cenário: Carimbadeira 01 (IMP 01) com 3 operadores

```
Data: 07/04/2026
Horário: 08:00 - 09:00
Máquina: IMP 01
Operador 1: João Silva
Operador 2: Maria Santos
Operador 3: Pedro Costa
Quantidade: 180 unidades
```

**Resultado na grade:**
```
┌─────────────┬───────────┐
│   IMP 01    │           │
├─────────────┼───────────┤
│     180     │           │
│ João Silva, │           │
│ Maria Santos│           │
│ Pedro Costa │           │
└─────────────┴───────────┘
```

## Troubleshooting

### Os campos de operadores adicionais não aparecem

1. Verifique se a máquina selecionada é IMP 01, IMP 02 ou MAQ 01
2. Certifique-se de que o JavaScript foi atualizado (Ctrl+Shift+R)
3. Verifique o console do navegador (F12) para erros

### Erro ao salvar lançamento

1. Confirme que a migration do banco foi executada
2. Verifique se as colunas existem:
   ```sql
   SELECT column_name 
   FROM information_schema.columns 
   WHERE table_name = 'lancamentos_celula_corte' 
   AND column_name LIKE 'funcionario%';
   ```

### Dados de operadores adicionais não aparecem na edição

1. Limpe o cache do navegador (Ctrl+Shift+R)
2. Verifique se o backend está retornando os campos no `to_dict()`

## Checklist de Implementação

- [x] Modelo de dados atualizado (`celula_corte.py`)
- [x] Migration SQL criada
- [x] Script Python de migration criado
- [x] HTML atualizado com campos adicionais
- [x] JavaScript atualizado:
  - [x] Função para mostrar/esconder campos
  - [x] Preenchimento de selects
  - [x] Salvar múltiplos operadores
  - [x] Exibir múltiplos operadores na grade
- [x] Backend atualizado:
  - [x] Rota POST aceita novos campos
  - [x] Rota PUT aceita novos campos
  - [x] `to_dict()` retorna novos campos
- [x] Documentação criada

## Próximos Passos

1. Execute a migration do banco de dados
2. Teste a funcionalidade em ambiente de desenvolvimento
3. Valide com os usuários finais
4. Monitore por erros após deploy

---

**Data de Implementação:** 07/04/2026  
**Versão:** 1.0  
**Autor:** Sistema TEC.BAG
