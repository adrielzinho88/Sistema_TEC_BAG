"""
Migração: cria tabela bloqueios_falta_pecas para controle de bloqueio
de máquinas bobinadeiras por falta de peças.

Rodar: python scripts/create_bloqueios_falta_pecas.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(db.text("""
            CREATE TABLE IF NOT EXISTS bloqueios_falta_pecas (
                id             SERIAL PRIMARY KEY,
                numero_maquina INTEGER NOT NULL,
                motivo         TEXT NOT NULL,
                responsavel    VARCHAR(120) NOT NULL,
                criado_em      TIMESTAMP DEFAULT NOW(),
                resolvido_em   TIMESTAMP,
                resolvido_por  VARCHAR(120),
                ativo          BOOLEAN DEFAULT TRUE
            )
        """))
        conn.execute(db.text(
            "CREATE INDEX IF NOT EXISTS idx_bloqueios_maquina_ativo "
            "ON bloqueios_falta_pecas (numero_maquina, ativo)"
        ))
        conn.commit()
    print("Migração concluída: tabela bloqueios_falta_pecas criada.")
