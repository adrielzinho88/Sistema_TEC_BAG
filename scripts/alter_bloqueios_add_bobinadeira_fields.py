"""
Migração: adiciona campos lado, posicao, codigo à tabela bloqueios_falta_pecas.
O bloqueio passa a ser por bobinadeira individual (não pela máquina inteira).

Rodar: python scripts/alter_bloqueios_add_bobinadeira_fields.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(db.text("ALTER TABLE bloqueios_falta_pecas ADD COLUMN IF NOT EXISTS lado VARCHAR(5) NOT NULL DEFAULT 'esq'"))
        conn.execute(db.text("ALTER TABLE bloqueios_falta_pecas ADD COLUMN IF NOT EXISTS posicao INTEGER NOT NULL DEFAULT 1"))
        conn.execute(db.text("ALTER TABLE bloqueios_falta_pecas ADD COLUMN IF NOT EXISTS codigo VARCHAR(10) NOT NULL DEFAULT ''"))
        conn.commit()
    print("Migração concluída: campos lado, posicao e codigo adicionados a bloqueios_falta_pecas.")
