"""
Script para adicionar coluna largura na tabela metas_premiacao
"""
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.models.user import db
from app import create_app
from sqlalchemy import text

def add_largura_column():
    """Adiciona coluna largura à tabela metas_premiacao"""
    app = create_app()
    
    with app.app_context():
        try:
            # Verificar se a coluna já existe
            result = db.session.execute(text("""
                SELECT COUNT(*) as count
                FROM pragma_table_info('metas_premiacao')
                WHERE name = 'largura'
            """))
            
            count = result.fetchone()[0]
            
            if count == 0:
                print("Adicionando coluna 'largura' à tabela metas_premiacao...")
                
                # Adicionar coluna largura
                db.session.execute(text("""
                    ALTER TABLE metas_premiacao 
                    ADD COLUMN largura NUMERIC(6, 3)
                """))
                
                db.session.commit()
                print("✓ Coluna 'largura' adicionada com sucesso!")
                print("  - Tipo: NUMERIC(6, 3)")
                print("  - Permite valores NULL")
                print("\nA coluna 'largura' permite definir uma largura específica para cada meta.")
                print("Exemplo: 1.2, 2.0, 2.2 metros")
            else:
                print("✓ A coluna 'largura' já existe na tabela metas_premiacao")
            
        except Exception as e:
            print(f"✗ Erro ao adicionar coluna: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    print("=" * 70)
    print("MIGRAÇÃO: Adicionar coluna largura à tabela metas_premiacao")
    print("=" * 70)
    print()
    
    add_largura_column()
    
    print()
    print("=" * 70)
    print("Migração concluída!")
    print("=" * 70)
