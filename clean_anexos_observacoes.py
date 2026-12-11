import os
import sys

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import create_app
from app.models.user import db
from app.models.Tecelagem import NaoConforme


def strip_anexos(observacoes: str) -> str:
    if not observacoes:
        return observacoes
    linhas = observacoes.splitlines()
    filtradas = [linha for linha in linhas if not linha.strip().startswith("Anexos:")]
    return "\n".join(filtradas).strip()


def main() -> int:
    if load_dotenv:
        load_dotenv()

    if not os.getenv("DATABASE_URL"):
        print("[ERR] DATABASE_URL nao configurada")
        return 1

    app = create_app(os.getenv("FLASK_ENV", "development"))

    with app.app_context():
        atualizados = 0
        for nc in NaoConforme.query.all():
            original = nc.observacoes or ""
            limpo = strip_anexos(original)
            if limpo != original:
                nc.observacoes = limpo
                atualizados += 1
        if atualizados:
            db.session.commit()

    print(f"[OK] Observacoes limpas. Atualizados: {atualizados}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
