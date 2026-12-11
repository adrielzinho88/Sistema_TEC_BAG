"""
Script para adicionar coluna funcionario_nome na tabela preventivas_polijuta
"""
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Obter DATABASE_URL do ambiente
DATABASE_URL = os.getenv('DATABASE_URL')

if not DATABASE_URL:
    print("❌ DATABASE_URL não encontrada no .env")
    exit(1)

# Normalizar a URL (remover jdbc: e converter postgres:// para postgresql://)
if DATABASE_URL.startswith('jdbc:'):
    DATABASE_URL = DATABASE_URL[len('jdbc:'):]

DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

print(f"🔗 Conectando ao banco de dados...")

try:
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Adicionar coluna funcionario_nome
        print("📝 Adicionando coluna funcionario_nome...")
        
        conn.execute(text("""
            ALTER TABLE preventivas_polijuta 
            ADD COLUMN IF NOT EXISTS funcionario_nome VARCHAR(200);
        """))
        
        conn.commit()
        
        print("✅ Coluna funcionario_nome adicionada com sucesso!")
        
except Exception as e:
    print(f"❌ Erro ao adicionar coluna: {str(e)}")
    exit(1)
