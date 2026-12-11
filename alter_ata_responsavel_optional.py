"""
Script para tornar o campo responsavel opcional na tabela atas_polijuta.
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao path
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

# Carregar variáveis de ambiente do arquivo .env
from dotenv import load_dotenv
load_dotenv(root_dir / '.env')

from app import create_app
from app.models.user import db
from sqlalchemy import text

def alter_ata_responsavel():
    """Tornar o campo responsavel opcional."""
    print("=" * 70)
    print("Tornando o campo responsavel opcional na tabela atas_polijuta")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        try:
            # Alterar a coluna para permitir NULL
            print("\nAlterando coluna responsavel para permitir NULL...")
            db.session.execute(text("""
                ALTER TABLE atas_polijuta 
                ALTER COLUMN responsavel DROP NOT NULL;
            """))
            db.session.commit()
            print("✓ Coluna alterada com sucesso!")
            
            # Verificar a alteração
            print("\nVerificando a alteração...")
            result = db.session.execute(text("""
                SELECT 
                    column_name, 
                    data_type, 
                    is_nullable,
                    character_maximum_length
                FROM information_schema.columns
                WHERE table_name = 'atas_polijuta' 
                  AND column_name = 'responsavel';
            """))
            
            row = result.fetchone()
            if row:
                print(f"\nColuna: {row[0]}")
                print(f"Tipo: {row[1]}({row[3]})")
                print(f"Permite NULL: {row[2]}")
            
            print("\n" + "=" * 70)
            print("Alteração concluída com sucesso!")
            print("=" * 70)
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro durante a alteração: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

if __name__ == '__main__':
    alter_ata_responsavel()
