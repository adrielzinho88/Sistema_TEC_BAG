-- ============================================================================
-- MIGRAÇÃO: Adicionar campos de setor
-- Execute este script no banco de dados PostgreSQL do sistema
-- ============================================================================

-- Verificar se as tabelas existem antes de alterar
DO $$
BEGIN
    -- Adicionar campo setor à tabela de máquinas (se não existir)
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'maquinas_tec_bag' AND column_name = 'setor'
    ) THEN
        ALTER TABLE maquinas_tec_bag ADD COLUMN setor VARCHAR(100);
        RAISE NOTICE 'Campo setor adicionado à tabela maquinas_tec_bag';
    ELSE
        RAISE NOTICE 'Campo setor já existe na tabela maquinas_tec_bag';
    END IF;

    -- Adicionar campo setor_id à tabela paradas_maquina_rafibag (se não existir)
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'paradas_maquina_rafibag' AND column_name = 'setor_id'
    ) THEN
        ALTER TABLE paradas_maquina_rafibag ADD COLUMN setor_id VARCHAR(100);
        RAISE NOTICE 'Campo setor_id adicionado à tabela paradas_maquina_rafibag';
    ELSE
        RAISE NOTICE 'Campo setor_id já existe na tabela paradas_maquina_rafibag';
    END IF;

    -- Adicionar campo setor_id à tabela paradas_maquina_polijuta (se não existir)
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'paradas_maquina_polijuta' AND column_name = 'setor_id'
    ) THEN
        ALTER TABLE paradas_maquina_polijuta ADD COLUMN setor_id VARCHAR(100);
        RAISE NOTICE 'Campo setor_id adicionado à tabela paradas_maquina_polijuta';
    ELSE
        RAISE NOTICE 'Campo setor_id já existe na tabela paradas_maquina_polijuta';
    END IF;
END $$;

-- Verificar as alterações
SELECT 
    table_name,
    column_name,
    data_type,
    character_maximum_length
FROM information_schema.columns
WHERE table_name IN ('maquinas_tec_bag', 'paradas_maquina_rafibag', 'paradas_maquina_polijuta')
  AND column_name IN ('setor', 'setor_id')
ORDER BY table_name, column_name;

-- Mensagem final
SELECT '✓ Migração concluída! Reinicie o servidor Flask para aplicar as mudanças.' AS status;
