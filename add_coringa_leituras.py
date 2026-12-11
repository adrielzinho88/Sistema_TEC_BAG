"""
Script para adicionar coluna coringa na tabela leituras_contador
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from sqlalchemy import text

def add_coringa_column():
    """Adiciona coluna coringa na tabela leituras_contador"""
    
    app = create_app()
    
    with app.app_context():
        try:
            print("\n" + "="*60)
            print("ADICIONANDO COLUNA coringa")
            print("="*60 + "\n")
            
            # Verificar se a coluna já existe
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('leituras_contador')]
            
            if 'coringa' in columns:
                print("✓ Coluna 'coringa' já existe na tabela")
            else:
                print("→ Adicionando coluna 'coringa'...")
                # Adicionar a coluna
                with db.engine.connect() as conn:
                    conn.execute(text(
                        "ALTER TABLE leituras_contador ADD COLUMN coringa VARCHAR(100)"
                    ))
                    conn.commit()
                print("✓ Coluna adicionada com sucesso")
            
            # Verificar resultados
            print("\n→ Verificando resultados...")
            with db.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT 
                        COUNT(*) as total_leituras,
                        COUNT(coringa) as leituras_com_coringa,
                        COUNT(urdumeiro) as leituras_com_urdumeiro
                    FROM leituras_contador
                """))
                stats = result.fetchone()
                
                print(f"\nEstatísticas:")
                print(f"  - Total de leituras: {stats[0]}")
                print(f"  - Leituras com urdumeiro: {stats[2]}")
                print(f"  - Leituras com coringa: {stats[1]}")
            
            print("\n" + "="*60)
            print("MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
            print("="*60 + "\n")
            
        except Exception as e:
            print(f"\n❌ Erro ao adicionar coluna: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    add_coringa_column()
