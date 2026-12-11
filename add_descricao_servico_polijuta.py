"""
Migração: adiciona coluna descricao_servico à tabela paradas_maquina_polijuta.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

app = create_app()
with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(db.text(
            "ALTER TABLE paradas_maquina_polijuta ADD COLUMN IF NOT EXISTS descricao_servico TEXT"
        ))
        conn.commit()
    print("Migração concluída: coluna descricao_servico adicionada.")
