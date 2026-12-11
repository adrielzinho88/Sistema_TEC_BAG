"""
Script para adicionar campos de operadores adicionais na tabela lancamentos_celula_corte
Permite que as máquinas IMP 01, IMP 02 e MAQ 01 tenham até 3 operadores
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db

def adicionar_operadores_adicionais():
    """Adicionar campos de operadores adicionais"""
    app = create_app()
    
    with app.app_context():
        print("🔧 Adicionando campos de operadores adicionais...")
        
        try:
            # Verificar se a tabela existe
            result = db.session.execute(db.text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'lancamentos_celula_corte'
                );
            """))
            tabela_existe = result.scalar()
            
            if not tabela_existe:
                print("❌ Tabela lancamentos_celula_corte não encontrada!")
                print("   Execute primeiro os scripts de criação da tabela.")
                return
            
            print("✅ Tabela lancamentos_celula_corte encontrada")
            
            # SQL para adicionar as colunas (usa IF NOT EXISTS para segurança)
            sql_commands = [
                "ALTER TABLE lancamentos_celula_corte ADD COLUMN IF NOT EXISTS funcionario2_id INTEGER;",
                "ALTER TABLE lancamentos_celula_corte ADD COLUMN IF NOT EXISTS funcionario2_nome VARCHAR(100);",
                "ALTER TABLE lancamentos_celula_corte ADD COLUMN IF NOT EXISTS funcionario3_id INTEGER;",
                "ALTER TABLE lancamentos_celula_corte ADD COLUMN IF NOT EXISTS funcionario3_nome VARCHAR(100);"
            ]
            
            for i, sql in enumerate(sql_commands, 1):
                db.session.execute(db.text(sql))
                print(f"  ✅ Comando {i}/4 executado: {sql.split('ADD COLUMN')[1].split(';')[0].strip()}")
            
            # Tentar adicionar foreign keys (pode falhar se já existirem)
            fk_commands = [
                """
                DO $$ 
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.table_constraints 
                        WHERE constraint_name = 'fk_funcionario2'
                    ) THEN
                        ALTER TABLE lancamentos_celula_corte 
                        ADD CONSTRAINT fk_funcionario2 
                        FOREIGN KEY (funcionario2_id) 
                        REFERENCES funcionarios_rafibag(id)
                        ON DELETE SET NULL;
                    END IF;
                END $$;
                """,
                """
                DO $$ 
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.table_constraints 
                        WHERE constraint_name = 'fk_funcionario3'
                    ) THEN
                        ALTER TABLE lancamentos_celula_corte 
                        ADD CONSTRAINT fk_funcionario3 
                        FOREIGN KEY (funcionario3_id) 
                        REFERENCES funcionarios_rafibag(id)
                        ON DELETE SET NULL;
                    END IF;
                END $$;
                """
            ]
            
            for i, sql in enumerate(fk_commands, 1):
                db.session.execute(db.text(sql))
                print(f"  ✅ Foreign key {i}/2 adicionada")
            
            db.session.commit()
            print("\n✅ Migration executada com sucesso!")
            print("\n📋 Campos adicionados:")
            print("   - funcionario2_id (INTEGER)")
            print("   - funcionario2_nome (VARCHAR(100))")
            print("   - funcionario3_id (INTEGER)")
            print("   - funcionario3_nome (VARCHAR(100))")
            print("\n💡 Reinicie o servidor Flask para aplicar as alterações!")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro ao adicionar campos: {e}")
            import traceback
            traceback.print_exc()
            raise

if __name__ == '__main__':
    adicionar_operadores_adicionais()
