#!/usr/bin/env python3
"""
Reseta/realinha a sequência do campo id da tabela leituras_contador.

Uso:
    python scripts/reset_leituras_id_sequence.py

Comportamento:
- Se houver registros, o próximo ID será MAX(id)+1 (remove descompasso da sequence).
- Se a tabela estiver vazia, o próximo ID volta para 1.

Compatível com SQLite e PostgreSQL.
"""

import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app
from app.models.user import db


TABLE_NAME = 'leituras_contador'


def get_max_id() -> int:
    result = db.session.execute(db.text(f"SELECT COALESCE(MAX(id), 0) FROM {TABLE_NAME}"))
    value = result.scalar()
    return int(value or 0)


def reset_sqlite_sequence(max_id: int) -> None:
    table_empty = max_id == 0

    try:
        db.session.execute(db.text("DELETE FROM sqlite_sequence WHERE name = :name"), {'name': TABLE_NAME})

        if not table_empty:
            db.session.execute(
                db.text("INSERT INTO sqlite_sequence(name, seq) VALUES (:name, :seq)"),
                {'name': TABLE_NAME, 'seq': max_id}
            )

    except Exception:
        db.session.rollback()
        # Alguns bancos SQLite sem AUTOINCREMENT podem não ter sqlite_sequence.
        # Nesse caso, o ROWID já segue automaticamente o maior id existente.


def reset_postgres_sequence(max_id: int) -> None:
    sequence_query = db.text("SELECT pg_get_serial_sequence(:table_name, 'id')")
    sequence_name = db.session.execute(sequence_query, {'table_name': TABLE_NAME}).scalar()

    if not sequence_name:
        raise RuntimeError(f"Não foi possível localizar sequence da tabela {TABLE_NAME}.")

    if max_id == 0:
        db.session.execute(
            db.text("SELECT setval(:seq_name, 1, false)"),
            {'seq_name': sequence_name}
        )
    else:
        db.session.execute(
            db.text("SELECT setval(:seq_name, :max_id, true)"),
            {'seq_name': sequence_name, 'max_id': max_id}
        )


def main() -> int:
    app = create_app('development')

    with app.app_context():
        try:
            engine = db.session.get_bind()
            if engine is None:
                raise RuntimeError('Não foi possível obter conexão com o banco.')

            dialect = engine.dialect.name
            max_id = get_max_id()

            if dialect == 'sqlite':
                reset_sqlite_sequence(max_id)
            elif dialect in ('postgresql', 'postgres'):
                reset_postgres_sequence(max_id)
            else:
                raise RuntimeError(f"Dialeto de banco não suportado: {dialect}")

            db.session.commit()

            if max_id == 0:
                print(f"✅ Sequence de '{TABLE_NAME}' resetada. Próximo ID será 1.")
            else:
                print(
                    f"✅ Sequence de '{TABLE_NAME}' realinhada com MAX(id)={max_id}. "
                    f"Próximo ID será {max_id + 1}."
                )

            return 0

        except Exception as exc:
            db.session.rollback()
            print(f"❌ Erro ao resetar sequence: {exc}")
            return 1


if __name__ == '__main__':
    raise SystemExit(main())
