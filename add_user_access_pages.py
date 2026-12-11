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


def column_exists_sqlite(conn):
    result = conn.execute(text('PRAGMA table_info("user")'))
    return any(row[1] == 'access_pages' for row in result.fetchall())


def column_exists_postgres(conn):
    query = text(
        """
        SELECT 1
        FROM information_schema.columns
        WHERE table_name = 'user'
          AND column_name = 'access_pages'
        """
    )
    return conn.execute(query).first() is not None


def main():
    database_url = get_database_url()
    engine = create_engine(database_url)

    with engine.begin() as conn:
        if database_url.startswith('sqlite'):
            if column_exists_sqlite(conn):
                print('Coluna access_pages ja existe.')
                return

            conn.execute(text("ALTER TABLE user ADD COLUMN access_pages TEXT DEFAULT '[]'"))
            print('Coluna access_pages adicionada (SQLite).')
            return

        if column_exists_postgres(conn):
            print('Coluna access_pages ja existe.')
            return

        conn.execute(text("ALTER TABLE \"user\" ADD COLUMN access_pages TEXT DEFAULT '[]'"))
        print('Coluna access_pages adicionada (PostgreSQL).')


if __name__ == '__main__':
    main()
