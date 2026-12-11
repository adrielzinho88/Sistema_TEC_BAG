"""
Script para criar a tabela de lançamento de resíduo - Extrusão
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
load_dotenv(dotenv_path=BASE_DIR / '.env')

from app import create_app
from app.models.user import db
from sqlalchemy import inspect


def criar_tabela():
    app = create_app('development')
    with app.app_context():
        inspector = inspect(db.engine)
        if 'residuo_extrusao' in inspector.get_table_names():
            print('✓ Tabela residuo_extrusao já existe!')
            return
        from app.models.extrusao import ResiduoExtrusao  # noqa
        db.create_all()
        print('✓ Tabela residuo_extrusao criada com sucesso!')


if __name__ == '__main__':
    criar_tabela()
