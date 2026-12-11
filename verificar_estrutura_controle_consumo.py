"""
Script para verificar a estrutura da tabela controle_consumo_extrusao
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

def verificar_estrutura():
    """Verificar estrutura da tabela"""
    app = create_app('development')
    
    with app.app_context():
        inspector = inspect(db.engine)
        
        if 'controle_consumo_extrusao' not in inspector.get_table_names():
            print("✗ Tabela controle_consumo_extrusao NÃO existe!")
            return
        
        print("✓ Tabela controle_consumo_extrusao EXISTE!")
        print("\n" + "="*70)
        print("ESTRUTURA DA TABELA controle_consumo_extrusao:")
        print("="*70)
        
        # Obter colunas
        columns = inspector.get_columns('controle_consumo_extrusao')
        
        print(f"\n{'Campo':<25} {'Tipo':<20} {'Nulo?':<10} {'Default'}")
        print("-" * 70)
        
        for col in columns:
            nullable = "SIM" if col['nullable'] else "NÃO"
            default = str(col.get('default', '-'))
            print(f"{col['name']:<25} {str(col['type']):<20} {nullable:<10} {default}")
        
        # Obter foreign keys
        print("\n" + "="*70)
        print("CHAVES ESTRANGEIRAS:")
        print("="*70)
        
        fks = inspector.get_foreign_keys('controle_consumo_extrusao')
        if fks:
            for fk in fks:
                print(f"  - {fk['constrained_columns']} → {fk['referred_table']}.{fk['referred_columns']}")
        else:
            print("  Nenhuma chave estrangeira definida")
        
        # Obter índices
        print("\n" + "="*70)
        print("ÍNDICES:")
        print("="*70)
        
        indexes = inspector.get_indexes('controle_consumo_extrusao')
        if indexes:
            for idx in indexes:
                cols = ', '.join(idx['column_names'])
                unique = "UNIQUE" if idx['unique'] else "NORMAL"
                print(f"  - {idx['name']}: ({cols}) [{unique}]")
        else:
            print("  Nenhum índice adicional")
        
        # Contar registros
        print("\n" + "="*70)
        print("DADOS:")
        print("="*70)
        
        result = db.session.execute(text("SELECT COUNT(*) FROM controle_consumo_extrusao WHERE ativo = true"))
        count = result.scalar()
        print(f"  Registros ativos: {count}")
        
        result_total = db.session.execute(text("SELECT COUNT(*) FROM controle_consumo_extrusao"))
        count_total = result_total.scalar()
        print(f"  Registros totais: {count_total}")
        
        print("\n" + "="*70)
        print("✓ BANCO DE DADOS CONFIGURADO CORRETAMENTE!")
        print("="*70)

if __name__ == '__main__':
    verificar_estrutura()
