"""
Script para adicionar o campo tipo_tecido na tabela leituras_contador
"""
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.models.user import db
from app.models.Tecelagem import LeituraContador, Maquina
from config.config import Config
from flask import Flask 

def add_tipo_tecido_column():
    """Adiciona a coluna tipo_tecido na tabela leituras_contador"""
    
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    
    with app.app_context():
        print("Adicionando coluna tipo_tecido na tabela leituras_contador...")
        
        try:
            # Para SQLite, precisamos verificar se a coluna já existe
            # Se não existir, adicionar
            from sqlalchemy import text
            
            # Verificar se a coluna já existe
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('leituras_contador')]
            
            if 'tipo_tecido' in columns:
                print("✓ A coluna tipo_tecido já existe na tabela!")
                return True
            
            # Adicionar coluna
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE leituras_contador ADD COLUMN tipo_tecido VARCHAR(50)'))
                conn.commit()
            
            print("✓ Coluna tipo_tecido adicionada com sucesso!")
            
            # Opcionalmente, preencher valores existentes baseado no tipo da máquina
            print("\nPreenchendo valores existentes baseado no tipo da máquina...")
            leituras = LeituraContador.query.all()
            count = 0
            
            for leitura in leituras:
                if not leitura.tipo_tecido and leitura.maquina:
                    # Inferir tipo de tecido baseado na máquina
                    tipo_maquina = leitura.maquina.tipo_maquina
                    if tipo_maquina:
                        leitura.tipo_tecido = tipo_maquina.upper()
                        count += 1
            
            if count > 0:
                db.session.commit()
                print(f"✓ {count} leituras atualizadas com o tipo de tecido da máquina.")
            else:
                print("✓ Nenhuma leitura precisou ser atualizada.")
            
            print("\n✓ Migração concluída com sucesso!")
            return True
            
        except Exception as e:
            print(f"✗ Erro durante a migração: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    add_tipo_tecido_column()
