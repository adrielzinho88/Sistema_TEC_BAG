-- Adicionar coluna observacoes às tabelas de paradas

-- Adicionar à tabela paradas_maquina_rafibag
ALTER TABLE paradas_maquina_rafibag 
ADD COLUMN IF NOT EXISTS observacoes TEXT;

-- Adicionar à tabela paradas_maquina_polijuta
ALTER TABLE paradas_maquina_polijuta 
ADD COLUMN IF NOT EXISTS observacoes TEXT;

-- Adicionar comentários
COMMENT ON COLUMN paradas_maquina_rafibag.observacoes IS 'Observações e dados extras em formato JSON (tipo, peças, técnico)';
COMMENT ON COLUMN paradas_maquina_polijuta.observacoes IS 'Observações e dados extras em formato JSON (tipo, peças, técnico)';
