-- Script SQL para atualizar campos da tabela atas_supra
-- Adiciona novos campos para o formato do documento de qualidade Supra
-- Execute este script diretamente no PostgreSQL

-- Verificar se a tabela existe
DO $$ 
BEGIN
    IF NOT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'atas_supra') THEN
        RAISE EXCEPTION 'Tabela atas_supra não existe. Por favor, crie a tabela primeiro.';
    END IF;
END $$;

-- Adicionar novos campos
ALTER TABLE atas_supra 
    ADD COLUMN IF NOT EXISTS extrusao_pe TEXT,
    ADD COLUMN IF NOT EXISTS corte_solda TEXT,
    ADD COLUMN IF NOT EXISTS corte_acessorios TEXT,
    ADD COLUMN IF NOT EXISTS carimbadeira TEXT,
    ADD COLUMN IF NOT EXISTS responsavel_producao_1 VARCHAR(100),
    ADD COLUMN IF NOT EXISTS responsavel_producao_2 VARCHAR(100),
    ADD COLUMN IF NOT EXISTS gerente_producao VARCHAR(100),
    ADD COLUMN IF NOT EXISTS responsavel_qualidade VARCHAR(100);

-- Migrar dados do campo 'responsavel' para 'responsavel_producao_1' (se existir)
DO $$ 
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.columns 
               WHERE table_name='atas_supra' AND column_name='responsavel') THEN
        UPDATE atas_supra 
        SET responsavel_producao_1 = responsavel 
        WHERE responsavel_producao_1 IS NULL 
        AND responsavel IS NOT NULL;
        
        RAISE NOTICE 'Dados migrados de responsavel para responsavel_producao_1';
    END IF;
END $$;

-- Remover colunas antigas
ALTER TABLE atas_supra 
    DROP COLUMN IF EXISTS impressao,
    DROP COLUMN IF EXISTS responsavel;

-- Verificar estrutura final
SELECT 
    column_name, 
    data_type, 
    character_maximum_length,
    is_nullable
FROM information_schema.columns
WHERE table_name = 'atas_supra'
ORDER BY ordinal_position;
