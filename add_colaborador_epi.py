"""Adiciona coluna colaborador em solicitacoes_epi (caso já exista a tabela)."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import create_app
from app.models.user import db
from sqlalchemy import text, inspect

app = create_app()

COLUNAS = {
    'colaborador':    "ALTER TABLE solicitacoes_epi ADD COLUMN colaborador VARCHAR(150)",
    'foto_liberacao': "ALTER TABLE solicitacoes_epi ADD COLUMN foto_liberacao TEXT",
}

with app.app_context():
    inspector = inspect(db.engine)
    if not inspector.has_table('solicitacoes_epi'):
        print("Tabela 'solicitacoes_epi' não existe — será criada pelo db.create_all().")
    else:
        cols = {c['name'] for c in inspector.get_columns('solicitacoes_epi')}
        for col, sql in COLUNAS.items():
            if col not in cols:
                db.session.execute(text(sql))
                db.session.commit()
                print(f"Coluna '{col}' adicionada em 'solicitacoes_epi'.")
            else:
                print(f"Coluna '{col}' já existe.")
