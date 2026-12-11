"""
Script para criar a tabela de atas Supra no banco de dados.
"""
import os
import sys

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.ata import AtaSupra

def create_atas_supra_table():
    """Criar tabela de atas Supra."""
    app = create_app()
    
    with app.app_context():
        print("Criando tabela de atas Supra...")
        
        # Criar tabela
        db.create_all()
        
        print("✓ Tabela 'atas_supra' criada com sucesso!")
        print("\nEstrutura da tabela:")
        print("  - id (INTEGER, PRIMARY KEY)")
        print("  - data (DATE, NOT NULL)")
        print("  - turno (VARCHAR(1), NOT NULL)")
        print("  - assistente (VARCHAR(100), NOT NULL)")
        print("  - tecelagem (TEXT)")
        print("  - impressao (TEXT)")
        print("  - acabamento (TEXT)")
        print("  - responsavel (VARCHAR(100), NOT NULL)")
        print("  - criado_em (DATETIME)")
        print("  - atualizado_em (DATETIME)")

if __name__ == '__main__':
    create_atas_supra_table()
