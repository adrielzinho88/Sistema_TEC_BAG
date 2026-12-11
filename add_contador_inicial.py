"""
Script de migração para adicionar o campo contador_inicial na tabela de máquinas

IMPORTANTE: O contador_inicial é o valor ACUMULATIVO do contador físico da máquina
no momento em que ela é cadastrada no sistema. Cada máquina tem seu próprio contador
que NÃO reseta, apenas aumenta continuamente com a produção.

Executar: python -m scripts.add_contador_inicial
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config.config import Config
from sqlalchemy import create_engine, text
from app.models.user import db

def adicionar_contador_inicial():
    """Adiciona a coluna contador_inicial na tabela maquinas"""
    
    print("=" * 60)
    print("MIGRAÇÃO: Adicionar campo contador_inicial")
    print("=" * 60)
    
    # Criar engine do SQLAlchemy
    engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)
    
    try:
        with engine.connect() as conn:
            # Verificar se a coluna já existe
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'maquinas' 
                AND column_name = 'contador_inicial'
            """))
            
            if result.fetchone():
                print("✓ Coluna 'contador_inicial' já existe na tabela 'maquinas'")
            else:
                print("Adicionando coluna 'contador_inicial'...")
                
                # Adicionar coluna contador_inicial
                conn.execute(text("""
                    ALTER TABLE maquinas 
                    ADD COLUMN contador_inicial NUMERIC(12, 3) DEFAULT 0.0
                """))
                
                conn.commit()
                print("✓ Coluna 'contador_inicial' adicionada com sucesso!")
                
            print("\n" + "=" * 60)
            print("MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
            print("=" * 60)
            print("\nO campo contador_inicial foi adicionado à tabela de máquinas.")
            print("\nIMPORTANTE:")
            print("• O contador é ACUMULATIVO e específico de cada máquina")
            print("• NÃO reseta a cada turno, apenas aumenta continuamente")
            print("• Cadastre o valor atual do contador físico de cada máquina")
            print("• Este valor será usado como base para calcular a primeira produção")
            
    except Exception as e:
        print(f"\n❌ Erro durante a migração: {str(e)}")
        print("\nDetalhes técnicos:")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    print("\nIniciando migração do banco de dados...\n")
    
    if adicionar_contador_inicial():
        print("\n✓ Processo finalizado com sucesso!")
    else:
        print("\n❌ Processo finalizado com erros!")
        sys.exit(1)
