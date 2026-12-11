"""
Script direto para adicionar colunas de setor ao banco de dados
Usa a mesma conexão do servidor Flask que está rodando
"""
import sys
import os

# Adicionar o diretório pai ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Importar apenas após DATABASE_URL estar disponível
try:
    # Tentar carregar as variáveis de ambiente
    from dotenv import load_dotenv
    load_dotenv()
    
    # Verificar se DATABASE_URL existe
    if not os.environ.get('DATABASE_URL'):
        print("\n" + "="*70)
        print("⚠️  DATABASE_URL não encontrada!")
        print("="*70)
        print("\nO servidor Flask precisa estar configurado com DATABASE_URL.")
        print("\nVocê tem 2 opções:")
        print("\n1. Configure DATABASE_URL temporariamente neste terminal:")
        print("   $env:DATABASE_URL='postgresql://usuario:senha@host:porta/banco'")
        print("   Depois execute: python scripts\\add_setor_direct.py")
        print("\n2. Ou execute o SQL manualmente no pgAdmin/DBeaver:")
        print("   Abra: scripts\\EXECUTAR_MIGRACAO_SETOR.sql")
        print("="*70 + "\n")
        sys.exit(1)
    
    from app import create_app
    from app.models.user import db
    from sqlalchemy import text
    
    print("\n" + "="*70)
    print("EXECUTANDO MIGRAÇÃO: Adicionar colunas de setor")
    print("="*70 + "\n")
    
    app = create_app()
    
    with app.app_context():
        print(f"✓ Conectado ao banco de dados: {os.environ.get('DATABASE_URL')[:50]}...")
        
        # SQL para adicionar as colunas
        queries = [
            ("maquinas_tec_bag.setor", """
                ALTER TABLE maquinas_tec_bag 
                ADD COLUMN IF NOT EXISTS setor VARCHAR(100)
            """),
            ("paradas_maquina_rafibag.setor_id", """
                ALTER TABLE paradas_maquina_rafibag 
                ADD COLUMN IF NOT EXISTS setor_id VARCHAR(100)
            """),
            ("paradas_maquina_polijuta.setor_id", """
                ALTER TABLE paradas_maquina_polijuta 
                ADD COLUMN IF NOT EXISTS setor_id VARCHAR(100)
            """)
        ]
        
        print("Adicionando colunas...\n")
        
        for col_name, sql in queries:
            try:
                db.session.execute(text(sql))
                print(f"  ✓ {col_name}")
            except Exception as e:
                print(f"  ⚠ {col_name}: {str(e)[:50]}")
        
        # Commit
        db.session.commit()
        
        # Verificar
        print("\nVerificando colunas criadas...")
        verify_sql = """
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_name IN ('maquinas_tec_bag', 'paradas_maquina_rafibag', 'paradas_maquina_polijuta')
              AND column_name IN ('setor', 'setor_id')
            ORDER BY table_name, column_name
        """
        result = db.session.execute(text(verify_sql))
        
        print("\nColunas encontradas:")
        for row in result:
            print(f"  • {row[0]}.{row[1]} ({row[2]})")
        
        print("\n" + "="*70)
        print("✅ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
        print("="*70)
        print("\n⚠️  IMPORTANTE: Reinicie o servidor Flask para aplicar as mudanças!")
        print("   1. Pare o servidor (Ctrl+C)")
        print("   2. Inicie novamente")
        print("   3. Recarregue a página (F5)\n")

except ImportError as e:
    print(f"\n❌ Erro ao importar módulos: {e}")
    print("Certifique-se de estar no ambiente virtual (.venv) ativado.\n")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Erro durante a migração: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
