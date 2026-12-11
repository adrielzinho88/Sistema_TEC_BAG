"""
Script de migração: Adicionar campo 'maquina' à tabela lancamentos_celula_corte

Execute este script caso já tenha criado a tabela sem o campo maquina.
Para novos projetos, use: create_celula_corte_tables.py

Data: 16/03/2026
"""

import os
import sys

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db

def executar_migracao():
    """Executa a migração para adicionar o campo maquina"""
    
    app = create_app()
    
    with app.app_context():
        print("=" * 70)
        print("MIGRAÇÃO: Adicionar campo 'maquina' à tabela lancamentos_celula_corte")
        print("=" * 70)
        print()
        
        try:
            # Ler o arquivo SQL
            sql_file = os.path.join(os.path.dirname(__file__), 'add_maquina_celula_corte.sql')
            
            if not os.path.exists(sql_file):
                print(f"❌ Arquivo não encontrado: {sql_file}")
                return False
            
            with open(sql_file, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # Remover comentários e comandos de SELECT (apenas para visualização)
            sql_commands = []
            for line in sql_content.split('\n'):
                line = line.strip()
                # Ignorar comentários e linhas vazias
                if not line or line.startswith('--'):
                    continue
                # Ignorar SELECTs de verificação
                if line.upper().startswith('SELECT') or line.upper().startswith('FROM'):
                    continue
                sql_commands.append(line)
            
            sql_to_execute = ' '.join(sql_commands)
            
            # Dividir comandos por ponto-e-vírgula
            commands = [cmd.strip() for cmd in sql_to_execute.split(';') if cmd.strip()]
            
            print("📝 Executando comandos SQL...")
            print()
            
            for i, command in enumerate(commands, 1):
                if command:
                    print(f"[{i}/{len(commands)}] Executando comando...")
                    db.session.execute(db.text(command))
            
            db.session.commit()
            
            print()
            print("=" * 70)
            print("✅ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
            print("=" * 70)
            print()
            print("Campo 'maquina' adicionado à tabela lancamentos_celula_corte")
            print("Índice criado para otimização de consultas")
            print()
            print("Próximos passos:")
            print("1. A interface em formato de grade já está disponível")
            print("2. Acesse: Menu RAFIBAG → Produção Célula Corte → Lançamentos")
            print("3. Use os filtros para selecionar uma data e visualizar a grade")
            print()
            print("Máquinas padrão disponíveis:")
            print("  - MAQ FLAP")
            print("  - MAQ 04")
            print("  - MAQ 02")
            print("  - CORPO")
            print()
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print()
            print("=" * 70)
            print("❌ ERRO AO EXECUTAR MIGRAÇÃO")
            print("=" * 70)
            print(f"Erro: {str(e)}")
            print()
            print("Possíveis causas:")
            print("1. Campo 'maquina' já existe na tabela")
            print("2. Tabela 'lancamentos_celula_corte' não existe")
            print("3. Problemas de permissão no banco de dados")
            print()
            print("Solução:")
            print("- Se a tabela não existe, use: python scripts/create_celula_corte_tables.py")
            print("- Se o campo já existe, ignore este erro (migração já foi executada)")
            print()
            return False


if __name__ == '__main__':
    executar_migracao()
