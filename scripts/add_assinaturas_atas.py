"""Adiciona colunas de assinatura (base64 PNG) às três tabelas de atas."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import create_app
from app.models.user import db

app = create_app()

COLUNAS = {
    'atas_polijuta': [
        'assinatura_tecelagem',
        'assinatura_impressao',
        'assinatura_acabamento',
        'assinatura_bpf',
    ],
    'atas_supra': [
        'assinatura_tecelagem',
        'assinatura_extrusao_pe',
        'assinatura_corte_solda',
        'assinatura_corte_acessorios',
        'assinatura_carimbadeira',
        'assinatura_acabamento',
        'assinatura_bpf',
    ],
    'atas_rafibag': [
        'assinatura_corte_corpo',
        'assinatura_corte_acessorios',
        'assinatura_corte_alca',
        'assinatura_corte_trava',
        'assinatura_bpf',
    ],
}

with app.app_context():
    with db.engine.connect() as conn:
        for tabela, colunas in COLUNAS.items():
            for col in colunas:
                try:
                    conn.execute(db.text(f'ALTER TABLE {tabela} ADD COLUMN IF NOT EXISTS {col} TEXT'))
                    print(f'  OK  {tabela}.{col}')
                except Exception as e:
                    print(f'  ERR {tabela}.{col}: {e}')
        conn.commit()
    print('\nMigração concluída.')
