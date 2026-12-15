"""
Script para adicionar coluna responsavel à tabela manutencao_bobinadeiras
"""
import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
load_dotenv(dotenv_path=BASE_DIR / '.env')

from app import create_app
from app.models.user import db
from sqlalchemy import inspect, text

def adicionar_coluna_responsavel():
    app = create_app('development')

    with app.app_context():
        inspector = inspect(db.engine)

        if 'manutencao_bobinadeiras' not in inspector.get_table_names():
            print("✗ Tabela manutencao_bobinadeiras não encontrada.")
            return

        colunas = [c['name'] for c in inspector.get_columns('manutencao_bobinadeiras')]

        if 'responsavel' in colunas:
            print("✓ Coluna responsavel já existe.")
            return

        print("Adicionando coluna responsavel...")
        db.session.execute(text(
            "ALTER TABLE manutencao_bobinadeiras ADD COLUMN responsavel VARCHAR(120)"
        ))
        db.session.commit()
        print("✓ Coluna responsavel adicionada com sucesso!")

if __name__ == '__main__':
    adicionar_coluna_responsavel()
