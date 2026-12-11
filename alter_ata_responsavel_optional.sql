-- Script para tornar o campo responsavel opcional na tabela atas_polijuta

-- Alterar a coluna responsavel para permitir valores NULL
ALTER TABLE atas_polijuta 
ALTER COLUMN responsavel DROP NOT NULL;

-- Verificar a alteração
SELECT 
    column_name, 
    data_type, 
    is_nullable,
    character_maximum_length
FROM information_schema.columns
WHERE table_name = 'atas_polijuta' 
  AND column_name = 'responsavel';
