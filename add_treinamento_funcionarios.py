"""
Script para adicionar campos de treinamento aos funcionários
"""
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app
from app.models.user import db
from datetime import datetime

app = create_app()

with app.app_context():
    try:
        # Adicionar coluna em_treinamento
        db.session.execute(db.text('''
            ALTER TABLE funcionarios ADD COLUMN em_treinamento BOOLEAN DEFAULT 0
        '''))
        
        # Adicionar coluna data_inicio_treinamento
        db.session.execute(db.text('''
            ALTER TABLE funcionarios ADD COLUMN data_inicio_treinamento DATETIME
        '''))
        
        db.session.commit()
        print("✓ Colunas adicionadas com sucesso!")
        print("  - em_treinamento (BOOLEAN)")
        print("  - data_inicio_treinamento (DATETIME)")
        
    except Exception as e:
        db.session.rollback()
        print(f"✗ Erro ao adicionar colunas: {e}")
