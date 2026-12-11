"""
Script para adicionar coluna producao_kg na tabela leituras_contador
e calcular valores existentes
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models.Tecelagem import LeituraContador
from sqlalchemy import text

def add_producao_kg_column():
    """Adiciona coluna producao_kg e calcula valores para registros existentes"""
    
    app = create_app()
    
    with app.app_context():
        try:
            print("\n" + "="*60)
            print("ADICIONANDO COLUNA producao_kg")
            print("="*60 + "\n")
            
            # Verificar se a coluna já existe
            inspector = db.inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('leituras_contador')]
            
            if 'producao_kg' in columns:
                print("✓ Coluna 'producao_kg' já existe na tabela")
            else:
                print("→ Adicionando coluna 'producao_kg'...")
                # Adicionar a coluna
                with db.engine.connect() as conn:
                    conn.execute(text(
                        'ALTER TABLE leituras_contador ADD COLUMN producao_kg NUMERIC(12, 3)'
                    ))
                    conn.commit()
                print("✓ Coluna adicionada com sucesso")
            
            # Calcular producao_kg para registros existentes que têm os dados necessários
            print("\n→ Calculando producao_kg para registros existentes...")
            
            leituras = LeituraContador.query.filter(
                LeituraContador.producao_metros.isnot(None),
                LeituraContador.largura.isnot(None),
                LeituraContador.gramatura.isnot(None)
            ).all()
            
            print(f"  Encontradas {len(leituras)} leituras com dados completos")
            
            count_updated = 0
            for leitura in leituras:
                # Calcular producao_kg
                leitura.calcular_producao_kg()
                count_updated += 1
                
                if count_updated % 100 == 0:
                    print(f"  Processadas {count_updated} leituras...")
            
            db.session.commit()
            
            print(f"\n✓ {count_updated} registros atualizados com sucesso!")
            
            # Estatísticas
            total_leituras = LeituraContador.query.count()
            leituras_com_kg = LeituraContador.query.filter(
                LeituraContador.producao_kg.isnot(None)
            ).count()
            
            print("\n" + "="*60)
            print("ESTATÍSTICAS")
            print("="*60)
            print(f"Total de leituras no banco: {total_leituras}")
            print(f"Leituras com producao_kg: {leituras_com_kg}")
            print(f"Leituras sem producao_kg: {total_leituras - leituras_com_kg}")
            print("="*60 + "\n")
            
            print("✓ Migração concluída com sucesso!\n")
            
        except Exception as e:
            print(f"\n✗ Erro durante a migração: {str(e)}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    add_producao_kg_column()
