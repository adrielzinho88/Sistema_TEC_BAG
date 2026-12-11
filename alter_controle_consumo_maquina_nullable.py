"""
Migração: torna maquina_id nullable em controle_consumo_extrusao.
Registros de setor (sem máquina) terão maquina_id = NULL.

Rodar: python scripts/alter_controle_consumo_maquina_nullable.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(db.text(
            "ALTER TABLE controle_consumo_extrusao ALTER COLUMN maquina_id DROP NOT NULL"
        ))
        conn.commit()
    print("Migração concluída: maquina_id agora permite NULL.")
