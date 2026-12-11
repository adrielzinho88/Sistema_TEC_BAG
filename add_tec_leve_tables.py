"""
Script de migração: cria as tabelas dedicadas do setor Tecelagem Leve.

Tabelas criadas:
  - maquinas_tec_leve
  - leituras_tec_leve
  - metas_premiacao_tec_leve

Execute com:
    python scripts/add_tec_leve_tables.py
"""

import sys
import os

# Garante que o projeto esteja no path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db
# Importar os novos models para que o SQLAlchemy os reconheça
from app.models.Tecelagem import MaquinaTecLeve, LeituraContadorTecLeve, MetaPremiacaoTecLeve  # noqa: F401

def criar_tabelas():
    app = create_app()
    with app.app_context():
        inspector = db.inspect(db.engine)
        tabelas_existentes = inspector.get_table_names()
        novas_tabelas = [
            'maquinas_tec_leve',
            'leituras_tec_leve',
            'metas_premiacao_tec_leve',
        ]

        tabelas_faltando = [t for t in novas_tabelas if t not in tabelas_existentes]

        if not tabelas_faltando:
            print("Todas as tabelas TEC_LEVE já existem. Nada a fazer.")
            return

        print(f"Criando tabelas: {tabelas_faltando}")

        # Cria apenas as tabelas que ainda não existem
        for tabela in tabelas_faltando:
            for model in [MaquinaTecLeve, LeituraContadorTecLeve, MetaPremiacaoTecLeve]:
                if model.__tablename__ == tabela:
                    model.__table__.create(db.engine)
                    print(f"  ✓ Tabela '{tabela}' criada com sucesso.")
                    break

        print("\nMigração concluída.")

if __name__ == '__main__':
    criar_tabelas()
