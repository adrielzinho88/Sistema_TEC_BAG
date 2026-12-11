import os
import sys
from sqlalchemy import create_engine, text

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


def main() -> int:
    if load_dotenv:
        load_dotenv()
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("[ERR] DATABASE_URL nao configurada")
        return 1

    engine = create_engine(database_url)
    with engine.begin() as conn:
        conn.execute(
            text(
                "ALTER TABLE metas_premiacao "
                "ALTER COLUMN gramatura TYPE VARCHAR(200) "
                "USING gramatura::text"
            )
        )

    print("[OK] Coluna gramatura alterada para VARCHAR(200)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
