"""
Migração segura para criar tabelas dedicadas do SUPRA.

IMPORTANTE:
- Idempotente (pode executar mais de uma vez)
- Não altera rotas existentes
- Não remove nem renomeia tabelas atuais
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Diretório raiz do projeto
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Carrega variáveis do .env
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from app import create_app
from app.models.user import db


def run_migration() -> bool:
    app = create_app()

    with app.app_context():
        script_path = os.path.join(os.path.dirname(__file__), 'create_supra_dedicated_core_tables.sql')

        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                sql_script = f.read()

            commands = [cmd.strip() for cmd in sql_script.split(';') if cmd.strip()]

            for i, command in enumerate(commands, start=1):
                print(f"[{i}/{len(commands)}] Executando comando SQL...")
                db.session.execute(db.text(command))

            db.session.commit()
            print('\nMigração SUPRA concluída com sucesso.')
            return True

        except Exception as exc:
            db.session.rollback()
            print(f"\nErro na migração SUPRA: {exc}")
            return False


if __name__ == '__main__':
    ok = run_migration()
    if not ok:
        sys.exit(1)
