-- Script de inicialização do banco de dados PostgreSQL
-- Este script é executado automaticamente na primeira inicialização do container

-- Garantir que o banco de dados existe
SELECT 'CREATE DATABASE tecbag'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'tecbag')\gexec

-- Criar extensões úteis
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Mensagem de confirmação
DO $$
BEGIN
    RAISE NOTICE 'Banco de dados TEC.BAG inicializado com sucesso!';
END
$$;
