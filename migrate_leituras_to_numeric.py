"""
Script para migrar campos de leitura_atual, producao_metros e meta_producao_metros
de String para Numeric, e leitura_anterior de Integer para Numeric
"""
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.models.user import db
from app.models.Tecelagem import LeituraContador
from config.config import Config
from flask import Flask

def migrate_leituras_to_numeric():
    """Migra os dados de leituras para o formato numérico correto"""
    
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    
    with app.app_context():
        print("Iniciando migração dos campos de leitura...")
        
        # Para SQLite, precisamos usar uma abordagem diferente
        # Vamos apenas atualizar os dados existentes para garantir que estão com ponto
        try:
            # Buscar todas as leituras
            leituras = LeituraContador.query.all()
            count = 0
            
            for leitura in leituras:
                # Converter leitura_atual (pode estar como string com vírgula)
                if isinstance(leitura.leitura_atual, str):
                    leitura.leitura_atual = float(leitura.leitura_atual.replace(',', '.'))
                    count += 1
                
                # Converter producao_metros
                if leitura.producao_metros and isinstance(leitura.producao_metros, str):
                    leitura.producao_metros = float(leitura.producao_metros.replace(',', '.'))
                
                # Converter meta_producao_metros
                if leitura.meta_producao_metros and isinstance(leitura.meta_producao_metros, str):
                    leitura.meta_producao_metros = float(leitura.meta_producao_metros.replace(',', '.'))
                
                # Converter leitura_anterior
                if leitura.leitura_anterior and isinstance(leitura.leitura_anterior, str):
                    leitura.leitura_anterior = float(leitura.leitura_anterior.replace(',', '.'))
            
            db.session.commit()
            print(f"✓ Migração concluída com sucesso!")
            print(f"✓ {count} leituras atualizadas.")
            print("Os campos agora estão no formato numérico correto (com ponto decimal).")
            
        except Exception as e:
            db.session.rollback()
            print(f"✗ Erro durante a migração: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        return True

if __name__ == '__main__':
    migrate_leituras_to_numeric()
