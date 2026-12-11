"""
Script para adicionar coluna tipos_suportados à tabela maquinas
Este script migra dados existentes do campo tipo_maquina para o novo campo tipos_suportados
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.Tecelagem import Maquina
from sqlalchemy import text

app = create_app()

def add_tipos_suportados_column():
    """Adiciona a coluna tipos_suportados na tabela maquinas"""
    
    with app.app_context():
        try:
            # Verificar se a coluna já existe
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('maquinas')]
            
            if 'tipos_suportados' in columns:
                print("✓ Coluna tipos_suportados já existe!")
                return
            
            # Adicionar coluna
            with db.engine.connect() as conn:
                # Adicionar coluna STRING(200) nullable
                conn.execute(text('ALTER TABLE maquinas ADD COLUMN tipos_suportados VARCHAR(200) NULL'))
                conn.commit()
            
            print("✓ Coluna tipos_suportados adicionada com sucesso!")
            
            # Opcionalmente, preencher valores existentes baseado no tipo_maquina
            print("\nPreenchendo valores existentes baseado em tipo_maquina...")
            maquinas = Maquina.query.all()
            count = 0
            
            for maquina in maquinas:
                if not maquina.tipos_suportados and maquina.tipo_maquina:
                    # Copiar tipo_maquina para tipos_suportados
                    maquina.tipos_suportados = maquina.tipo_maquina
                    count += 1
            
            if count > 0:
                db.session.commit()
                print(f"✓ {count} máquinas atualizadas com tipos_suportados.")
            else:
                print("ℹ Nenhuma máquina para atualizar (já possuem tipos_suportados ou tipo_maquina vazio)")
            
            print("\n✓ Migração concluída com sucesso!")
            
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro ao adicionar coluna: {str(e)}")
            raise

if __name__ == '__main__':
    add_tipos_suportados_column()
