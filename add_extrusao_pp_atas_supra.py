"""
Adiciona os campos extrusao_pp e assinatura_extrusao_pp à tabela atas_supra.
Executar: python scripts/add_extrusao_pp_atas_supra.py
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from sqlalchemy import text


def main():
    app = create_app()
    with app.app_context():
        try:
            db.session.execute(text("""
                ALTER TABLE atas_supra
                ADD COLUMN IF NOT EXISTS extrusao_pp TEXT;
            """))
            print("OK: Campo extrusao_pp adicionado")

            db.session.execute(text("""
                ALTER TABLE atas_supra
                ADD COLUMN IF NOT EXISTS assinatura_extrusao_pp TEXT;
            """))
            print("OK: Campo assinatura_extrusao_pp adicionado")

            db.session.commit()
            print("Migracao concluida com sucesso!")
        except Exception as e:
            db.session.rollback()
            print(f"ERRO: {e}")
            raise


if __name__ == '__main__':
    main()
