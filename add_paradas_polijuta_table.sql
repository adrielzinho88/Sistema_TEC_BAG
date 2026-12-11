-- Script para criar tabela de paradas de máquina POLIJUTA
-- Data: 2026-03-04
-- Descrição: Duplicação da tabela paradas_maquina_rafibag para POLIJUTA

CREATE TABLE IF NOT EXISTS paradas_maquina_polijuta (
    id SERIAL PRIMARY KEY,
    maquina_id INTEGER NOT NULL REFERENCES maquinas_tec_bag(id) ON DELETE CASCADE,
    funcionario_id INTEGER REFERENCES funcionarios_tec_bag(id) ON DELETE SET NULL,
    
    -- Informações da parada
    turno VARCHAR(20),
    data_parada DATE NOT NULL,
    hora_inicio TIME NOT NULL,
    hora_fim TIME,
    duracao_minutos INTEGER,
    
    -- Motivo da parada
    motivo VARCHAR(50) NOT NULL,
    descricao TEXT,
    
    -- Status
    status VARCHAR(20) DEFAULT 'Em Andamento',
    
    -- Auditoria
    usuario_registro VARCHAR(100),
    data_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para melhorar performance
CREATE INDEX IF NOT EXISTS idx_paradas_polijuta_maquina ON paradas_maquina_polijuta(maquina_id);
CREATE INDEX IF NOT EXISTS idx_paradas_polijuta_data ON paradas_maquina_polijuta(data_parada);
CREATE INDEX IF NOT EXISTS idx_paradas_polijuta_status ON paradas_maquina_polijuta(status);
CREATE INDEX IF NOT EXISTS idx_paradas_polijuta_motivo ON paradas_maquina_polijuta(motivo);

-- Comentários
COMMENT ON TABLE paradas_maquina_polijuta IS 'Registro de paradas de máquinas do setor POLIJUTA';
COMMENT ON COLUMN paradas_maquina_polijuta.duracao_minutos IS 'Duração da parada em minutos (calculado automaticamente)';
COMMENT ON COLUMN paradas_maquina_polijuta.status IS 'Status da parada: Em Andamento ou Finalizada';
COMMENT ON COLUMN paradas_maquina_polijuta.motivo IS 'Motivo da parada: Manutenção, Falta de Material, Troca de Tear, Setup, Quebra, Outros';
