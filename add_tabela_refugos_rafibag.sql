-- Script SQL para criar tabela refugos_rafibag no banco de dados PostgreSQL
-- Execute este script diretamente no banco de dados PostgreSQL ou use o script Python

-- Criar tabela refugos_rafibag
CREATE TABLE IF NOT EXISTS refugos_rafibag (
    id SERIAL PRIMARY KEY,
    
    -- Referências
    maquina_id INTEGER NOT NULL REFERENCES maquinas_rafibag(id) ON DELETE CASCADE,
    funcionario_id INTEGER REFERENCES funcionarios_rafibag(id) ON DELETE SET NULL,
    
    -- Dados temporais
    data_refugo DATE NOT NULL DEFAULT CURRENT_DATE,
    hora_refugo VARCHAR(5),
    turno VARCHAR(20),
    
    -- Dados do refugo
    tipo_produto VARCHAR(100),
    tipo_defeito VARCHAR(100) NOT NULL,
    quantidade_metros NUMERIC(10, 2),
    peso_kg NUMERIC(10, 2),
    quantidade_unidades NUMERIC(10, 2),
    
    -- Classificação
    gravidade VARCHAR(20) DEFAULT 'MEDIA',
    
    -- Análise e ações
    descricao TEXT,
    causa_raiz TEXT,
    acao_corretiva TEXT,
    acao_preventiva TEXT,
    
    -- Rastreabilidade
    lote VARCHAR(50),
    responsavel_analise VARCHAR(100),
    data_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    usuario_registro VARCHAR(100),
    ativo BOOLEAN DEFAULT TRUE,
    
    -- Constraints
    CONSTRAINT chk_gravidade CHECK (gravidade IN ('BAIXA', 'MEDIA', 'ALTA', 'CRITICA')),
    CONSTRAINT chk_pelo_menos_uma_quantidade CHECK (
        quantidade_metros IS NOT NULL OR 
        peso_kg IS NOT NULL OR 
        quantidade_unidades IS NOT NULL
    )
);

-- Criar índices para melhorar performance
CREATE INDEX IF NOT EXISTS idx_refugos_rafibag_maquina ON refugos_rafibag(maquina_id);
CREATE INDEX IF NOT EXISTS idx_refugos_rafibag_funcionario ON refugos_rafibag(funcionario_id);
CREATE INDEX IF NOT EXISTS idx_refugos_rafibag_data ON refugos_rafibag(data_refugo DESC);
CREATE INDEX IF NOT EXISTS idx_refugos_rafibag_gravidade ON refugos_rafibag(gravidade);
CREATE INDEX IF NOT EXISTS idx_refugos_rafibag_ativo ON refugos_rafibag(ativo);

-- Criar índice composto para consultas comuns
CREATE INDEX IF NOT EXISTS idx_refugos_rafibag_data_ativo ON refugos_rafibag(data_refugo DESC, ativo);

-- Adicionar comentários na tabela e colunas
COMMENT ON TABLE refugos_rafibag IS 'Tabela para controle de refugos e não conformidades do sistema RAFIBAG';

COMMENT ON COLUMN refugos_rafibag.maquina_id IS 'ID da máquina RAFIBAG onde ocorreu o refugo';
COMMENT ON COLUMN refugos_rafibag.funcionario_id IS 'ID do funcionário/operador relacionado ao refugo';
COMMENT ON COLUMN refugos_rafibag.data_refugo IS 'Data em que o refugo foi identificado';
COMMENT ON COLUMN refugos_rafibag.hora_refugo IS 'Hora em que o refugo foi identificado (formato HH:MM)';
COMMENT ON COLUMN refugos_rafibag.turno IS 'Turno em que o refugo ocorreu (Turno A, B ou C)';
COMMENT ON COLUMN refugos_rafibag.tipo_produto IS 'Tipo de produto onde ocorreu o refugo';
COMMENT ON COLUMN refugos_rafibag.tipo_defeito IS 'Tipo/categoria do defeito encontrado';
COMMENT ON COLUMN refugos_rafibag.quantidade_metros IS 'Quantidade de refugo em metros';
COMMENT ON COLUMN refugos_rafibag.peso_kg IS 'Peso do refugo em quilogramas';
COMMENT ON COLUMN refugos_rafibag.quantidade_unidades IS 'Quantidade de refugo em unidades/peças';
COMMENT ON COLUMN refugos_rafibag.gravidade IS 'Gravidade do refugo: BAIXA, MEDIA, ALTA ou CRITICA';
COMMENT ON COLUMN refugos_rafibag.descricao IS 'Descrição detalhada do defeito';
COMMENT ON COLUMN refugos_rafibag.causa_raiz IS 'Causa raiz identificada do problema';
COMMENT ON COLUMN refugos_rafibag.acao_corretiva IS 'Ações corretivas tomadas imediatamente';
COMMENT ON COLUMN refugos_rafibag.acao_preventiva IS 'Ações preventivas para evitar recorrência';
COMMENT ON COLUMN refugos_rafibag.lote IS 'Número do lote do produto';
COMMENT ON COLUMN refugos_rafibag.responsavel_analise IS 'Nome do responsável pela análise do refugo';
COMMENT ON COLUMN refugos_rafibag.data_registro IS 'Data e hora do registro no sistema';
COMMENT ON COLUMN refugos_rafibag.usuario_registro IS 'Usuário que fez o registro';
COMMENT ON COLUMN refugos_rafibag.ativo IS 'Indica se o registro está ativo (soft delete)';

-- Exibir estrutura da tabela criada
SELECT 
    column_name,
    data_type,
    character_maximum_length,
    numeric_precision,
    numeric_scale,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 'refugos_rafibag'
ORDER BY ordinal_position;

-- Exibir constraints
SELECT
    conname as constraint_name,
    contype as constraint_type,
    pg_get_constraintdef(oid) as definition
FROM pg_constraint
WHERE conrelid = 'refugos_rafibag'::regclass;

-- Exibir índices
SELECT
    indexname,
    indexdef
FROM pg_indexes
WHERE tablename = 'refugos_rafibag';
