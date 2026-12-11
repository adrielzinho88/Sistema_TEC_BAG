"""
Script para renomear a tabela 'atas' para 'atas_polijuta' no banco de dados.
"""
import os
import sys

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from sqlalchemy import text

def rename_atas_table():
    """Renomear tabela de atas para atas_polijuta."""
    app = create_app()
    
    with app.app_context():
        try:
            # Verificar se a tabela antiga existe
            result = db.session.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'atas'
                );
            """))
            table_exists = result.scalar()
            
            if not table_exists:
                print("⚠ Tabela 'atas' não encontrada. Possivelmente já foi renomeada ou não existe.")
                
                # Verificar se a nova tabela já existe
                result_new = db.session.execute(text("""
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables 
                        WHERE table_schema = 'public' 
                        AND table_name = 'atas_polijuta'
                    );
                """))
                new_table_exists = result_new.scalar()
                
                if new_table_exists:
                    print("✓ Tabela 'atas_polijuta' já existe no banco de dados.")
                else:
                    print("ℹ Criando nova tabela 'atas_polijuta'...")
                    db.create_all()
                    print("✓ Tabela 'atas_polijuta' criada com sucesso!")
                
                return
            
            print("Renomeando tabela 'atas' para 'atas_polijuta'...")
            
            # Renomear a tabela
            db.session.execute(text("ALTER TABLE atas RENAME TO atas_polijuta;"))
            db.session.commit()
            
            print("✓ Tabela renomeada com sucesso!")
            print("\nNova estrutura:")
            print("  - Tabela: atas_polijuta")
            print("  - Todos os dados foram preservados")
            
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro ao renomear tabela: {e}")
            raise

if __name__ == '__main__':
    rename_atas_table()
