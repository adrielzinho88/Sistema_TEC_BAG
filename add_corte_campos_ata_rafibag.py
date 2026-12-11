"""
Migração: adiciona colunas corte_corpo, corte_acessorios, corte_alca, corte_trava
à tabela atas_rafibag (substitui semânticamente tecelagem/impressao/acabamento).
As colunas antigas são mantidas para não perder histórico.

Rodar: python scripts/add_corte_campos_ata_rafibag.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        for col in ['corte_corpo', 'corte_acessorios', 'corte_alca', 'corte_trava']:
            try:
                conn.execute(db.text(
                    f"ALTER TABLE atas_rafibag ADD COLUMN IF NOT EXISTS {col} TEXT"
                ))
                print(f"  Coluna '{col}' adicionada.")
            except Exception as e:
                print(f"  Aviso ao adicionar '{col}': {e}")
        conn.commit()

    print("Migração concluída.")
