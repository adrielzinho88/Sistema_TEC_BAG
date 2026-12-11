-- Script SQL para criar tabela de controle de consumo por máquina - Extrusão

CREATE TABLE IF NOT EXISTS controle_consumo_extrusao (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    maquina_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    data DATE NOT NULL,
    turno VARCHAR(50) NOT NULL,
    responsavel VARCHAR(100),
    
    -- Campos de controle
    turno_anterior NUMERIC(10, 2) DEFAULT 0,
    entrada_turno NUMERIC(10, 2) DEFAULT 0,
    total NUMERIC(10, 2) DEFAULT 0,
    consumo NUMERIC(10, 2) DEFAULT 0,
    calculo_material NUMERIC(10, 2) DEFAULT 0,
    saldo NUMERIC(10, 2) DEFAULT 0,
    
    observacoes TEXT,
    ativo BOOLEAN DEFAULT 1,
    criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
    atualizado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (maquina_id) REFERENCES maquinas_extrusao(id),
    FOREIGN KEY (material_id) REFERENCES materiais_extrusao(id)
);

-- Criar índices para melhorar performance
CREATE INDEX IF NOT EXISTS idx_controle_consumo_maquina 
    ON controle_consumo_extrusao(maquina_id);

CREATE INDEX IF NOT EXISTS idx_controle_consumo_material 
    ON controle_consumo_extrusao(material_id);

CREATE INDEX IF NOT EXISTS idx_controle_consumo_data 
    ON controle_consumo_extrusao(data);

CREATE INDEX IF NOT EXISTS idx_controle_consumo_turno 
    ON controle_consumo_extrusao(turno);

CREATE INDEX IF NOT EXISTS idx_controle_consumo_lookup 
    ON controle_consumo_extrusao(maquina_id, material_id, data, turno);
