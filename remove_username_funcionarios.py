"""
Script para remover coluna username da tabela funcionarios
Executar: python scripts/remove_username_funcionarios.py
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    print("🔄 Removendo coluna 'username' da tabela funcionarios...")
    
    try:
        # Verificar se a coluna existe
        result = db.session.execute(text(
            "SELECT COUNT(*) FROM pragma_table_info('funcionarios') WHERE name='username'"
        ))
        column_exists = result.scalar() > 0
        
        if column_exists:
            print("✓ Coluna 'username' encontrada, removendo...")
            
            # SQLite não suporta DROP COLUMN diretamente em versões antigas
            # Precisamos criar uma nova tabela sem a coluna
            
            # 1. Criar tabela temporária sem username
            db.session.execute(text("""
                CREATE TABLE funcionarios_new (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome_completo VARCHAR(150) NOT NULL,
                    email VARCHAR(120) UNIQUE,
                    turno VARCHAR(50),
                    funcao VARCHAR(80),
                    ativo BOOLEAN DEFAULT 1,
                    criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
                    em_treinamento BOOLEAN DEFAULT 0,
                    data_inicio_treinamento DATETIME,
                    user_id INTEGER,
                    FOREIGN KEY(user_id) REFERENCES user(id)
                )
            """))
            
            # 2. Copiar dados (sem username)
            db.session.execute(text("""
                INSERT INTO funcionarios_new 
                (id, nome_completo, email, turno, funcao, ativo, criado_em, em_treinamento, data_inicio_treinamento, user_id)
                SELECT id, nome_completo, email, turno, funcao, ativo, criado_em, em_treinamento, data_inicio_treinamento, user_id
                FROM funcionarios
            """))
            
            # 3. Remover tabela antiga
            db.session.execute(text("DROP TABLE funcionarios"))
            
            # 4. Renomear nova tabela
            db.session.execute(text("ALTER TABLE funcionarios_new RENAME TO funcionarios"))
            
            db.session.commit()
            print("✅ Coluna 'username' removida com sucesso!")
        else:
            print("✓ Coluna 'username' já não existe na tabela funcionarios")
            
        print("✅ Migração concluída!")
        
    except Exception as e:
        print(f"❌ Erro durante a migração: {e}")
        db.session.rollback()
        raise
