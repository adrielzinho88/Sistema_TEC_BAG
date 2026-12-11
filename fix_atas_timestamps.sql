-- Script SQL para corrigir campos criado_em e atualizado_em NULL
-- nas tabelas atas_polijuta e atas_supra

-- Exibir o status atual
SELECT 'Status atual da tabela atas_polijuta:' as info;
SELECT 
    COUNT(*) as total_registros,
    COUNT(*) FILTER (WHERE criado_em IS NULL) as criado_em_null,
    COUNT(*) FILTER (WHERE atualizado_em IS NULL) as atualizado_em_null
FROM atas_polijuta;

-- Atualizar atas_polijuta
UPDATE atas_polijuta 
SET 
    criado_em = CURRENT_TIMESTAMP,
    atualizado_em = CURRENT_TIMESTAMP
WHERE criado_em IS NULL OR atualizado_em IS NULL;

SELECT 'Tabela atas_polijuta atualizada!' as info;

-- Exibir o status atual de atas_supra
SELECT 'Status atual da tabela atas_supra:' as info;
SELECT 
    COUNT(*) as total_registros,
    COUNT(*) FILTER (WHERE criado_em IS NULL) as criado_em_null,
    COUNT(*) FILTER (WHERE atualizado_em IS NULL) as atualizado_em_null
FROM atas_supra;

-- Atualizar atas_supra
UPDATE atas_supra 
SET 
    criado_em = CURRENT_TIMESTAMP,
    atualizado_em = CURRENT_TIMESTAMP
WHERE criado_em IS NULL OR atualizado_em IS NULL;

SELECT 'Tabela atas_supra atualizada!' as info;

-- Verificar depois da atualização
SELECT 'Verificação após atualização - atas_polijuta:' as info;
SELECT 
    COUNT(*) as total_registros,
    COUNT(*) FILTER (WHERE criado_em IS NULL) as criado_em_null,
    COUNT(*) FILTER (WHERE atualizado_em IS NULL) as atualizado_em_null
FROM atas_polijuta;

SELECT 'Verificação após atualização - atas_supra:' as info;
SELECT 
    COUNT(*) as total_registros,
    COUNT(*) FILTER (WHERE criado_em IS NULL) as criado_em_null,
    COUNT(*) FILTER (WHERE atualizado_em IS NULL) as atualizado_em_null
FROM atas_supra;
