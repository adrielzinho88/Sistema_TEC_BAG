"""
Script para adicionar coluna limpeza à tabela controle_consumo_extrusao
"""
import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
env_path = BASE_DIR / '.env'
load_dotenv(dotenv_path=env_path)

from app import create_app
from app.models.user import db
from sqlalchemy import inspect, text

def adicionar_coluna_limpeza():
    app = create_app('development')

    with app.app_context():
        inspector = inspect(db.engine)

        if 'controle_consumo_extrusao' not in inspector.get_table_names():
            print("✗ Tabela controle_consumo_extrusao não encontrada.")
            return

        colunas = [c['name'] for c in inspector.get_columns('controle_consumo_extrusao')]

        if 'limpeza' in colunas:
            print("✓ Coluna limpeza já existe na tabela controle_consumo_extrusao.")
            return

        print("Adicionando coluna limpeza...")
        db.session.execute(text(
            "ALTER TABLE controle_consumo_extrusao ADD COLUMN limpeza NUMERIC(10,2) DEFAULT 0"
        ))
        db.session.commit()
        print("✓ Coluna limpeza adicionada com sucesso!")

if __name__ == '__main__':
    adicionar_coluna_limpeza()
