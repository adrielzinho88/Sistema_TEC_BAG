-- Script para ativar modo WAL no SQLite
-- Executar: sqlite3 app/database/TEC_BAG.db < scripts/enable_wal_mode.sql

-- Ativar modo WAL
PRAGMA journal_mode=WAL;

-- Otimizações complementares
-- Sincronização NORMAL é melhor que FULL para WAL
PRAGMA synchronous=NORMAL;

-- Cache maior para melhor desempenho
PRAGMA cache_size=10000;

-- Timeout para evitar travamentos
PRAGMA busy_timeout=5000;

-- Validar integridade
PRAGMA integrity_check;

-- Mostrar configurações atuais
.mode column
.headers on
SELECT 'journal_mode' as config, (SELECT pragma_journal_mode) as value
UNION
SELECT 'synchronous', (SELECT pragma_synchronous)
UNION
SELECT 'cache_size', (SELECT pragma_cache_size)
UNION
SELECT 'busy_timeout', (SELECT pragma_busy_timeout);
