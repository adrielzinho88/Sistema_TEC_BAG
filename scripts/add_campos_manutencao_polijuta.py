"""
Migração: adiciona colunas tipo_manutencao, tecnico e num_pecas
à tabela paradas_maquina_polijuta.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

app = create_app()
with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(db.text("""
            ALTER TABLE paradas_maquina_polijuta
                ADD COLUMN IF NOT EXISTS tipo_manutencao VARCHAR(100),
                ADD COLUMN IF NOT EXISTS tecnico VARCHAR(100),
                ADD COLUMN IF NOT EXISTS num_pecas VARCHAR(50)
        """))
        conn.commit()
    print("Migração concluída: colunas tipo_manutencao, tecnico e num_pecas adicionadas.")
