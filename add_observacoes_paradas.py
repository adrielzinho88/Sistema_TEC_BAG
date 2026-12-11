"""
Script para adicionar coluna observacoes às tabelas de paradas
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

def add_observacoes_column():
    app = create_app()
    
    with app.app_context():
        try:
            # Ler o arquivo SQL
            sql_file = os.path.join(os.path.dirname(__file__), 'add_observacoes_paradas.sql')
            with open(sql_file, 'r', encoding='utf-8') as f:
                sql_commands = f.read()
            
            # Executar os comandos SQL
            for command in sql_commands.split(';'):
                command = command.strip()
                if command and not command.startswith('--'):
                    db.session.execute(text(command))
            
            db.session.commit()
            print("✅ Coluna 'observacoes' adicionada com sucesso às tabelas de paradas!")
            
        except Exception as e:
            print(f"❌ Erro ao adicionar coluna: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    add_observacoes_column()
