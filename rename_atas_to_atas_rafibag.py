"""
Script para renomear a tabela 'atas' para 'atas_rafibag' no banco de dados.
Execute uma única vez: python scripts/rename_atas_to_atas_rafibag.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from sqlalchemy import inspect, text


def rename_atas_table():
    app = create_app()

    with app.app_context():
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()

        if 'atas_rafibag' in tables:
            print("✓ Tabela 'atas_rafibag' já existe. Nada a fazer.")
            return

        if 'atas' not in tables:
            print("⚠  Tabela 'atas' não encontrada. Criando 'atas_rafibag' do zero...")
            from app.models.ata import AtaRafibag
            db.create_all()
            print("✓ Tabela 'atas_rafibag' criada com sucesso.")
            return

        print("Renomeando tabela 'atas' → 'atas_rafibag'...")
        with db.engine.begin() as conn:
            conn.execute(text("ALTER TABLE atas RENAME TO atas_rafibag"))
        print("✓ Tabela renomeada com sucesso!")


if __name__ == '__main__':
    rename_atas_table()
