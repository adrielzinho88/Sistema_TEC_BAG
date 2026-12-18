#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para adicionar tabelas de preventivas para múltiplos setores
Cria as tabelas: preventivas_rafibag, preventivas_supra
"""

import sys
sys.path.insert(0, '..')

from app.models.user import db
from app.models.Tecelagem import (
    PreventivaRafibag,
    PreventivaSupra
)
from app import create_app

def criar_tabelas():
    app = create_app()
    
    with app.app_context():
        try:
            # Criar as tabelas
            print("Criando tabelas de preventivas para Rafibag e Supra...")
            
            db.create_all()
            
            print("✓ Tabelas criadas com sucesso!")
            print("\nTabelas criadas:")
            print("  - preventivas_rafibag")
            print("  - preventivas_supra")
            
        except Exception as e:
            print(f"✗ Erro ao criar tabelas: {e}")
            sys.exit(1)

if __name__ == '__main__':
    criar_tabelas()
