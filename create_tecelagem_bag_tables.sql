-- Script para criar/alinear tabelas da Tecelagem Bag (SUPRA)
-- com a mesma estrutura funcional do modulo Polijuta.

-- 1) Estrutura de PARADAS (equivalente a paradas_maquina_polijuta)
CREATE TABLE IF NOT EXISTS paradas_maquina_supra (
    id SERIAL PRIMARY KEY,
    setor_id VARCHAR(100),
    maquina_id INTEGER NOT NULL REFERENCES maquinas_tec_bag(id) ON DELETE CASCADE,
    funcionario_id INTEGER REFERENCES funcionarios_tec_bag(id) ON DELETE SET NULL,
    turno VARCHAR(20),
    data_parada DATE NOT NULL,
    data_fim DATE,
    hora_inicio TIME NOT NULL,
    hora_fim TIME,
    duracao_minutos INTEGER,
    motivo VARCHAR(50) NOT NULL,
    descricao TEXT,
    descricao_servico TEXT,
    tipo_manutencao VARCHAR(100),
    tecnico VARCHAR(100),
    num_pecas VARCHAR(50),
    observacoes TEXT,
    status VARCHAR(20) DEFAULT 'Em Andamento',
    ativo BOOLEAN DEFAULT TRUE,
    usuario_registro VARCHAR(100),
    data_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_paradas_supra_maquina ON paradas_maquina_supra(maquina_id);
CREATE INDEX IF NOT EXISTS idx_paradas_supra_data ON paradas_maquina_supra(data_parada);
CREATE INDEX IF NOT EXISTS idx_paradas_supra_status ON paradas_maquina_supra(status);
CREATE INDEX IF NOT EXISTS idx_paradas_supra_motivo ON paradas_maquina_supra(motivo);
CREATE INDEX IF NOT EXISTS idx_paradas_supra_tipo_manutencao ON paradas_maquina_supra(tipo_manutencao);

COMMENT ON TABLE paradas_maquina_supra IS 'Registro de paradas de maquinas do modulo Tecelagem Bag (SUPRA)';
COMMENT ON COLUMN paradas_maquina_supra.data_fim IS 'Data de termino da parada quando cruzar dia/turno';
COMMENT ON COLUMN paradas_maquina_supra.descricao_servico IS 'Descricao do servico executado pela manutencao';
COMMENT ON COLUMN paradas_maquina_supra.tipo_manutencao IS 'Tipo da manutencao: Corretiva, Preventiva, etc.';

-- 2) Tabela de PREVENTIVAS (equivalente a preventivas_polijuta)
CREATE TABLE IF NOT EXISTS preventivas_supra (
    id SERIAL PRIMARY KEY,
    maquina_id INTEGER NOT NULL REFERENCES maquinas_tec_bag(id) ON DELETE RESTRICT,
    funcionario_id INTEGER REFERENCES funcionarios_tec_bag(id) ON DELETE SET NULL,
    funcionario_nome VARCHAR(200),
    descricao TEXT,
    data_inicio TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_fim TIMESTAMP,
    duracao_minutos INTEGER,
    status VARCHAR(20) DEFAULT 'ativa',
    historico_status TEXT,
    usuario_criacao VARCHAR(100),
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_preventivas_supra_maquina_id
ON preventivas_supra(maquina_id);

CREATE INDEX IF NOT EXISTS idx_preventivas_supra_status
ON preventivas_supra(status);

CREATE INDEX IF NOT EXISTS idx_preventivas_supra_data_inicio
ON preventivas_supra(data_inicio);

COMMENT ON TABLE preventivas_supra IS 'Controle de manutencoes preventivas do modulo Tecelagem Bag (SUPRA)';

-- 3) Garantir configuracao default do setor SUPRA
INSERT INTO configuracoes_preventivas (setor, preventivas_ativas)
VALUES ('SUPRA', TRUE)
ON CONFLICT (setor) DO NOTHING;
