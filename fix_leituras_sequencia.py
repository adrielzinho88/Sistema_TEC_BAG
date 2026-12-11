"""
Recalcula leitura_anterior e producao_metros das leituras de contador,
respeitando a ordem cronológica por máquina (data, hora, id).

Uso:
  python scripts/fix_leituras_sequencia.py          # dry-run
  python scripts/fix_leituras_sequencia.py --apply  # aplica alterações
"""

import os
import sys
from decimal import Decimal

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask
from config.config import Config
from app.models.user import db
from app.models.funcionario import Funcionario  # noqa: F401
from app.models.Tecelagem import Maquina, LeituraContador


def _to_decimal(value):
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def main(apply_changes: bool = False):
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    with app.app_context():
        maquinas = Maquina.query.order_by(Maquina.id.asc()).all()

        total_linhas = 0
        total_corrigidas = 0

        for maquina in maquinas:
            contador_inicial = _to_decimal(maquina.contador_inicial) or Decimal('0')

            leituras = LeituraContador.query.filter(
                LeituraContador.maquina_id == maquina.id
            ).order_by(
                LeituraContador.data_leitura.asc(),
                LeituraContador.hora_leitura.asc(),
                LeituraContador.id.asc()
            ).all()

            if not leituras:
                continue

            leitura_base = contador_inicial

            for leitura in leituras:
                total_linhas += 1

                leitura_atual = _to_decimal(leitura.leitura_atual) or Decimal('0')
                nova_anterior = leitura_base
                nova_producao = leitura_atual - nova_anterior

                atual_anterior = _to_decimal(leitura.leitura_anterior)
                atual_producao = _to_decimal(leitura.producao_metros)

                mudou = (atual_anterior != nova_anterior) or (atual_producao != nova_producao)

                if mudou:
                    total_corrigidas += 1
                    print(
                        f"[M{maquina.id}][L{leitura.id}] "
                        f"anterior {atual_anterior} -> {nova_anterior} | "
                        f"produção {atual_producao} -> {nova_producao}"
                    )

                    if apply_changes:
                        leitura.leitura_anterior = nova_anterior
                        leitura.producao_metros = nova_producao
                        leitura.calcular_producao_kg()

                leitura_base = leitura_atual

        print("-" * 70)
        print(f"Total de leituras analisadas: {total_linhas}")
        print(f"Total de leituras com inconsistência: {total_corrigidas}")

        if apply_changes:
            if total_corrigidas > 0:
                db.session.commit()
                print("Alterações aplicadas com sucesso.")
            else:
                print("Nenhuma alteração necessária.")
        else:
            print("Dry-run concluído. Para aplicar, execute com --apply.")


if __name__ == '__main__':
    apply_flag = '--apply' in sys.argv
    main(apply_changes=apply_flag)
