"""
Script para adicionar campo setor às máquinas de acabamento
"""
import sys
import os
from datetime import datetime

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from sqlalchemy import text

def adicionar_campo_setor():
    app = create_app()
    
    with app.app_context():
        print("=" * 80)
        print("ADICIONANDO CAMPO 'setor' À TABELA maquinas_acabamento")
        print("=" * 80)
        
        try:
            # Verificar se a coluna já existe
            check_query = text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'maquinas_acabamento' 
                AND column_name = 'setor'
            """)
            
            result = db.session.execute(check_query)
            existe = result.fetchone()
            
            if existe:
                print("✓ Campo 'setor' já existe na tabela maquinas_acabamento")
            else:
                print("Adicionando campo 'setor'...")
                
                # Adicionar coluna setor
                alter_query = text("""
                    ALTER TABLE maquinas_acabamento 
                    ADD COLUMN IF NOT EXISTS setor VARCHAR(100);
                """)
                db.session.execute(alter_query)
                db.session.commit()
                print("✓ Campo 'setor' adicionado com sucesso!")
            
            # Atualizar máquinas sem setor para ter valor padrão
            print("\nAtualizando máquinas sem setor...")
            update_query = text("""
                UPDATE maquinas_acabamento 
                SET setor = 'ACABAMENTO'
                WHERE setor IS NULL OR setor = '';
            """)
            result = db.session.execute(update_query)
            db.session.commit()
            print(f"✓ {result.rowcount} máquinas atualizadas com setor 'ACABAMENTO'")
            
            # Verificar resultado
            print("\n" + "=" * 80)
            print("MÁQUINAS DE ACABAMENTO APÓS MIGRAÇÃO")
            print("=" * 80)
            
            verify_query = text("""
                SELECT nome, setor, ativo
                FROM maquinas_acabamento
                WHERE ativo = true
                ORDER BY nome
                LIMIT 10;
            """)
            
            result = db.session.execute(verify_query)
            maquinas = result.fetchall()
            
            if maquinas:
                print(f"\nTotal de máquinas ativas: {len(maquinas)}")
                for maq in maquinas:
                    print(f"  - {maq[0]}: setor={maq[1]}, ativo={maq[2]}")
            else:
                print("Nenhuma máquina de acabamento ativa encontrada")
            
            print("\n" + "=" * 80)
            print("✓ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
            print("=" * 80)
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ ERRO: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        return True

if __name__ == '__main__':
    sucesso = adicionar_campo_setor()
    sys.exit(0 if sucesso else 1)
