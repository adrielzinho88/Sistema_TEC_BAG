-- ==============================================================
-- Script SQL para criar tabelas do módulo de Produção Extrusão
-- ==============================================================
-- Execute este script diretamente no PostgreSQL

-- Criar tabela de Materiais de Extrusão
CREATE TABLE IF NOT EXISTS materiais_extrusao (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(50) UNIQUE NOT NULL,
    nome VARCHAR(150) NOT NULL,
    unidade_medida VARCHAR(50) NOT NULL,
    peso_por_unidade NUMERIC(10, 3) NOT NULL,
    tipo VARCHAR(100),
    observacoes TEXT,
    ativo BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Criar tabela de Máquinas de Extrusão
CREATE TABLE IF NOT EXISTS maquinas_extrusao (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nome VARCHAR(100) NOT NULL,
    tipo VARCHAR(100),
    capacidade_hora NUMERIC(10, 2),
    setor VARCHAR(100) DEFAULT 'EXTRUSAO',
    status VARCHAR(30) DEFAULT 'Operando',
    observacoes TEXT,
    ativo BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Criar tabela de Lançamentos de Extrusão
CREATE TABLE IF NOT EXISTS lancamentos_extrusao (
    id SERIAL PRIMARY KEY,
    maquina_id INTEGER NOT NULL REFERENCES maquinas_extrusao(id),
    material_id INTEGER NOT NULL REFERENCES materiais_extrusao(id),
    data DATE NOT NULL,
    turno VARCHAR(50) NOT NULL,
    quantidade_embalagens INTEGER NOT NULL,
    peso_kg NUMERIC(10, 2) NOT NULL,
    observacoes TEXT,
    ativo BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Criar índices para melhor performance
CREATE INDEX IF NOT EXISTS idx_lancamentos_extrusao_data ON lancamentos_extrusao(data);
CREATE INDEX IF NOT EXISTS idx_lancamentos_extrusao_maquina ON lancamentos_extrusao(maquina_id);
CREATE INDEX IF NOT EXISTS idx_lancamentos_extrusao_material ON lancamentos_extrusao(material_id);
CREATE INDEX IF NOT EXISTS idx_lancamentos_extrusao_turno ON lancamentos_extrusao(turno);

-- ==================== POPULAR DADOS INICIAIS ====================

-- Inserir Materiais
INSERT INTO materiais_extrusao (codigo, nome, unidade_medida, peso_por_unidade, tipo) VALUES
('H 503', 'Resina H 503', 'PACOTE', 25.000, 'Resina'),
('H 503 BAG', 'Resina H 503 BAG', 'BAG', 1250.000, 'Resina'),
('ZARAPLAST', 'Resina ZARAPLAST', 'PACOTE', 25.000, 'Resina'),
('PG 480', 'Resina PG 480', 'PACOTE', 25.000, 'Resina'),
('PG 480 BAG', 'Resina PG 480 BAG', 'BAG', 1250.000, 'Resina'),
('COMPOSTO BSA', 'Composto BSA', 'PACOTE', 25.000, 'Composto'),
('CP 741', 'Composto CP 741', 'PACOTE', 25.000, 'Composto'),
('RECICLADO', 'Material Reciclado', 'PACOTE', 25.000, 'Reciclado'),
('RECICLADO BAG', 'Material Reciclado BAG', 'BAG', 1250.000, 'Reciclado'),
('ANTI-UV', 'Aditivo ANTI-UV', 'PACOTE', 25.000, 'Aditivo'),
('COMPOSTO BN', 'Composto BN', 'PACOTE', 25.000, 'Composto'),
('PIGMENTO COLORIDO', 'Pigmento Colorido', 'PACOTE', 25.000, 'Pigmento')
ON CONFLICT (codigo) DO NOTHING;

-- Inserir Máquinas
INSERT INTO maquinas_extrusao (codigo, nome, tipo, capacidade_hora) VALUES
('EXT-01', 'Máquina 1', 'Extrusora', 100.00),
('EXT-02', 'Máquina 2', 'Extrusora', 120.00),
('EXT-03', 'Máquina 3', 'Extrusora', 110.00),
('EXT-04', 'Máquina 4', 'Extrusora', 100.00),
('EXT-05', 'Máquina 5', 'Extrusora', 130.00),
('EXT-06', 'Máquina 6', 'Extrusora', 115.00)
ON CONFLICT (codigo) DO NOTHING;

-- ==================== VERIFICAÇÃO ====================

SELECT 'Materiais cadastrados:' as info, COUNT(*) as total FROM materiais_extrusao WHERE ativo = TRUE;
SELECT 'Máquinas cadastradas:' as info, COUNT(*) as total FROM maquinas_extrusao WHERE ativo = TRUE;

-- Listar materiais cadastrados
SELECT codigo, nome, unidade_medida, peso_por_unidade, tipo 
FROM materiais_extrusao 
WHERE ativo = TRUE 
ORDER BY codigo;

-- Listar máquinas cadastradas
SELECT codigo, nome, tipo, capacidade_hora 
FROM maquinas_extrusao 
WHERE ativo = TRUE 
ORDER BY codigo;

-- ==================== CONCLUÍDO ====================
-- Módulo de Produção Extrusão instalado com sucesso!
-- Acesse: /producao-extrusao no sistema
