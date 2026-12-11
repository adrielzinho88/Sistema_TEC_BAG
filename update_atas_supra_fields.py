"""
Script para atualizar campos da tabela atas_supra
Adiciona novos campos e remove campos antigos
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from sqlalchemy import text

def update_atas_supra_fields():
    """Atualiza os campos da tabela atas_supra"""
    app = create_app()
    
    with app.app_context():
        try:
            print("Verificando tabela atas_supra...")
            
            # Verificar se a tabela existe
            result = db.session.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'atas_supra'
                );
            """))
            
            table_exists = result.scalar()
            
            if not table_exists:
                print("Tabela atas_supra não existe. Por favor, crie a tabela primeiro.")
                return
            
            print("Adicionando novos campos...")
            
            # Adicionar campo extrusao_pe
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS extrusao_pe TEXT;
                """))
                print("✓ Campo extrusao_pe adicionado")
            except Exception as e:
                print(f"Campo extrusao_pe já existe ou erro: {e}")
            
            # Adicionar campo corte_solda
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS corte_solda TEXT;
                """))
                print("✓ Campo corte_solda adicionado")
            except Exception as e:
                print(f"Campo corte_solda já existe ou erro: {e}")
            
            # Adicionar campo corte_acessorios
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS corte_acessorios TEXT;
                """))
                print("✓ Campo corte_acessorios adicionado")
            except Exception as e:
                print(f"Campo corte_acessorios já existe ou erro: {e}")
            
            # Adicionar campo carimbadeira
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS carimbadeira TEXT;
                """))
                print("✓ Campo carimbadeira adicionado")
            except Exception as e:
                print(f"Campo carimbadeira já existe ou erro: {e}")
            
            # Adicionar campo responsavel_producao_1
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS responsavel_producao_1 VARCHAR(100);
                """))
                print("✓ Campo responsavel_producao_1 adicionado")
            except Exception as e:
                print(f"Campo responsavel_producao_1 já existe ou erro: {e}")
            
            # Adicionar campo responsavel_producao_2
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS responsavel_producao_2 VARCHAR(100);
                """))
                print("✓ Campo responsavel_producao_2 adicionado")
            except Exception as e:
                print(f"Campo responsavel_producao_2 já existe ou erro: {e}")
            
            # Adicionar campo gerente_producao
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS gerente_producao VARCHAR(100);
                """))
                print("✓ Campo gerente_producao adicionado")
            except Exception as e:
                print(f"Campo gerente_producao já existe ou erro: {e}")
            
            # Adicionar campo responsavel_qualidade
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra 
                    ADD COLUMN IF NOT EXISTS responsavel_qualidade VARCHAR(100);
                """))
                print("✓ Campo responsavel_qualidade adicionado")
            except Exception as e:
                print(f"Campo responsavel_qualidade já existe ou erro: {e}")
            
            # Verificar se existem registros antes de remover colunas antigas
            result = db.session.execute(text("SELECT COUNT(*) FROM atas_supra;"))
            count = result.scalar()
            
            if count > 0:
                print(f"\nAtenção: Existem {count} registros na tabela.")
                
                # Migrar dados do campo 'responsavel' para 'responsavel_producao_1'
                try:
                    db.session.execute(text("""
                        UPDATE atas_supra 
                        SET responsavel_producao_1 = responsavel 
                        WHERE responsavel_producao_1 IS NULL 
                        AND responsavel IS NOT NULL;
                    """))
                    print("✓ Dados migrados de 'responsavel' para 'responsavel_producao_1'")
                except Exception as e:
                    print(f"Erro ao migrar dados: {e}")
            
            # Remover colunas antigas (impressao e responsavel)
            print("\nRemovendo campos antigos...")
            
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra DROP COLUMN IF EXISTS impressao;
                """))
                print("✓ Campo impressao removido")
            except Exception as e:
                print(f"Erro ao remover campo impressao: {e}")
            
            try:
                db.session.execute(text("""
                    ALTER TABLE atas_supra DROP COLUMN IF EXISTS responsavel;
                """))
                print("✓ Campo responsavel removido")
            except Exception as e:
                print(f"Erro ao remover campo responsavel: {e}")
            
            db.session.commit()
            print("\n✅ Migração concluída com sucesso!")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro durante a migração: {e}")
            raise

if __name__ == '__main__':
    update_atas_supra_fields()
