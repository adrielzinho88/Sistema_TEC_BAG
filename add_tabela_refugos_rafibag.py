"""
Script para criar tabela refugos_rafibag no banco de dados PostgreSQL
Este script cria a tabela para registrar refugos no sistema RAFIBAG
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Carregar variáveis de ambiente do arquivo .env
from dotenv import load_dotenv
PROJECT_ROOT = Path(__file__).parent.parent
env_path = PROJECT_ROOT / '.env'
load_dotenv(dotenv_path=env_path)

print(f"Carregando configurações de: {env_path}")
print(f"DATABASE_URL configurado: {'Sim' if os.environ.get('DATABASE_URL') else 'Não'}")
print()

from app import create_app
from app.models.user import db
from app.models.celula_corte import RefugoRafibag
from app.models.Tecelagem import MaquinaRafibag
from app.models.funcionario import FuncionarioRafibag

def criar_tabela_refugos_rafibag():
    """Criar tabela refugos_rafibag no banco de dados"""
    app = create_app()
    
    with app.app_context():
        try:
            print("=" * 80)
            print("CRIAÇÃO DA TABELA refugos_rafibag")
            print("=" * 80)
            print()
            
            # Verificar se tabelas relacionadas existem
            print("Verificando tabelas relacionadas...")
            
            # Verificar se maquinas_rafibag existe
            maquinas_count = MaquinaRafibag.query.count()
            print(f"✓ Tabela maquinas_rafibag: {maquinas_count} registros")
            
            # Verificar se funcionarios_rafibag existe
            funcionarios_count = FuncionarioRafibag.query.count()
            print(f"✓ Tabela funcionarios_rafibag: {funcionarios_count} registros")
            
            print()
            print("Criando tabela refugos_rafibag...")
            
            # Criar a tabela
            db.create_all()
            
            # Verificar se foi criada
            refugos_count = RefugoRafibag.query.count()
            print(f"✓ Tabela refugos_rafibag criada com sucesso!")
            print(f"  Registros atuais: {refugos_count}")
            
            print()
            print("=" * 80)
            print("ESTRUTURA DA TABELA refugos_rafibag")
            print("=" * 80)
            print()
            print("Campos:")
            print("  - id (INTEGER, PRIMARY KEY)")
            print("  - maquina_id (INTEGER, FK -> maquinas_rafibag.id) *obrigatório")
            print("  - funcionario_id (INTEGER, FK -> funcionarios_rafibag.id)")
            print("  - data_refugo (DATE) *obrigatório")
            print("  - hora_refugo (VARCHAR(5))")
            print("  - turno (VARCHAR(20))")
            print("  - tipo_produto (VARCHAR(100))")
            print("  - tipo_defeito (VARCHAR(100)) *obrigatório")
            print("  - quantidade_metros (NUMERIC(10,2))")
            print("  - peso_kg (NUMERIC(10,2))")
            print("  - quantidade_unidades (NUMERIC(10,2))")
            print("  - gravidade (VARCHAR(20)) [BAIXA, MEDIA, ALTA, CRITICA]")
            print("  - descricao (TEXT)")
            print("  - causa_raiz (TEXT)")
            print("  - acao_corretiva (TEXT)")
            print("  - acao_preventiva (TEXT)")
            print("  - lote (VARCHAR(50))")
            print("  - responsavel_analise (VARCHAR(100))")
            print("  - data_registro (TIMESTAMP)")
            print("  - usuario_registro (VARCHAR(100))")
            print("  - ativo (BOOLEAN)")
            print()
            print("=" * 80)
            print("MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
            print("=" * 80)
            print()
            print("Próximos passos:")
            print("1. Verificar se a tabela foi criada corretamente no banco de dados")
            print("2. Registrar as rotas no arquivo app/__init__.py")
            print("3. Adicionar controle de acesso para a página 'refugos_rafibag'")
            print("4. Testar o módulo através da interface web")
            print()
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar tabela: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    sucesso = criar_tabela_refugos_rafibag()
    sys.exit(0 if sucesso else 1)
