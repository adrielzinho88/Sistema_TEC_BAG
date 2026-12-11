-- ========================================
-- MIGRAÇÃO: Permitir refugos/aparas sem máquina
-- Data: 2024
-- Objetivo: Permitir lançamentos de aparas por turno (sem máquina específica)
-- ========================================

-- 1. Tornar campo maquina_id opcional (permitir NULL)
ALTER TABLE refugos_tec_bag 
    ALTER COLUMN maquina_id DROP NOT NULL;

-- 2. Tornar tipo_defeito opcional (para aparas simples)
ALTER TABLE refugos_tec_bag 
    ALTER COLUMN tipo_defeito DROP NOT NULL;

-- 3. Tornar quantidade_metros opcional com default 0
ALTER TABLE refugos_tec_bag 
    ALTER COLUMN quantidade_metros DROP NOT NULL,
    ALTER COLUMN quantidade_metros SET DEFAULT 0;

-- 4. Verificar as mudanças
SELECT 
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 'refugos_tec_bag'
    AND column_name IN ('maquina_id', 'tipo_defeito', 'quantidade_metros')
ORDER BY ordinal_position;

-- Mensagem de sucesso
DO $$
BEGIN
    RAISE NOTICE 'MIGRAÇÃO CONCLUÍDA COM SUCESSO';
    RAISE NOTICE 'Agora é possível lançar aparas sem máquina específica';
    RAISE NOTICE 'IMPORTANTE: Reinicie o servidor Flask para aplicar as mudanças';
END $$;
