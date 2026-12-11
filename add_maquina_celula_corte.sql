-- Migração: Adicionar campo 'maquina' à tabela lancamentos_celula_corte
-- Execute este script caso a tabela já exista sem o campo maquina
-- Data: 16/03/2026

-- Adicionar coluna maquina
ALTER TABLE lancamentos_celula_corte 
ADD COLUMN IF NOT EXISTS maquina VARCHAR(50) NOT NULL DEFAULT 'MAQ 01';

-- Criar índice para melhorar performance
CREATE INDEX IF NOT EXISTS idx_lancamentos_celula_maquina 
ON lancamentos_celula_corte(maquina);

-- Comentário da coluna (PostgreSQL)
COMMENT ON COLUMN lancamentos_celula_corte.maquina IS 'Máquina/setor: MAQ FLAP, MAQ 04, MAQ 02, CORPO, etc.';

-- Verificar estrutura atualizada
SELECT 
    column_name,
    data_type,
    character_maximum_length,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 'lancamentos_celula_corte'
ORDER BY ordinal_position;

-- Verificar índices
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'lancamentos_celula_corte';
