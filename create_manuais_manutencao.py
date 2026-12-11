"""Cria tabela manuais_manutencao para armazenamento de manuais com QR Code."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.manuais import ManualManutencao  # garante que o modelo está registrado

app = create_app()

with app.app_context():
    db.create_all()
    # Verificar se a tabela foi criada
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    if 'manuais_manutencao' in inspector.get_table_names():
        print('[OK] Tabela manuais_manutencao criada/verificada com sucesso.')
    else:
        print('[ERRO] Tabela não foi criada.')
