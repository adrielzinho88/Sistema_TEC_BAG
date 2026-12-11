"""
Script para adicionar campo 'ativo' em múltiplas tabelas
Aplica soft delete (inativar ao invés de excluir)
"""
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from sqlalchemy import text

def add_ativo_field():
    app = create_app()
    
    with app.app_context():
        try:
            # Lista de tabelas que precisam do campo 'ativo'
            tables = [
                'lancamentos_celula_corte',
                'maquinas_rafibag',
                'maquinas_tec_bag',
                'paradas_maquina_rafibag',
                'paradas_maquina_polijuta',
                'lancamentos_acabamento'
            ]
            
            print("=== Adicionando campo 'ativo' em múltiplas tabelas ===\n")
            
            for table_name in tables:
                try:
                    # Verificar se a coluna já existe
                    check_column = text(f"""
                        SELECT COUNT(*) 
                        FROM information_schema.columns 
                        WHERE table_name = '{table_name}' 
                        AND column_name = 'ativo'
                    """)
                    
                    result = db.session.execute(check_column).scalar()
                    
                    if result > 0:
                        print(f"✓ Tabela '{table_name}' já possui o campo 'ativo'")
                        continue
                    
                    # Adicionar a coluna 'ativo' com valor padrão TRUE
                    alter_query = text(f"""
                        ALTER TABLE {table_name} 
                        ADD COLUMN ativo BOOLEAN DEFAULT TRUE
                    """)
                    
                    db.session.execute(alter_query)
                    db.session.commit()
                    
                    print(f"✓ Campo 'ativo' adicionado com sucesso na tabela '{table_name}'")
                    
                except Exception as e:
                    db.session.rollback()
                    print(f"✗ Erro ao adicionar campo na tabela '{table_name}': {str(e)}")
                    continue
            
            print("\n=== Migração concluída ===")
            
        except Exception as e:
            print(f"Erro geral: {str(e)}")
            db.session.rollback()

if __name__ == '__main__':
    add_ativo_field()
