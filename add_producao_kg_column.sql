-- Script SQL para adicionar coluna producao_kg na tabela leituras_contador
-- e calcular valores para registros existentes

-- 1. Adicionar a coluna producao_kg
ALTER TABLE leituras_contador ADD COLUMN IF NOT EXISTS producao_kg NUMERIC(12, 3);

-- 2. Calcular producao_kg para registros existentes que possuem todos os dados necessários
-- Fórmula: producao_metros × largura × gramatura / 1000 = kg
UPDATE leituras_contador
SET producao_kg = (producao_metros * largura * gramatura / 1000)
WHERE producao_metros IS NOT NULL
  AND largura IS NOT NULL
  AND gramatura IS NOT NULL
  AND producao_kg IS NULL;

-- 3. Verificar resultados
SELECT 
    COUNT(*) as total_leituras,
    COUNT(producao_kg) as leituras_com_kg,
    COUNT(*) - COUNT(producao_kg) as leituras_sem_kg
FROM leituras_contador;

-- 4. Exemplo de leituras com valores calculados
SELECT 
    id,
    maquina_id,
    data_leitura,
    producao_metros,
    largura,
    gramatura,
    producao_kg,
    ROUND((producao_metros * largura * gramatura / 1000)::numeric, 3) as producao_kg_calculado
FROM leituras_contador
WHERE producao_kg IS NOT NULL
LIMIT 10;
