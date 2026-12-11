"""
Script para criar a tabela de controle de consumo por máquina - Extrusão
"""
import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao path
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

# Carregar variáveis de ambiente do .env
from dotenv import load_dotenv
env_path = BASE_DIR / '.env'
load_dotenv(dotenv_path=env_path)

from app import create_app
from app.models.user import db
from sqlalchemy import inspect

def verificar_tabela_existe():
    """Verifica se a tabela já existe"""
    inspector = inspect(db.engine)
    return 'controle_consumo_extrusao' in inspector.get_table_names()

def criar_tabela():
    """Cria a tabela de controle de consumo"""
    app = create_app('development')
    
    with app.app_context():
        print("Verificando tabela controle_consumo_extrusao...")
        
        if verificar_tabela_existe():
            print("✓ Tabela controle_consumo_extrusao já existe!")
            return
        
        print("Criando tabela controle_consumo_extrusao...")
        
        try:
            # Importar o modelo para garantir que está registrado
            from app.models.extrusao import ControleConsumoExtrusao
            
            # Criar tabela
            db.create_all()
            
            print("✓ Tabela controle_consumo_extrusao criada com sucesso!")
            print("\nEstrutura da tabela:")
            print("  - id (INTEGER, PRIMARY KEY)")
            print("  - maquina_id (INTEGER, FOREIGN KEY)")
            print("  - material_id (INTEGER, FOREIGN KEY)")
            print("  - data (DATE)")
            print("  - turno (VARCHAR(50))")
            print("  - responsavel (VARCHAR(100))")
            print("  - turno_anterior (NUMERIC(10,2))")
            print("  - entrada_turno (NUMERIC(10,2))")
            print("  - total (NUMERIC(10,2))")
            print("  - consumo (NUMERIC(10,2))")
            print("  - calculo_material (NUMERIC(10,2))")
            print("  - saldo (NUMERIC(10,2))")
            print("  - observacoes (TEXT)")
            print("  - ativo (BOOLEAN)")
            print("  - criado_em (DATETIME)")
            print("  - atualizado_em (DATETIME)")
            
        except Exception as e:
            print(f"✗ Erro ao criar tabela: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    criar_tabela()
