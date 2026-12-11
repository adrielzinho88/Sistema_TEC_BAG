-- Migração segura (idempotente) para separar dados do SUPRA em tabelas próprias.
-- Esta migração NÃO altera rotas nem remove tabelas existentes.

-- 1) Máquinas SUPRA
CREATE TABLE IF NOT EXISTS maquinas_supra (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nome VARCHAR(100) NOT NULL,
    setor VARCHAR(100),
    tipo_maquina VARCHAR(50) NOT NULL,
    tipos_suportados VARCHAR(200),
    gramaturas_suportadas VARCHAR(200),
    meta_diaria VARCHAR(100),
    largura_util NUMERIC(6, 3) DEFAULT 1.0,
    velocidade_operacional NUMERIC(8, 2) DEFAULT 1.0,
    eficiencia_padrao NUMERIC(5, 2) DEFAULT 85.0,
    velocidade_maxima NUMERIC(8, 2),
    numero_quadros INTEGER,
    capacidade_turno NUMERIC(8, 2),
    status VARCHAR(30) DEFAULT 'Operando',
    contador_inicial NUMERIC(12, 3) DEFAULT 0.0,
    ativo BOOLEAN DEFAULT TRUE
);

CREATE INDEX IF NOT EXISTS idx_maquinas_supra_setor ON maquinas_supra(setor);
CREATE INDEX IF NOT EXISTS idx_maquinas_supra_ativo ON maquinas_supra(ativo);

-- 2) Funcionários SUPRA
CREATE TABLE IF NOT EXISTS funcionarios_supra (
    id SERIAL PRIMARY KEY,
    nome_completo VARCHAR(150) NOT NULL,
    turno VARCHAR(50),
    funcao VARCHAR(80),
    ativo BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_funcionarios_supra_turno ON funcionarios_supra(turno);
CREATE INDEX IF NOT EXISTS idx_funcionarios_supra_ativo ON funcionarios_supra(ativo);

-- 3) Tipos de tecido SUPRA
CREATE TABLE IF NOT EXISTS tipos_tecido_supra (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) UNIQUE NOT NULL,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    descricao TEXT,
    categoria VARCHAR(50),
    gramatura_minima NUMERIC(8, 2),
    gramatura_maxima NUMERIC(8, 2),
    largura_nominal NUMERIC(6, 3),
    ativo BOOLEAN DEFAULT TRUE,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tipos_tecido_supra_ativo ON tipos_tecido_supra(ativo);
CREATE INDEX IF NOT EXISTS idx_tipos_tecido_supra_categoria ON tipos_tecido_supra(categoria);

-- 4) Metas de premiação SUPRA
CREATE TABLE IF NOT EXISTS metas_premiacao_supra (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    tipo VARCHAR(20) NOT NULL,
    percentual_minimo NUMERIC(5, 2) NOT NULL,
    valor_premio NUMERIC(10, 2) NOT NULL,
    periodo_avaliacao VARCHAR(20) NOT NULL,
    turno VARCHAR(20),
    tipo_tecido VARCHAR(20),
    gramatura VARCHAR(200),
    largura NUMERIC(6, 3),
    meta_metros NUMERIC(10, 2),
    valor_por_percentual NUMERIC(10, 2),
    percentual_maximo NUMERIC(5, 2),
    ativo BOOLEAN DEFAULT TRUE,
    descricao TEXT,
    observacoes TEXT,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_metas_supra_tipo ON metas_premiacao_supra(tipo);
CREATE INDEX IF NOT EXISTS idx_metas_supra_ativo ON metas_premiacao_supra(ativo);

-- 5) Leituras de contador SUPRA
CREATE TABLE IF NOT EXISTS leituras_contador_supra (
    id SERIAL PRIMARY KEY,
    maquina_id INTEGER NOT NULL REFERENCES maquinas_supra(id) ON DELETE RESTRICT,
    leitura_anterior NUMERIC(12, 3),
    leitura_atual NUMERIC(12, 3) NOT NULL,
    producao_metros NUMERIC(12, 3),
    producao_kg NUMERIC(12, 3),
    meta_producao_metros NUMERIC(12, 3),
    turno VARCHAR(20) NOT NULL,
    data_leitura DATE NOT NULL,
    hora_leitura TIME,
    data_hora_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    observacoes TEXT,
    usuario_id INTEGER REFERENCES "user"(id),
    funcionario VARCHAR(100),
    urdumeiro VARCHAR(100),
    coringa VARCHAR(100),
    gramatura NUMERIC(8, 4),
    largura NUMERIC(6, 3),
    tipo_tecido VARCHAR(50),
    em_treinamento BOOLEAN DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_leituras_supra_maquina_data ON leituras_contador_supra(maquina_id, data_leitura);
CREATE INDEX IF NOT EXISTS idx_leituras_supra_turno_data ON leituras_contador_supra(turno, data_leitura);

-- 6) Configuração de preventivas para SUPRA
INSERT INTO configuracoes_preventivas (setor, preventivas_ativas)
VALUES ('SUPRA', TRUE)
ON CONFLICT (setor) DO NOTHING;

-- 7) Carga inicial opcional (somente se houver dados com setor SUPRA)
INSERT INTO maquinas_supra (
    codigo, nome, setor, tipo_maquina, tipos_suportados, gramaturas_suportadas, meta_diaria,
    largura_util, velocidade_operacional, eficiencia_padrao, velocidade_maxima, numero_quadros,
    capacidade_turno, status, contador_inicial, ativo
)
SELECT
    m.codigo, m.nome, m.setor, m.tipo_maquina, m.tipos_suportados, m.gramaturas_suportadas, m.meta_diaria,
    m.largura_util, m.velocidade_operacional, m.eficiencia_padrao, m.velocidade_maxima, m.numero_quadros,
    m.capacidade_turno, m.status, m.contador_inicial, m.ativo
FROM maquinas_tec_bag m
WHERE m.setor ILIKE '%SUPRA%'
ON CONFLICT (codigo) DO NOTHING;

INSERT INTO funcionarios_supra (nome_completo, turno, funcao, ativo, criado_em)
SELECT f.nome_completo, f.turno, f.funcao, f.ativo, f.criado_em
FROM funcionarios_tec_bag f
WHERE UPPER(COALESCE(f.setor, '')) = 'SUPRA'
ON CONFLICT DO NOTHING;

INSERT INTO tipos_tecido_supra (
    nome, codigo, descricao, categoria, gramatura_minima, gramatura_maxima, largura_nominal, ativo, criado_em, atualizado_em
)
SELECT
    t.nome, t.codigo, t.descricao, t.categoria, t.gramatura_minima, t.gramatura_maxima, t.largura_nominal,
    t.ativo, t.criado_em, t.atualizado_em
FROM tipos_tecido_tec_bag t
ON CONFLICT (codigo) DO NOTHING;
