"""Adiciona coluna bpf (TEXT) nas tabelas atas_polijuta, atas_supra e atas_rafibag."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db

app = create_app()

with app.app_context():
    tabelas = ['atas_polijuta', 'atas_supra', 'atas_rafibag']
    with db.engine.connect() as conn:
        for tabela in tabelas:
            try:
                conn.execute(db.text(f"ALTER TABLE {tabela} ADD COLUMN IF NOT EXISTS bpf TEXT"))
                conn.commit()
                print(f"[OK] Coluna bpf adicionada em {tabela}")
            except Exception as e:
                print(f"[ERRO] {tabela}: {e}")
    print("Migração concluída.")
