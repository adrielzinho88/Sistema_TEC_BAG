"""
Script para executar migração SQL diretamente no banco PostgreSQL
Não depende do create_app, usa conexão direta
"""
import os
import sys
from pathlib import Path
from sqlalchemy import create_engine, text

# Adicionar diretório raiz ao path para importar módulos
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

# Carregar variáveis de ambiente do arquivo .env
try:
    from dotenv import load_dotenv
    env_path = root_dir / '.env'
    load_dotenv(env_path)
    print(f"✓ Arquivo .env carregado: {env_path}")
except ImportError:
    print("⚠ python-dotenv não instalado, tentando usar variáveis de ambiente...")

# Obter URL do banco de dados
database_url = os.environ.get('DATABASE_URL')

if not database_url:
    print("❌ Erro: Variável DATABASE_URL não configurada")
    print("Configure a variável de ambiente DATABASE_URL antes de executar este script")
    exit(1)

# Converter JDBC URL para SQLAlchemy URL
if database_url.startswith('jdbc:'):
    database_url = database_url[len('jdbc:'):]
    print(f"✓ URL convertida de JDBC para formato SQLAlchemy")

# Garantir que usa postgresql:// ao invés de postgres://
database_url = database_url.replace('postgres://', 'postgresql://', 1)

print(f"Conectando ao banco de dados...")

try:
    # Criar engine de conexão
    engine = create_engine(database_url)
    
    # SQL commands
    sql_commands = [
        # Adicionar novos campos
        """
        ALTER TABLE atas_supra 
            ADD COLUMN IF NOT EXISTS extrusao_pe TEXT,
            ADD COLUMN IF NOT EXISTS corte_solda TEXT,
            ADD COLUMN IF NOT EXISTS corte_acessorios TEXT,
            ADD COLUMN IF NOT EXISTS carimbadeira TEXT,
            ADD COLUMN IF NOT EXISTS responsavel_producao_1 VARCHAR(100),
            ADD COLUMN IF NOT EXISTS responsavel_producao_2 VARCHAR(100),
            ADD COLUMN IF NOT EXISTS gerente_producao VARCHAR(100),
            ADD COLUMN IF NOT EXISTS responsavel_qualidade VARCHAR(100);
        """,
        
        # Migrar dados
        """
        UPDATE atas_supra 
        SET responsavel_producao_1 = responsavel 
        WHERE responsavel_producao_1 IS NULL 
        AND responsavel IS NOT NULL;
        """,
        
        # Remover colunas antigas
        """
        ALTER TABLE atas_supra 
            DROP COLUMN IF EXISTS impressao,
            DROP COLUMN IF EXISTS responsavel;
        """
    ]
    
    with engine.connect() as conn:
        print("✓ Conectado ao banco de dados")
        
        # Executar cada comando
        for i, sql in enumerate(sql_commands, 1):
            print(f"\nExecutando comando {i}...")
            conn.execute(text(sql))
            conn.commit()
            print(f"✓ Comando {i} executado com sucesso")
        
        # Verificar estrutura final
        print("\nVerificando estrutura da tabela atas_supra...")
        result = conn.execute(text("""
            SELECT column_name, data_type, character_maximum_length, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'atas_supra'
            ORDER BY ordinal_position;
        """))
        
        print("\nEstrutura da tabela atas_supra:")
        print("-" * 80)
        for row in result:
            length = f"({row.character_maximum_length})" if row.character_maximum_length else ""
            nullable = "NULL" if row.is_nullable == 'YES' else "NOT NULL"
            print(f"  {row.column_name:30} {row.data_type}{length:15} {nullable}")
        print("-" * 80)
    
    print("\n✅ Migração concluída com sucesso!")
    
except Exception as e:
    print(f"\n❌ Erro durante a migração: {e}")
    exit(1)
