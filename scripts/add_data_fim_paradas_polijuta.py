"""
Migração: adiciona coluna data_fim (DATE, nullable) à tabela paradas_maquina_polijuta.

Rodar: python scripts/add_data_fim_paradas_polijuta.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(db.text(
            "ALTER TABLE paradas_maquina_polijuta ADD COLUMN IF NOT EXISTS data_fim DATE"
        ))
        conn.commit()
    print("Migração concluída: coluna data_fim adicionada a paradas_maquina_polijuta.")
