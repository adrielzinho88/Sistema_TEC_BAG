import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app
from app.models.user import db
from app.models.Tecelagem import NaoConformeSupra
from sqlalchemy import inspect

app = create_app('development')

with app.app_context():
    # Garante que a tabela de Supra existe
    db.Model.metadata.create_all(
        db.engine,
        tables=[NaoConformeSupra.__table__]
    )

    inspector = inspect(db.engine)
    print('NAO_CONFORME_SUPRA_EXISTE:', inspector.has_table('nao_conforme_supra'))

    if inspector.has_table('nao_conforme_supra'):
        print('Tabela nao_conforme_supra pronta para uso.')
    else:
        print('Falha ao criar tabela nao_conforme_supra.')
