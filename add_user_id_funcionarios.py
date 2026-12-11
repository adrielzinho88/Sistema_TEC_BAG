"""
Script para adicionar coluna user_id na tabela funcionarios
Permite relação OPCIONAL entre Funcionario e User

Casos de uso:
1. Funcionário sem usuário: Operador de máquina que não precisa fazer login
2. Usuário sem funcionário: Administrador ou supervisor externo
3. Funcionário com usuário: Supervisor que opera máquinas e precisa de login
"""

import sys
import os
import sqlite3

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def add_user_id_column():
    try:
        # Usar o banco de dados correto
        db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'TEC_BAG.db'))
        
        if not os.path.exists(db_path):
            print(f'✗ Banco de dados não encontrado: {db_path}')
            return
        
        print(f'Conectando ao banco: {db_path}')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Verificar se a coluna já existe
        cursor.execute("PRAGMA table_info(funcionarios)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'user_id' in columns:
            print('✓ Coluna user_id já existe na tabela funcionarios')
            conn.close()
            return
        
        print('Adicionando coluna user_id na tabela funcionarios...')
        
        # Adicionar coluna user_id (nullable=True - relação opcional)
        cursor.execute('''
            ALTER TABLE funcionarios 
            ADD COLUMN user_id INTEGER
        ''')
        
        conn.commit()
        
        print('✓ Coluna user_id adicionada com sucesso!')
        print('\nObservações importantes:')
        print('- A coluna user_id é NULLABLE (opcional)')
        print('- Funcionários podem existir sem usuário de login')
        print('- Usuários podem existir sem estar vinculados a funcionários')
        print('- Para vincular: UPDATE funcionarios SET user_id = X WHERE id = Y')
        
        # Verificar
        cursor.execute("PRAGMA table_info(funcionarios)")
        print('\nColunas da tabela funcionarios:')
        for col in cursor.fetchall():
            nullable = 'NULL' if not col[3] else 'NOT NULL'
            print(f'  - {col[1]} ({col[2]}) {nullable}')
        
        conn.close()
        print('\n✓ Migração concluída! Reinicie o servidor Flask.')
        
    except Exception as e:
        print(f'✗ Erro ao adicionar coluna: {e}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    add_user_id_column()
