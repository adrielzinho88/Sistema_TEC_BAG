-- Script SQL para criar tabelas do módulo de Acabamento
-- Database: SQLite

-- Tabela de Máquinas de Acabamento
CREATE TABLE IF NOT EXISTS maquinas_acabamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    nome VARCHAR(100) NOT NULL,
    tipo VARCHAR(50),
    capacidade_hora DECIMAL(8,2),
    meta_diaria DECIMAL(10,2),
    status VARCHAR(30) DEFAULT 'Operando',
    observacoes TEXT,
    ativo BOOLEAN DEFAULT 1,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Funcionários de Acabamento
CREATE TABLE IF NOT EXISTS funcionarios_acabamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_completo VARCHAR(150) NOT NULL,
    email VARCHAR(120) UNIQUE,
    turno VARCHAR(50),
    funcao VARCHAR(80),
    setor VARCHAR(30) DEFAULT 'ACABAMENTO',
    ativo BOOLEAN DEFAULT 1,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    em_treinamento BOOLEAN DEFAULT 0,
    data_inicio_treinamento TIMESTAMP,
    user_id INTEGER,
    FOREIGN KEY (user_id) REFERENCES user(id)
);

-- Tabela de Lançamentos de Acabamento
CREATE TABLE IF NOT EXISTS lancamentos_acabamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    maquina_id INTEGER NOT NULL,
    funcionario_id INTEGER,
    funcionario_nome VARCHAR(100),
    data_lancamento DATE NOT NULL,
    hora_lancamento TIME,
    turno VARCHAR(20) NOT NULL,
    data_hora_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quantidade_produzida DECIMAL(12,2) NOT NULL,
    unidade_medida VARCHAR(20) DEFAULT 'unidades',
    tipo_produto VARCHAR(100),
    lote VARCHAR(50),
    meta_producao DECIMAL(12,2),
    eficiencia DECIMAL(5,2),
    quantidade_refugo DECIMAL(12,2) DEFAULT 0,
    quantidade_retrabalho DECIMAL(12,2) DEFAULT 0,
    observacoes TEXT,
    usuario_id INTEGER,
    em_treinamento BOOLEAN DEFAULT 0,
    FOREIGN KEY (maquina_id) REFERENCES maquinas_acabamento(id),
    FOREIGN KEY (funcionario_id) REFERENCES funcionarios_acabamento(id),
    FOREIGN KEY (usuario_id) REFERENCES user(id)
);

-- Índices para melhorar performance
CREATE INDEX IF NOT EXISTS idx_maquinas_acabamento_codigo ON maquinas_acabamento(codigo);
CREATE INDEX IF NOT EXISTS idx_maquinas_acabamento_status ON maquinas_acabamento(status);

CREATE INDEX IF NOT EXISTS idx_funcionarios_acabamento_nome ON funcionarios_acabamento(nome_completo);
CREATE INDEX IF NOT EXISTS idx_funcionarios_acabamento_turno ON funcionarios_acabamento(turno);

CREATE INDEX IF NOT EXISTS idx_lancamentos_acabamento_data ON lancamentos_acabamento(data_lancamento);
CREATE INDEX IF NOT EXISTS idx_lancamentos_acabamento_maquina ON lancamentos_acabamento(maquina_id);
CREATE INDEX IF NOT EXISTS idx_lancamentos_acabamento_funcionario ON lancamentos_acabamento(funcionario_id);
CREATE INDEX IF NOT EXISTS idx_lancamentos_acabamento_turno ON lancamentos_acabamento(turno);

-- Inserir dados de exemplo (opcional)
-- Máquinas
INSERT OR IGNORE INTO maquinas_acabamento (codigo, nome, tipo, capacidade_hora, meta_diaria, status) 
VALUES 
    ('ACAB-001', 'Cortadeira Automática 1', 'Cortadeira', 500, 4000, 'Operando'),
    ('ACAB-002', 'Máquina de Costura Industrial 1', 'Costura', 300, 2400, 'Operando'),
    ('ACAB-003', 'Impressora Serigrafia 1', 'Impressão', 400, 3200, 'Operando');

-- Funcionários
INSERT OR IGNORE INTO funcionarios_acabamento (nome_completo, funcao, turno, setor) 
VALUES 
    ('João Silva Acabamento', 'Cortador', '1º Turno', 'ACABAMENTO'),
    ('Maria Santos Acabamento', 'Costureiro', '2º Turno', 'ACABAMENTO'),
    ('Carlos Oliveira Acabamento', 'Operador de Impressão', '1º Turno', 'ACABAMENTO');

-- Verificar tabelas criadas
SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%acabamento%';
