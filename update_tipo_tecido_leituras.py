from app import create_app
from app.models.user import db
from app.models.Tecelagem import LeituraContador, TipoTecido


def normalize(value: str) -> str:
    return ''.join(ch for ch in str(value or '').strip().upper() if ch.isalnum())


def main():
    app = create_app()
    with app.app_context():
        tipos = TipoTecido.query.all()
        if not tipos:
            print('Nenhum tipo de tecido cadastrado. Nada para atualizar.')
            return

        tipos_map = {}
        for tipo in tipos:
            if tipo.nome:
                tipos_map[normalize(tipo.nome)] = tipo.nome
            if tipo.codigo:
                tipos_map[normalize(tipo.codigo)] = tipo.nome or tipo.codigo

        leituras = LeituraContador.query.filter(LeituraContador.tipo_tecido.isnot(None)).all()
        atualizados = 0
        ignorados = 0

        for leitura in leituras:
            atual = leitura.tipo_tecido
            novo = tipos_map.get(normalize(atual))

            if novo and novo != atual:
                leitura.tipo_tecido = novo
                atualizados += 1
            else:
                ignorados += 1

        if atualizados > 0:
            db.session.commit()

        print(f'Atualizados: {atualizados}')
        print(f'Ignorados: {ignorados}')


if __name__ == '__main__':
    main()
