-- Adicionar coluna ativo para maquinas_rafibag
ALTER TABLE maquinas_rafibag ADD COLUMN IF NOT EXISTS ativo BOOLEAN DEFAULT TRUE;

-- Atualizar registros existentes para ativo = TRUE
UPDATE maquinas_rafibag SET ativo = TRUE WHERE ativo IS NULL;
