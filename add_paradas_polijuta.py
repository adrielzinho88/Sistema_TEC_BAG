"""
Script para criar a tabela paradas_maquina_polijuta
Executar este script para adicionar a nova tabela ao banco de dados
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db

def criar_tabela_paradas_polijuta():
    """Criar tabela paradas_maquina_polijuta no banco de dados"""
    app = create_app()
    
    with app.app_context():
        # Ler o arquivo SQL
        script_path = os.path.join(os.path.dirname(__file__), 'add_paradas_polijuta_table.sql')
        
        with open(script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Executar o script SQL
        try:
            # Dividir por ponto e vírgula e executar cada comando
            commands = [cmd.strip() for cmd in sql_script.split(';') if cmd.strip() and not cmd.strip().startswith('--')]
            
            for command in commands:
                if command:
                    print(f"Executando: {command[:50]}...")
                    db.session.execute(db.text(command))
            
            db.session.commit()
            print("\n✅ Tabela paradas_maquina_polijuta criada com sucesso!")
            print("✅ Índices criados com sucesso!")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro ao criar tabela: {str(e)}")
            return False
        
        return True

if __name__ == '__main__':
    print("=" * 60)
    print("CRIAÇÃO DA TABELA PARADAS_MAQUINA_POLIJUTA")
    print("=" * 60)
    print()
    
    sucesso = criar_tabela_paradas_polijuta()
    
    if sucesso:
        print("\n" + "=" * 60)
        print("✅ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ MIGRAÇÃO FALHOU!")
        print("=" * 60)
        sys.exit(1)
