#!/usr/bin/env python3
"""
Script de migração para criar a tabela de Não Conformidade
Executar: python scripts/migrate_nao_conforme.py
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.Tecelagem import NaoConforme

def migrate_nao_conforme():
    """Cria a tabela de não conformidade"""
    
    app = create_app('development')
    
    print("\n" + "=" * 70)
    print("MIGRAÇÃO: Criando tabela de Não Conformidade")
    print("=" * 70 + "\n")
    
    with app.app_context():
        try:
            # Verificar se a tabela já existe
            if db.inspect(db.engine).has_table('nao_conforme'):
                print("✓ Tabela 'nao_conforme' já existe")
                return True
            
            print("Criando tabela 'nao_conforme'...")
            
            # Criar a tabela
            db.create_all()
            
            print("✅ Tabela criada com sucesso!")
            
            # Verificar estrutura
            inspector = db.inspect(db.engine)
            columns = inspector.get_columns('nao_conforme')
            
            print("\n📊 Estrutura da tabela:")
            for col in columns:
                print(f"   - {col['name']}: {col['type']}")
            
            print("\n✅ Migração concluída com sucesso!")
            return True
            
        except Exception as e:
            print(f"\n❌ Erro na migração: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    success = migrate_nao_conforme()
    sys.exit(0 if success else 1)
