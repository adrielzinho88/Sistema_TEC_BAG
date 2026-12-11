#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para adicionar coluna em_treinamento à tabela leituras_contador
"""

import os
import sys
from sqlalchemy import inspect, text

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

def migrate_add_em_treinamento():
    """Adiciona coluna em_treinamento (Boolean, default False) à tabela leituras_contador"""
    
    app = create_app()
    
    with app.app_context():
        try:
            inspector = inspect(db.engine)

            if not inspector.has_table('leituras_contador'):
                print("✗ Tabela 'leituras_contador' não encontrada")
                return False

            colunas = {col['name'] for col in inspector.get_columns('leituras_contador')}
            if 'em_treinamento' in colunas:
                print("⚠ A coluna 'em_treinamento' já existe na tabela")
                return True

            print("Adicionando coluna 'em_treinamento' à tabela 'leituras_contador'...")
            
            # Comando SQL genérico que funciona com PostgreSQL e SQLite
            db.session.execute(text("""
                ALTER TABLE leituras_contador 
                ADD COLUMN em_treinamento BOOLEAN DEFAULT FALSE
            """))
            
            db.session.commit()
            print("✓ Coluna 'em_treinamento' adicionada com sucesso!")
            
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro ao adicionar coluna: {e}")
            return False
    
    return True

if __name__ == '__main__':
    success = migrate_add_em_treinamento()
    sys.exit(0 if success else 1)
