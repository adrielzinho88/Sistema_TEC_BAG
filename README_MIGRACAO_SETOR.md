# Migração: Adicionar Campos de Setor

Este script adiciona os campos de setor às tabelas de máquinas e paradas.

## Pré-requisitos

O sistema requer PostgreSQL. Certifique-se de ter acesso ao banco de dados.

## Como Executar

### Opção 1: Via Script Python (Recomendado)

1. Configure a variável de ambiente DATABASE_URL:

```powershell
$env:DATABASE_URL='postgresql://usuario:senha@host:porta/nome_banco'
```

Exemplo:
```powershell
$env:DATABASE_URL='postgresql://admin:senha123@localhost:5432/tecbag_db'
```

2. Execute o script de migração:

```powershell
.venv\Scripts\python.exe scripts\add_setor_fields.py
```

3. Digite 's' quando solicitado para confirmar a execução.

### Opção 2: Via SQL Direto

Se preferir, você pode executar o SQL diretamente no PostgreSQL:

```powershell
psql -h localhost -U usuario -d nome_banco -f scripts\add_setor_fields.sql
```

Ou conecte-se ao banco via pgAdmin/DBeaver e execute o conteúdo de `add_setor_fields.sql`.

## O que a Migração Faz

A migração adiciona os seguintes campos:

1. **maquinas_tec_bag.setor** (VARCHAR 100)
   - Armazena o setor onde a máquina está localizada
   
2. **paradas_maquina_rafibag.setor_id** (VARCHAR 100)
   - Relaciona a parada ao setor da máquina
   
3. **paradas_maquina_polijuta.setor_id** (VARCHAR 100)
   - Relaciona a parada ao setor da máquina

## Verificação Pós-Migração

Após executar a migração, verifique se os campos foram criados:

```sql
-- Ver estrutura da tabela de máquinas
\d+ maquinas_tec_bag

-- Ver estrutura da tabela de paradas RAFIBAG
\d+ paradas_maquina_rafibag

-- Ver estrutura da tabela de paradas POLIJUTA
\d+ paradas_maquina_polijuta
```

## Próximos Passos

1. Atualize as máquinas existentes definindo o setor de cada uma pela interface administrativa
2. As novas paradas registradas já incluirão automaticamente o campo de setor
