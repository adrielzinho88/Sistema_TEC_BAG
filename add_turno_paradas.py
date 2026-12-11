"""
Script para adicionar coluna 'turno' na tabela paradas_maquina
"""
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from sqlalchemy import text

def add_turno_column():
    """Adiciona a coluna turno na tabela paradas_maquina"""
    app = create_app()
    
    with app.app_context():
        try:
            # Verificar se a coluna já existe
            result = db.session.execute(text("PRAGMA table_info(paradas_maquina)"))
            columns = [row[1] for row in result]
            
            if 'turno' in columns:
                print("✅ Coluna 'turno' já existe na tabela paradas_maquina")
                return
            
            print("📝 Adicionando coluna 'turno' na tabela paradas_maquina...")
            
            # Adicionar coluna turno
            db.session.execute(text("""
                ALTER TABLE paradas_maquina 
                ADD COLUMN turno VARCHAR(20)
            """))
            
            db.session.commit()
            print("✅ Coluna 'turno' adicionada com sucesso!")
            
        except Exception as e:
            print(f"❌ Erro ao adicionar coluna: {str(e)}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    print("=" * 60)
    print("MIGRAÇÃO: Adicionar campo 'turno' em paradas_maquina")
    print("=" * 60)
    add_turno_column()
    print("\n✅ Migração concluída!")
