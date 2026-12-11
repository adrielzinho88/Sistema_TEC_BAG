"""Copia as metas de premiação do TEC.BAG para o setor SUPRA.

A operação é idempotente: metas já copiadas não são inseridas novamente.
Uso:
    python scripts/copy_metas_tec_bag_to_supra.py
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
load_dotenv(BASE_DIR / '.env')

from app import create_app
from app.models.user import db


COPY_COLUMNS = (
    'nome', 'tipo', 'percentual_minimo', 'valor_premio',
    'periodo_avaliacao', 'turno', 'tipo_tecido', 'gramatura', 'largura',
    'meta_metros', 'valor_por_percentual', 'percentual_maximo', 'ativo',
    'descricao', 'observacoes', 'data_criacao', 'data_atualizacao'
)


def copy_metas() -> int:
    app = create_app()
    columns = ', '.join(COPY_COLUMNS)
    equality = ' AND '.join(
        f'target.{column} IS NOT DISTINCT FROM source.{column}'
        for column in COPY_COLUMNS
    )
    sql = f"""
        INSERT INTO metas_premiacao_supra ({columns})
        SELECT {', '.join(f'source.{column}' for column in COPY_COLUMNS)}
        FROM metas_premiacao_tec_bag AS source
        WHERE NOT EXISTS (
            SELECT 1
            FROM metas_premiacao_supra AS target
            WHERE {equality}
        )
    """

    with app.app_context():
        try:
            result = db.session.execute(db.text(sql))
            db.session.commit()
            copied = result.rowcount if result.rowcount is not None else 0
            print(f'{copied} meta(s) copiada(s) para metas_premiacao_supra.')
            return copied
        except Exception:
            db.session.rollback()
            raise


if __name__ == '__main__':
    copy_metas()
