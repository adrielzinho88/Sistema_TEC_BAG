"""
Script para corrigir campos criado_em e atualizado_em NULL na tabela atas_polijuta e atas_supra.
Preenche com a data de hoje para registros que não possuem esses valores.
"""

import sys
import os
from datetime import datetime

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.ata import Ata, AtaSupra
from sqlalchemy import text

def fix_atas_timestamps():
    """Corrigir timestamps NULL nas tabelas de atas."""
    print("=" * 50)
    print("Corrigindo timestamps NULL nas tabelas de atas")
    print("=" * 50)
    
    app = create_app()
    
    with app.app_context():
        try:
            # Obter timestamp atual
            agora = datetime.now()
            
            # Corrigir atas_polijuta
            print("\n1. Verificando tabela atas_polijuta...")
            
            # Contar registros com problemas
            atas_polijuta_null = Ata.query.filter(
                (Ata.criado_em.is_(None)) | (Ata.atualizado_em.is_(None))
            ).count()
            
            if atas_polijuta_null > 0:
                print(f"   Encontrados {atas_polijuta_null} registros com timestamps NULL")
                
                # Atualizar registros
                atas = Ata.query.filter(
                    (Ata.criado_em.is_(None)) | (Ata.atualizado_em.is_(None))
                ).all()
                
                for ata in atas:
                    if ata.criado_em is None:
                        ata.criado_em = agora
                    if ata.atualizado_em is None:
                        ata.atualizado_em = agora
                
                db.session.commit()
                print(f"   ✓ {atas_polijuta_null} registros atualizados com sucesso!")
            else:
                print("   ✓ Nenhum registro com timestamps NULL encontrado")
            
            # Corrigir atas_supra
            print("\n2. Verificando tabela atas_supra...")
            
            # Contar registros com problemas
            atas_supra_null = AtaSupra.query.filter(
                (AtaSupra.criado_em.is_(None)) | (AtaSupra.atualizado_em.is_(None))
            ).count()
            
            if atas_supra_null > 0:
                print(f"   Encontrados {atas_supra_null} registros com timestamps NULL")
                
                # Atualizar registros
                atas = AtaSupra.query.filter(
                    (AtaSupra.criado_em.is_(None)) | (AtaSupra.atualizado_em.is_(None))
                ).all()
                
                for ata in atas:
                    if ata.criado_em is None:
                        ata.criado_em = agora
                    if ata.atualizado_em is None:
                        ata.atualizado_em = agora
                
                db.session.commit()
                print(f"   ✓ {atas_supra_null} registros atualizados com sucesso!")
            else:
                print("   ✓ Nenhum registro com timestamps NULL encontrado")
            
            print("\n" + "=" * 50)
            print("Correção concluída com sucesso!")
            print("=" * 50)
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro durante a correção: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

if __name__ == '__main__':
    fix_atas_timestamps()
