#  COMO EXECUTAR A MIGRAÇÃO

## Problema
A coluna `setor_id` não existe no banco de dados PostgreSQL. Você precisa executar a migração.

## Solução Rápida

### Opção 1: Via pgAdmin (Recomendado - Interface Gráfica)

1. **Abra o pgAdmin** e conecte ao seu banco de dados do sistema

2. **Localize seu banco** na árvore à esquerda

3. **Clique com botão direito** no banco → Tools → **Query Tool**

4. **Copie e cole todo o conteúdo** do arquivo:
   ```
   scripts/EXECUTAR_MIGRACAO_SETOR.sql
   ```

5. **Execute** (aperte F5 ou clique no botão Execute)

6. **Verifique** se apareceu mensagem de sucesso

### Opção 2: Via DBeaver (Interface Gráfica)

1. **Abra o DBeaver** e conecte ao banco

2. **Clique no banco com botão direito** → SQL Editor → New SQL Script

3. **Copie e cole** o conteúdo de `scripts/EXECUTAR_MIGRACAO_SETOR.sql`

4. **Execute** (Ctrl+Enter ou botão Execute)

### Opção 3: Via psql (Linha de Comando)

```powershell
# Conectar ao PostgreSQL e executar o script
psql -h (ip) -U seu_usuario -d seu_banco -f scripts\EXECUTAR_MIGRACAO_SETOR.sql
```

**Substitua:**
- `(ip)` pelo host correto (se diferente)
- `seu_usuario` pelo usuário do PostgreSQL
- `seu_banco` pelo nome do banco de dados

## Após Executar a Migração

**IMPORTANTE:** Você DEVE reiniciar o servidor Flask para que as mudanças tenham efeito:

1. **Pare o servidor** (Ctrl+C no terminal onde está rodando)
2. **Inicie novamente** o servidor
3. **Recarregue a página** no navegador

## Verificação

Após reiniciar, a página de paradas deve funcionar normalmente sem erros 500.

## Se Continuar com Erro

Verifique se:
1. ✅ O SQL foi executado com sucesso (sem erros)
2. ✅ O servidor Flask foi reiniciado
3. ✅ A página foi recarregada (F5)

## Informações Técnicas

A migração adiciona estas colunas:
- `maquinas_tec_bag.setor` (VARCHAR 100)
- `paradas_maquina_rafibag.setor_id` (VARCHAR 100)
- `paradas_maquina_polijuta.setor_id` (VARCHAR 100)
