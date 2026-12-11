"""
Script para adicionar coluna observacoes à tabela paradas_maquina_polijuta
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

def add_observacoes_to_polijuta():
    app = create_app()
    
    with app.app_context():
        try:
            # Adicionar coluna observacoes à tabela paradas_maquina_polijuta
            print("Adicionando coluna 'observacoes' à tabela paradas_maquina_polijuta...")
            
            sql = """
            ALTER TABLE paradas_maquina_polijuta 
            ADD COLUMN IF NOT EXISTS observacoes TEXT;
            """
            
            db.session.execute(text(sql))
            db.session.commit()
            
            print("✅ Coluna 'observacoes' adicionada com sucesso!")
            
            # Adicionar comentário (opcional, se falhar não é crítico)
            try:
                comment_sql = """
                COMMENT ON COLUMN paradas_maquina_polijuta.observacoes 
                IS 'Observações e dados extras em formato JSON (tipo, peças, técnico)';
                """
                db.session.execute(text(comment_sql))
                db.session.commit()
                print("✅ Comentário adicionado com sucesso!")
            except Exception as e:
                print(f"⚠️ Aviso: Não foi possível adicionar comentário: {e}")
            
        except Exception as e:
            print(f"❌ Erro ao adicionar coluna: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    add_observacoes_to_polijuta()
