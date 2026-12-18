"""Cria a tabela atas_seguranca se não existir."""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.ata import AtaSeguranca

app = create_app()

with app.app_context():
    db.Model.metadata.create_all(db.engine, tables=[AtaSeguranca.__table__])
    print("Tabela 'atas_seguranca' criada (ou já existia).")
    print("Campos: extrusao, tecelagem, impressao, acabamento + assinaturas")
