"""
Script para criar a tabela preventivas_polijuta no banco de dados
"""
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Obter DATABASE_URL do ambiente
DATABASE_URL = os.getenv('DATABASE_URL')

if not DATABASE_URL:
    print(" DATABASE_URL não encontrada no .env")
    exit(1)

# Normalizar a URL (remover jdbc: e converter postgres:// para postgresql://)
if DATABASE_URL.startswith('jdbc:'):
    DATABASE_URL = DATABASE_URL[len('jdbc:'):]

DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

print(f" Conectando ao banco de dados...")

try:
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Criar tabela preventivas_polijuta
        print(" Criando tabela preventivas_polijuta...")
        
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS preventivas_polijuta (
                id SERIAL PRIMARY KEY,
                maquina_id INTEGER NOT NULL REFERENCES maquinas_tec_bag(id),
                funcionario_id INTEGER REFERENCES funcionarios_tec_bag(id),
                descricao TEXT,
                data_inicio TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                data_fim TIMESTAMP,
                duracao_minutos INTEGER,
                status VARCHAR(20) DEFAULT 'ativa',
                historico_status TEXT,
                usuario_criacao VARCHAR(100),
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
        
        # Criar índices para melhor performance
        print(" Criando índices...")
        
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_preventivas_maquina_id 
            ON preventivas_polijuta(maquina_id);
        """))
        
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_preventivas_status 
            ON preventivas_polijuta(status);
        """))
        
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_preventivas_data_inicio 
            ON preventivas_polijuta(data_inicio);
        """))
        
        conn.commit()
        
        print(" Tabela preventivas_polijuta criada com sucesso!")
        print(" Índices criados com sucesso!")
        
except Exception as e:
    print(f" Erro ao criar tabela: {str(e)}")
    exit(1)
