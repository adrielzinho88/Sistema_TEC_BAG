-- Script SQL para adicionar campo 'ativo' em múltiplas tabelas
-- Execute este script no seu banco de dados PostgreSQL

-- Adicionar campo 'ativo' em lancamentos_celula_corte
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'lancamentos_celula_corte' AND column_name = 'ativo'
    ) THEN
        ALTER TABLE lancamentos_celula_corte ADD COLUMN ativo BOOLEAN DEFAULT TRUE;
        RAISE NOTICE 'Campo ativo adicionado em lancamentos_celula_corte';
    ELSE
        RAISE NOTICE 'Campo ativo já existe em lancamentos_celula_corte';
    END IF;
END $$;

-- Adicionar campo 'ativo' em maquinas_rafibag
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'maquinas_rafibag' AND column_name = 'ativo'
    ) THEN
        ALTER TABLE maquinas_rafibag ADD COLUMN ativo BOOLEAN DEFAULT TRUE;
        RAISE NOTICE 'Campo ativo adicionado em maquinas_rafibag';
    ELSE
        RAISE NOTICE 'Campo ativo já existe em maquinas_rafibag';
    END IF;
END $$;

-- Adicionar campo 'ativo' em maquinas_tec_bag
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'maquinas_tec_bag' AND column_name = 'ativo'
    ) THEN
        ALTER TABLE maquinas_tec_bag ADD COLUMN ativo BOOLEAN DEFAULT TRUE;
        RAISE NOTICE 'Campo ativo adicionado em maquinas_tec_bag';
    ELSE
        RAISE NOTICE 'Campo ativo já existe em maquinas_tec_bag';
    END IF;
END $$;

-- Adicionar campo 'ativo' em paradas_maquina_rafibag
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'paradas_maquina_rafibag' AND column_name = 'ativo'
    ) THEN
        ALTER TABLE paradas_maquina_rafibag ADD COLUMN ativo BOOLEAN DEFAULT TRUE;
        RAISE NOTICE 'Campo ativo adicionado em paradas_maquina_rafibag';
    ELSE
        RAISE NOTICE 'Campo ativo já existe em paradas_maquina_rafibag';
    END IF;
END $$;

-- Adicionar campo 'ativo' em paradas_maquina_polijuta
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'paradas_maquina_polijuta' AND column_name = 'ativo'
    ) THEN
        ALTER TABLE paradas_maquina_polijuta ADD COLUMN ativo BOOLEAN DEFAULT TRUE;
        RAISE NOTICE 'Campo ativo adicionado em paradas_maquina_polijuta';
    ELSE
        RAISE NOTICE 'Campo ativo já existe em paradas_maquina_polijuta';
    END IF;
END $$;

-- Adicionar campo 'ativo' em lancamentos_acabamento
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'lancamentos_acabamento' AND column_name = 'ativo'
    ) THEN
        ALTER TABLE lancamentos_acabamento ADD COLUMN ativo BOOLEAN DEFAULT TRUE;
        RAISE NOTICE 'Campo ativo adicionado em lancamentos_acabamento';
    ELSE
        RAISE NOTICE 'Campo ativo já existe em lancamentos_acabamento';
    END IF;
END $$;

-- Verificação final
SELECT 
    table_name,
    column_name,
    data_type,
    column_default
FROM information_schema.columns
WHERE table_name IN (
    'lancamentos_celula_corte',
    'maquinas_rafibag',
    'maquinas_tec_bag',
    'paradas_maquina_rafibag',
    'paradas_maquina_polijuta',
    'lancamentos_acabamento'
)
AND column_name = 'ativo'
ORDER BY table_name;
