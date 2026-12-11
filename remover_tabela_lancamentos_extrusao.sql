-- Script SQL para remover tabela lancamentos_extrusao (OBSOLETA)
-- ATENÇÃO: Este script remove PERMANENTEMENTE a tabela e todos os dados!
-- A tabela foi substituída por: controle_consumo_extrusao

-- Remover tabela
DROP TABLE IF EXISTS lancamentos_extrusao CASCADE;

-- Verificação
SELECT 
    CASE 
        WHEN EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = 'lancamentos_extrusao'
        ) 
        THEN 'ERRO: Tabela ainda existe!' 
        ELSE 'SUCESSO: Tabela removida!' 
    END AS status;
