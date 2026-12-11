"""
Script para criar as tabelas do módulo de Produção Célula Corte (RAFIBAG)

Este script cria:
- Tabela lancamentos_celula_corte
- Índices para otimização

Nota: A tabela funcionarios_rafibag já existe no sistema

Uso:
    python scripts/create_celula_corte_tables.py
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from sqlalchemy import text

def create_tables():
    """Cria as tabelas do módulo de Produção Célula Corte"""
    app = create_app()
    
    with app.app_context():
        try:
            # Ler o arquivo SQL
            script_dir = os.path.dirname(__file__)
            sql_file = os.path.join(script_dir, 'create_celula_corte_tables.sql')
            
            with open(sql_file, 'r', encoding='utf-8') as f:
                sql_script = f.read()
            
            # Executar cada comando SQL separadamente
            commands = [cmd.strip() for cmd in sql_script.split(';') if cmd.strip()]
            
            for command in commands:
                if command:
                    print(f'Executando: {command[:100]}...')
                    db.session.execute(text(command))
            
            db.session.commit()
            print('\n✅ Tabelas criadas com sucesso!')
            print('\nTabela criada:')
            print('  - lancamentos_celula_corte')
            print('\nÍndices criados para otimização de consultas')
            print('\nNota: A tabela funcionarios_rafibag já existe no sistema.')
            print('      Para cadastrar funcionários, use a interface web em:')
            print('      Menu > RAFIBAG > Recursos > Funcionários')
            
        except Exception as e:
            print(f'\n❌ Erro ao criar tabelas: {str(e)}')
            db.session.rollback()
            sys.exit(1)

if __name__ == '__main__':
    print('=' * 60)
    print('CRIAÇÃO DE TABELAS - PRODUÇÃO CÉLULA CORTE (RAFIBAG)')
    print('=' * 60)
    print()
    
    resposta = input('Deseja criar as tabelas? (s/n): ')
    if resposta.lower() == 's':
        create_tables()
    else:
        print('Operação cancelada.')
