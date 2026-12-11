-- Script SQL para adicionar coluna coringa na tabela leituras_contador
-- Essa coluna armazena o ID do funcionário com função CORINGA que trabalhou na leitura

-- 1. Adicionar a coluna coringa
ALTER TABLE leituras_contador ADD COLUMN IF NOT EXISTS coringa VARCHAR(100);

-- 2. Comentário na coluna para documentação
COMMENT ON COLUMN leituras_contador.coringa IS 'ID do funcionário coringa que trabalhou nesta leitura';

-- 3. Verificar resultados
SELECT 
    COUNT(*) as total_leituras,
    COUNT(coringa) as leituras_com_coringa,
    COUNT(urdumeiro) as leituras_com_urdumeiro,
    COUNT(*) - COUNT(coringa) as leituras_sem_coringa
FROM leituras_contador;

-- 4. Exemplo de leituras com valores
SELECT 
    id,
    maquina_id,
    data_leitura,
    turno,
    funcionario,
    urdumeiro,
    coringa,
    producao_metros
FROM leituras_contador
ORDER BY data_leitura DESC, data_hora_registro DESC
LIMIT 10;
