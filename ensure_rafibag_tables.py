import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app
from app.models.user import db
from app.models.Tecelagem import MaquinaRafibag, NaoConformeRafibag
from app.models.funcionario import FuncionarioRafibag
from sqlalchemy import inspect

app = create_app('development')

with app.app_context():
    db.create_all()
    db.Model.metadata.create_all(
        db.engine,
        tables=[
            MaquinaRafibag.__table__,
            FuncionarioRafibag.__table__,
            NaoConformeRafibag.__table__
        ]
    )

    inspector = inspect(db.engine)
    table_names = sorted(inspector.get_table_names())

    print('NAO_CONFORME_RAFIBAG_EXISTE:', inspector.has_table('nao_conforme_rafibag'))

    print('TABELAS:')
    for table_name in table_names:
        print(table_name)
