"""
Script de migração para converter coluna meta_diaria de Numeric para String
Permite armazenar múltiplas metas separadas por vírgula (ex: "878,548")
"""

import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app
from app.models.user import db

def migrate_meta_diaria():
    """Converter coluna meta_diaria de Numeric para String"""
    app = create_app()
    
    with app.app_context():
        try:
            print("Iniciando migração da coluna meta_diaria...")
            
            # Para SQLite, precisamos:
            # 1. Criar uma coluna temporária
            # 2. Copiar dados convertidos
            # 3. Remover coluna antiga
            # 4. Renomear coluna temporária
            
            with db.engine.connect() as conn:
                # Verificar se a coluna já é string
                result = conn.execute(db.text("PRAGMA table_info(maquinas)"))
                columns = result.fetchall()
                
                meta_diaria_col = [col for col in columns if col[1] == 'meta_diaria']
                if meta_diaria_col:
                    current_type = meta_diaria_col[0][2]
                    print(f"Tipo atual da coluna meta_diaria: {current_type}")
                    
                    if 'VARCHAR' in current_type.upper() or 'TEXT' in current_type.upper():
                        print("Coluna meta_diaria já é do tipo String. Nenhuma migração necessária.")
                        return
                
                print("1. Adicionando coluna temporária meta_diaria_new...")
                conn.execute(db.text("ALTER TABLE maquinas ADD COLUMN meta_diaria_new VARCHAR(100)"))
                conn.commit()
                
                print("2. Copiando dados convertidos para a nova coluna...")
                conn.execute(db.text("""
                    UPDATE maquinas 
                    SET meta_diaria_new = CAST(meta_diaria AS TEXT)
                    WHERE meta_diaria IS NOT NULL
                """))
                conn.commit()
                
                print("3. Removendo coluna antiga...")
                # SQLite não suporta DROP COLUMN diretamente em versões antigas
                # Precisamos recriar a tabela
                
                # Obter estrutura atual da tabela
                result = conn.execute(db.text("PRAGMA table_info(maquinas)"))
                columns = result.fetchall()
                
                # Criar lista de colunas (exceto meta_diaria)
                columns_without_old = [col for col in columns if col[1] != 'meta_diaria']
                
                # Criar definição das colunas para a nova tabela
                column_defs = []
                for col in columns_without_old:
                    col_name = col[1]
                    col_type = col[2]
                    
                    # Ajustar nome da coluna temporária
                    if col_name == 'meta_diaria_new':
                        col_name = 'meta_diaria'
                        col_type = 'VARCHAR(100)'
                    
                    not_null = ' NOT NULL' if col[3] else ''
                    default = f" DEFAULT {col[4]}" if col[4] is not None else ''
                    pk = ' PRIMARY KEY' if col[5] else ''
                    
                    column_defs.append(f"{col_name} {col_type}{not_null}{default}{pk}")
                
                print("4. Recriando tabela com nova estrutura...")
                
                # Criar tabela temporária
                conn.execute(db.text(f"""
                    CREATE TABLE maquinas_new (
                        {', '.join(column_defs)}
                    )
                """))
                conn.commit()
                
                # Copiar dados
                old_cols = [col[1] for col in columns_without_old if col[1] != 'meta_diaria_new']
                old_cols_str = ', '.join(old_cols)
                new_cols = [col[1] if col[1] != 'meta_diaria_new' else 'meta_diaria' for col in columns_without_old]
                new_cols_str = ', '.join(new_cols)
                
                conn.execute(db.text(f"""
                    INSERT INTO maquinas_new ({new_cols_str})
                    SELECT {old_cols_str}, meta_diaria_new
                    FROM maquinas
                """))
                conn.commit()
                
                # Remover tabela antiga
                conn.execute(db.text("DROP TABLE maquinas"))
                conn.commit()
                
                # Renomear tabela nova
                conn.execute(db.text("ALTER TABLE maquinas_new RENAME TO maquinas"))
                conn.commit()
                
                print("✓ Migração concluída com sucesso!")
                print("\nA coluna meta_diaria agora é do tipo VARCHAR(100)")
                print("e pode armazenar múltiplas metas separadas por vírgula.")
                
        except Exception as e:
            print(f"✗ Erro durante a migração: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

if __name__ == '__main__':
    migrate_meta_diaria()
