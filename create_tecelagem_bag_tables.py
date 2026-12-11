"""
Script para criar/alinear tabelas do modulo Tecelagem Bag (SUPRA)
com a mesma estrutura funcional usada no modulo Polijuta.

Uso:
    python scripts/create_tecelagem_bag_tables.py
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Adicionar o diretorio raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Carregar variaveis de ambiente do projeto (.env)
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from app import create_app
from app.models.user import db


def criar_tabelas_tecelagem_bag() -> bool:
    app = create_app()

    with app.app_context():
        script_path = os.path.join(os.path.dirname(__file__), 'create_tecelagem_bag_tables.sql')

        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                sql_script = f.read()

            # Executa comando a comando para facilitar rastreio em caso de erro
            commands = [cmd.strip() for cmd in sql_script.split(';') if cmd.strip()]

            for i, command in enumerate(commands, start=1):
                print(f"[{i}/{len(commands)}] Executando comando SQL...")
                db.session.execute(db.text(command))

            db.session.commit()
            print('\nTabelas/migracoes da Tecelagem Bag SUPRA aplicadas com sucesso.')
            return True

        except Exception as e:
            db.session.rollback()
            print(f"\nErro ao aplicar migracao da Tecelagem Bag SUPRA: {e}")
            return False


if __name__ == '__main__':
    ok = criar_tabelas_tecelagem_bag()
    if not ok:
        sys.exit(1)
