"""
Migração: Adiciona índices nas tabelas nao_conforme_* para melhorar performance de consultas.

Problema original: GET /api/nao-conforme levava ~584ms de query_time devido à ausência
de índices nas colunas mais filtradas (data_lancamento, status, setor, tipo_falha).

Execução:
    python scripts/add_indexes_nao_conforme.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db
from sqlalchemy import text

TABELAS = [
    'nao_conforme_polijuta',
    'nao_conforme_rafibag',
    'nao_conforme_supra',
]

INDICES = [
    ('data_lancamento', 'idx_{tabela}_data_lancamento'),
    ('status',          'idx_{tabela}_status'),
    ('setor',           'idx_{tabela}_setor'),
    ('tipo_falha',      'idx_{tabela}_tipo_falha'),
]


def criar_indice(conn, tabela, coluna, nome_idx):
    try:
        conn.execute(text(
            f"CREATE INDEX IF NOT EXISTS {nome_idx} ON {tabela} ({coluna})"
        ))
        print(f"  [OK] {nome_idx}")
    except Exception as e:
        print(f"  [ERRO] {nome_idx}: {e}")


def main():
    app = create_app()
    with app.app_context():
        with db.engine.connect() as conn:
            for tabela in TABELAS:
                print(f"\n{tabela}:")
                for coluna, template in INDICES:
                    nome_idx = template.format(tabela=tabela)
                    criar_indice(conn, tabela, coluna, nome_idx)
            conn.commit()
    print("\nMigração concluída.")


if __name__ == '__main__':
    main()
