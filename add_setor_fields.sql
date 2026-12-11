-- Script SQL para adicionar campos de setor às tabelas de máquinas e paradas
-- Execute este script no banco de dados PostgreSQL

-- Adicionar campo setor à tabela de máquinas
ALTER TABLE maquinas_tec_bag ADD COLUMN IF NOT EXISTS setor VARCHAR(100);

-- Adicionar campo setor_id à tabela de paradas RAFIBAG
ALTER TABLE paradas_maquina_rafibag ADD COLUMN IF NOT EXISTS setor_id VARCHAR(100);

-- Adicionar campo setor_id à tabela de paradas POLIJUTA
ALTER TABLE paradas_maquina_polijuta ADD COLUMN IF NOT EXISTS setor_id VARCHAR(100);

-- Verificar as alterações
\d+ maquinas_tec_bag
\d+ paradas_maquina_rafibag
\d+ paradas_maquina_polijuta
