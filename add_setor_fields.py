"""
Script para adicionar campos de setor às tabelas de máquinas e paradas
"""
import sys
import os

# Verificar se DATABASE_URL está configurada
if not os.environ.get('DATABASE_URL'):
    print("=" * 70)
    print("ERRO: DATABASE_URL não configurada")
    print("=" * 70)
    print()
    print("Este script requer que a variável de ambiente DATABASE_URL esteja")
    print("configurada com a string de conexão do PostgreSQL.")
    print()
    print("Configure antes de executar:")
    print()
    print("  $env:DATABASE_URL='postgresql://usuario:senha@localhost:5432/nome_db'")
    print()
    print("Substitua 'usuario', 'senha', 'localhost:5432' e 'nome_db'")
    print("pelos valores corretos do seu banco de dados PostgreSQL.")
    print()
    print("Depois execute novamente:")
    print("  python scripts/add_setor_fields.py")
    print()
    sys.exit(1)

# Adicionar o diretório pai ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from sqlalchemy import text

def add_setor_fields():
    """Adiciona campos de setor às tabelas necessárias"""
    app = create_app()
    
    with app.app_context():
        try:
            print("Conectando ao banco de dados PostgreSQL...")
            
            # Adicionar campo setor à tabela de máquinas
            print("\nAdicionando campo 'setor' à tabela 'maquinas_tec_bag'...")
            try:
                db.session.execute(text("""
                    ALTER TABLE maquinas_tec_bag 
                    ADD COLUMN IF NOT EXISTS setor VARCHAR(100)
                """))
                print("✓ Campo 'setor' adicionado/verificado na tabela 'maquinas_tec_bag'")
            except Exception as e:
                print(f"⚠ Aviso ao adicionar campo 'setor': {e}")
            
            # Adicionar campo setor_id à tabela paradas_maquina_rafibag
            print("\nAdicionando campo 'setor_id' à tabela 'paradas_maquina_rafibag'...")
            try:
                db.session.execute(text("""
                    ALTER TABLE paradas_maquina_rafibag 
                    ADD COLUMN IF NOT EXISTS setor_id VARCHAR(100)
                """))
                print("✓ Campo 'setor_id' adicionado/verificado na tabela 'paradas_maquina_rafibag'")
            except Exception as e:
                print(f"⚠ Aviso ao adicionar campo 'setor_id': {e}")
            
            # Adicionar campo setor_id à tabela paradas_maquina_polijuta
            print("\nAdicionando campo 'setor_id' à tabela 'paradas_maquina_polijuta'...")
            try:
                db.session.execute(text("""
                    ALTER TABLE paradas_maquina_polijuta 
                    ADD COLUMN IF NOT EXISTS setor_id VARCHAR(100)
                """))
                print("✓ Campo 'setor_id' adicionado/verificado na tabela 'paradas_maquina_polijuta'")
            except Exception as e:
                print(f"⚠ Aviso ao adicionar campo 'setor_id': {e}")
            
            # Commit das alterações
            db.session.commit()
            print("\n✓ Migração concluída com sucesso!")
            print("\nPróximos passos:")
            print("1. Atualizar as máquinas existentes definindo o setor de cada uma")
            print("2. As paradas futuras já poderão ter o setor associado")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n✗ Erro ao executar migração: {e}")
            raise

if __name__ == '__main__':
    print("=" * 60)
    print("MIGRAÇÃO: Adicionar campos de setor")
    print("=" * 60)
    print()
    
    resposta = input("Deseja executar a migração? (s/n): ")
    if resposta.lower() == 's':
        add_setor_fields()
    else:
        print("Migração cancelada.")
