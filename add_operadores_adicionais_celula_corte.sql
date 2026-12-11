-- Adicionar campos de operadores adicionais na tabela lancamentos_celula_corte
-- Permite que as máquinas IMP 01, IMP 02 e MAQ 01 tenham até 3 operadores

-- Adicionar colunas para operador 2
ALTER TABLE lancamentos_celula_corte 
ADD COLUMN IF NOT EXISTS funcionario2_id INTEGER;

ALTER TABLE lancamentos_celula_corte 
ADD COLUMN IF NOT EXISTS funcionario2_nome VARCHAR(100);

-- Adicionar colunas para operador 3
ALTER TABLE lancamentos_celula_corte 
ADD COLUMN IF NOT EXISTS funcionario3_id INTEGER;

ALTER TABLE lancamentos_celula_corte 
ADD COLUMN IF NOT EXISTS funcionario3_nome VARCHAR(100);

-- Adicionar foreign keys
ALTER TABLE lancamentos_celula_corte 
ADD CONSTRAINT fk_funcionario2 
FOREIGN KEY (funcionario2_id) 
REFERENCES funcionarios_rafibag(id)
ON DELETE SET NULL;

ALTER TABLE lancamentos_celula_corte 
ADD CONSTRAINT fk_funcionario3 
FOREIGN KEY (funcionario3_id) 
REFERENCES funcionarios_rafibag(id)
ON DELETE SET NULL;

-- Verificar as alterações
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'lancamentos_celula_corte'
AND column_name LIKE 'funcionario%'
ORDER BY column_name;
