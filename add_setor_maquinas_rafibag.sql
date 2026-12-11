-- Script SQL para adicionar coluna 'setor' na tabela maquinas_rafibag (APENAS RAFIBAG)
-- Execute este script diretamente no banco de dados PostgreSQL

-- Verificar se a coluna já existe
DO $$ 
BEGIN
    IF NOT EXISTS (
        SELECT 1 
        FROM information_schema.columns 
        WHERE table_name = 'maquinas_rafibag' 
          AND column_name = 'setor'
    ) THEN
        -- Adicionar coluna setor
        ALTER TABLE maquinas_rafibag 
        ADD COLUMN setor VARCHAR(50);
        
        RAISE NOTICE 'Coluna setor adicionada com sucesso na tabela maquinas_rafibag!';
    ELSE
        RAISE NOTICE 'Coluna setor já existe na tabela maquinas_rafibag.';
    END IF;
END $$;

-- Criar comentário na coluna
COMMENT ON COLUMN maquinas_rafibag.setor IS 'Setor da máquina RAFIBAG: Célula de Corte, Tecelagem, etc.';

-- Exibir estrutura atualizada da tabela
SELECT 
    column_name, 
    data_type, 
    character_maximum_length,
    is_nullable
FROM information_schema.columns 
WHERE table_name = 'maquinas_rafibag'
ORDER BY ordinal_position;
