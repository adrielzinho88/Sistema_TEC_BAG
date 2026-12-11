"""
Script para adicionar coluna 'setor' na tabela maquinas_rafibag
Execução: python scripts/add_setor_maquinas_rafibag.py
"""

import sys
import os

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import create_engine, text
import os

def add_setor_column():
    DATABASE_URL = os.getenv('DATABASE_URL')
    
    if not DATABASE_URL:
        print("❌ ERRO: DATABASE_URL não está configurada!")
        print("Configure a variável de ambiente antes de executar este script.")
        sys.exit(1)
    
    # Ajustar URL se necessário
    if DATABASE_URL.startswith('jdbc:'):
        DATABASE_URL = DATABASE_URL[len('jdbc:'):]
    
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
    
    print(f"Conectando ao banco de dados...")
    engine = create_engine(DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # Verificar se a coluna já existe
            check_query = text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'maquinas_rafibag' 
                  AND column_name = 'setor'
            """)
            
            result = conn.execute(check_query).fetchone()
            
            if result:
                print("✓ Coluna 'setor' já existe na tabela maquinas_rafibag")
                return
            
            # Adicionar coluna setor
            print("Adicionando coluna 'setor' na tabela maquinas_rafibag...")
            
            alter_query = text("""
                ALTER TABLE maquinas_rafibag 
                ADD COLUMN setor VARCHAR(50);
            """)
            
            conn.execute(alter_query)
            conn.commit()
            
            print("✓ Coluna 'setor' adicionada com sucesso!")
            print("\nValores possíveis para setor:")
            print("  - 'Célula de Corte': para máquinas da célula de corte")
            print("  - 'Tecelagem': para teares")
            print("  - NULL: para máquinas sem setor definido")
            
    except Exception as e:
        print(f"✗ Erro ao adicionar coluna: {str(e)}")
        raise

if __name__ == '__main__':
    print("=" * 60)
    print("MIGRAÇÃO: Adicionar coluna 'setor' em maquinas_rafibag")
    print("=" * 60)
    add_setor_column()
    print("=" * 60)
    print("Migração concluída!")
    print("=" * 60)
