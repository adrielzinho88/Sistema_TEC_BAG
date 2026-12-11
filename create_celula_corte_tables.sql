-- Script de criação das tabelas para Produção Célula Corte (RAFIBAG)
-- Nota: A tabela funcionarios_rafibag já existe no sistema

-- Tabela de lançamentos da célula de corte
CREATE TABLE IF NOT EXISTS lancamentos_celula_corte (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data_lancamento DATE NOT NULL,
    hora_inicio TIME NOT NULL,
    hora_fim TIME NOT NULL,
    turno VARCHAR(20) NOT NULL,
    funcionario_id INTEGER,
    funcionario_nome VARCHAR(100) NOT NULL,
    quantidade_produzida DECIMAL(12, 2) DEFAULT 0 NOT NULL,
    unidade_medida VARCHAR(20) DEFAULT 'unidades',
    tipo_produto VARCHAR(100),
    lote VARCHAR(50),
    observacoes TEXT,
    data_hora_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    usuario_registro VARCHAR(100),
    FOREIGN KEY (funcionario_id) REFERENCES funcionarios_rafibag(id)
);

-- Índices para melhorar performance
CREATE INDEX IF NOT EXISTS idx_lancamentos_celula_data ON lancamentos_celula_corte(data_lancamento);
CREATE INDEX IF NOT EXISTS idx_lancamentos_celula_funcionario ON lancamentos_celula_corte(funcionario_id);
CREATE INDEX IF NOT EXISTS idx_lancamentos_celula_turno ON lancamentos_celula_corte(turno);
CREATE INDEX IF NOT EXISTS idx_lancamentos_celula_maquina ON lancamentos_celula_corte(maquina);
