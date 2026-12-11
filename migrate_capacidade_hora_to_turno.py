"""
Script de migração: Renomear coluna capacidade_hora para capacidade_turno
e recalcular valores considerando turno de 8 horas ao invés de 1 hora
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.Tecelagem import Maquina

def migrate_capacidade():
    """Migrar capacidade_hora para capacidade_turno"""
    app = create_app('development')
    
    with app.app_context():
        try:
            # Verificar se a coluna antiga existe e a nova não existe
            from sqlalchemy import inspect, text
            inspector = inspect(db.engine)
            columns = [col['name'] for col in inspector.get_columns('maquinas')]
            
            print(f"Colunas atuais na tabela maquinas: {columns}")
            
            if 'capacidade_hora' in columns and 'capacidade_turno' not in columns:
                print("\nRenomeando coluna capacidade_hora para capacidade_turno...")
                
                # Renomear a coluna (sintaxe pode variar dependendo do banco)
                # Para SQLite:
                db.session.execute(text(
                    "ALTER TABLE maquinas RENAME COLUMN capacidade_hora TO capacidade_turno"
                ))
                
                print("Coluna renomeada com sucesso!")
                
                # Recalcular valores (multiplicar por 8 para converter de hora para turno de 8h)
                print("\nRecalculando valores de capacidade_hora para capacidade_turno...")
                maquinas = Maquina.query.all()
                
                for maquina in maquinas:
                    if maquina.capacidade_turno:
                        # Converter de capacidade/hora para capacidade/turno (8h)
                        # Como o valor está em kg/hora, multiplicar por 8 para ter kg/turno
                        old_value = float(maquina.capacidade_turno)
                        new_value = old_value * 8
                        maquina.capacidade_turno = new_value
                        print(f"  Máquina {maquina.nome}: {old_value:.2f} kg/h -> {new_value:.2f} kg/turno")
                
                db.session.commit()
                print("\nMigração concluída com sucesso!")
                
            elif 'capacidade_turno' in columns:
                print("Coluna capacidade_turno já existe. Migração não necessária.")
            else:
                print("AVISO: Coluna capacidade_hora não encontrada.")
                print("A coluna capacidade_turno será criada na próxima vez que o modelo for sincronizado.")
                
        except Exception as e:
            print(f"\nErro durante a migração: {e}")
            db.session.rollback()
            import traceback
            traceback.print_exc()
            return False
            
    return True

if __name__ == '__main__':
    print("=" * 60)
    print("Migração: capacidade_hora -> capacidade_turno")
    print("=" * 60)
    
    resultado = migrate_capacidade()
    
    if resultado:
        print("\n✓ Migração executada com sucesso!")
    else:
        print("\n✗ Migração falhou. Verifique os erros acima.")
        sys.exit(1)
