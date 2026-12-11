"""
Script para criar tabela de configurações de preventivas
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Carregar variáveis de ambiente do arquivo .env
from pathlib import Path
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from app import create_app
from app.models.user import db
from sqlalchemy import text

def criar_tabela_configuracoes():
    app = create_app()
    
    with app.app_context():
        try:
            sql = """
            -- Criar tabela de configurações de preventivas
            CREATE TABLE IF NOT EXISTS configuracoes_preventivas (
                id SERIAL PRIMARY KEY,
                setor VARCHAR(50) NOT NULL UNIQUE,
                preventivas_ativas BOOLEAN DEFAULT TRUE,
                data_alteracao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                usuario_alteracao VARCHAR(100),
                CONSTRAINT chk_setor CHECK (setor IN ('POLIJUTA', 'RAFIBAG', 'TECELAGEM', 'SUPRA'))
            );
            
            -- Inserir configuração padrão para POLIJUTA
            INSERT INTO configuracoes_preventivas (setor, preventivas_ativas)
            VALUES ('POLIJUTA', TRUE)
            ON CONFLICT (setor) DO NOTHING;
            
            -- Inserir configuração padrão para RAFIBAG
            INSERT INTO configuracoes_preventivas (setor, preventivas_ativas)
            VALUES ('RAFIBAG', TRUE)
            ON CONFLICT (setor) DO NOTHING;
            
            -- Criar índice
            CREATE INDEX IF NOT EXISTS idx_configuracoes_preventivas_setor 
            ON configuracoes_preventivas(setor);
            
            -- Adicionar comentário
            COMMENT ON TABLE configuracoes_preventivas IS 'Configurações de ativação/desativação de manutenções preventivas por setor';
            """
            
            db.session.execute(text(sql))
            db.session.commit()
            
            print("✅ Tabela configuracoes_preventivas criada com sucesso!")
            print("✅ Configurações padrão inseridas!")
            
        except Exception as e:
            print(f"❌ Erro ao criar tabela: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    criar_tabela_configuracoes()
