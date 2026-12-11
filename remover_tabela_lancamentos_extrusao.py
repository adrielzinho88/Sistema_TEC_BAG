"""
Script para remover a tabela lancamentos_extrusao (obsoleta)

ATENÇÃO: Este script irá DELETAR permanentemente a tabela lancamentos_extrusao
e todos os seus dados. Certifique-se de fazer backup antes de executar!

A tabela foi substituída por: controle_consumo_extrusao
"""
import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao path
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

# Carregar variáveis de ambiente do .env
from dotenv import load_dotenv
env_path = BASE_DIR / '.env'
load_dotenv(dotenv_path=env_path)

from app import create_app
from app.models.user import db
from sqlalchemy import inspect, text

def remover_tabela_lancamentos():
    """Remover tabela lancamentos_extrusao"""
    app = create_app('development')
    
    with app.app_context():
        inspector = inspect(db.engine)
        
        if 'lancamentos_extrusao' not in inspector.get_table_names():
            print("✓ Tabela lancamentos_extrusao já foi removida ou não existe!")
            return
        
        print("="*70)
        print("ATENÇÃO: REMOÇÃO DE TABELA")
        print("="*70)
        print("\nEste script irá remover a tabela: lancamentos_extrusao")
        print("Todos os dados serão PERMANENTEMENTE deletados!")
        print("\nA tabela foi substituída por: controle_consumo_extrusao")
        print("="*70)
        
        # Contar registros antes de remover
        try:
            result = db.session.execute(text("SELECT COUNT(*) FROM lancamentos_extrusao"))
            count = result.scalar()
            print(f"\nA tabela contém {count} registro(s)")
        except Exception as e:
            print(f"\nErro ao contar registros: {e}")
        
        print("\n" + "="*70)
        resposta = input("Deseja REALMENTE remover a tabela? (digite 'SIM' para confirmar): ")
        
        if resposta.upper() != 'SIM':
            print("\n✗ Operação cancelada!")
            return
        
        try:
            # Remover tabela
            print("\nRemovendo tabela lancamentos_extrusao...")
            db.session.execute(text("DROP TABLE IF EXISTS lancamentos_extrusao CASCADE"))
            db.session.commit()
            
            print("\n" + "="*70)
            print("✓ Tabela lancamentos_extrusao removida com sucesso!")
            print("="*70)
            print("\nSistema agora usa apenas: controle_consumo_extrusao")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n✗ Erro ao remover tabela: {e}")
            raise

if __name__ == '__main__':
    remover_tabela_lancamentos()
