import os
import sys
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / '.env')
sys.path.append(str(ROOT_DIR))

from sqlalchemy import create_engine, text
from config.config import config


def get_database_url():
    env = os.getenv('FLASK_ENV', 'development')
    cfg = config.get(env, config['default'])
    return cfg.SQLALCHEMY_DATABASE_URI


def is_sqlite(url):
    return url.startswith('sqlite')


def alter_postgres(conn):
    conn.execute(text('ALTER TABLE "user" ALTER COLUMN password_hash TYPE VARCHAR(255)'))


def alter_sqlite(conn):
    conn.execute(text('''
        CREATE TABLE user_tmp (
            id INTEGER PRIMARY KEY,
            username VARCHAR(80) NOT NULL UNIQUE,
            email VARCHAR(120) UNIQUE,
            password_hash VARCHAR(255),
            access_pages TEXT,
            nome_completo VARCHAR(150),
            turno VARCHAR(50),
            funcao VARCHAR(80),
            ativo BOOLEAN,
            admin BOOLEAN,
            ultimo_login DATETIME,
            criado_em DATETIME
        )
    '''))

    conn.execute(text('''
        INSERT INTO user_tmp (
            id, username, email, password_hash, access_pages, nome_completo,
            turno, funcao, ativo, admin, ultimo_login, criado_em
        )
        SELECT
            id, username, email, password_hash, access_pages, nome_completo,
            turno, funcao, ativo, admin, ultimo_login, criado_em
        FROM user
    '''))

    conn.execute(text('DROP TABLE user'))
    conn.execute(text('ALTER TABLE user_tmp RENAME TO user'))


def main():
    url = get_database_url()
    engine = create_engine(url)

    with engine.begin() as conn:
        if is_sqlite(url):
            alter_sqlite(conn)
            print('password_hash agora com tamanho 255 (SQLite).')
            return

        alter_postgres(conn)
        print('password_hash agora com tamanho 255 (PostgreSQL).')


if __name__ == '__main__':
    main()
