-- Migração: Adicionar campo contador_inicial na tabela maquinas
-- Execução: sqlite3 tecbag.db < scripts/add_contador_inicial.sql
--
-- IMPORTANTE: O contador_inicial é o valor ACUMULATIVO do contador físico da máquina.
-- Cada máquina tem seu próprio contador que NÃO reseta por turno, apenas aumenta continuamente.

-- Adicionar coluna contador_inicial
ALTER TABLE maquinas ADD COLUMN contador_inicial NUMERIC(12, 3) DEFAULT 0.0;

-- Verificar estrutura da tabela
.schema maquinas
