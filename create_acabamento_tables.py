"""
Script para criar tabelas do módulo de Acabamento
- maquinas_acabamento: Máquinas do setor de acabamento
- funcionarios_acabamento: Funcionários do setor de acabamento  
- lancamentos_acabamento: Lançamentos de produção do acabamento
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.acabamento import MaquinaAcabamento, FuncionarioAcabamento, LancamentoAcabamento

def create_acabamento_tables():
    """Criar tabelas do módulo de acabamento"""
    app = create_app()
    
    with app.app_context():
        try:
            # Criar as tabelas
            print("Criando tabelas do módulo de Acabamento...")
            
            # Criar tabela de máquinas de acabamento
            MaquinaAcabamento.__table__.create(db.engine, checkfirst=True)
            print("✓ Tabela 'maquinas_acabamento' criada com sucesso")
            
            # Criar tabela de funcionários de acabamento
            FuncionarioAcabamento.__table__.create(db.engine, checkfirst=True)
            print("✓ Tabela 'funcionarios_acabamento' criada com sucesso")
            
            # Criar tabela de lançamentos de acabamento
            LancamentoAcabamento.__table__.create(db.engine, checkfirst=True)
            print("✓ Tabela 'lancamentos_acabamento' criada com sucesso")
            
            db.session.commit()
            print("\n✅ Todas as tabelas do módulo Acabamento foram criadas com sucesso!")
            
            # Verificar se as tabelas foram criadas
            inspector = db.inspect(db.engine)
            tabelas = inspector.get_table_names()
            
            print("\n📋 Tabelas existentes no banco:")
            for tabela in sorted(tabelas):
                if 'acabamento' in tabela.lower():
                    print(f"  - {tabela}")
            
        except Exception as e:
            print(f"\n❌ Erro ao criar tabelas: {e}")
            db.session.rollback()
            import traceback
            traceback.print_exc()
            return False
    
    return True


def seed_exemplo_dados():
    """Inserir dados de exemplo (opcional)"""
    app = create_app()
    
    with app.app_context():
        try:
            print("\n\n--- Inserindo dados de exemplo ---")
            
            # Verificar se já existem dados
            if MaquinaAcabamento.query.first():
                print("⚠ Já existem máquinas cadastradas. Pulando inserção de dados de exemplo.")
                return
            
            # Criar máquinas de exemplo
            maquinas_exemplo = [
                MaquinaAcabamento(
                    codigo='ACAB-001',
                    nome='Cortadeira Automática 1',
                    tipo='Cortadeira',
                    capacidade_hora=500,
                    meta_diaria=4000,
                    status='Operando'
                ),
                MaquinaAcabamento(
                    codigo='ACAB-002',
                    nome='Máquina de Costura Industrial 1',
                    tipo='Costura',
                    capacidade_hora=300,
                    meta_diaria=2400,
                    status='Operando'
                ),
                MaquinaAcabamento(
                    codigo='ACAB-003',
                    nome='Impressora Serigrafia 1',
                    tipo='Impressão',
                    capacidade_hora=400,
                    meta_diaria=3200,
                    status='Operando'
                ),
            ]
            
            for maquina in maquinas_exemplo:
                db.session.add(maquina)
            
            # Criar funcionários de exemplo
            funcionarios_exemplo = [
                FuncionarioAcabamento(
                    nome_completo='João Silva Acabamento',
                    funcao='Cortador',
                    turno='1º Turno',
                    setor='ACABAMENTO',
                    ativo=True
                ),
                FuncionarioAcabamento(
                    nome_completo='Maria Santos Acabamento',
                    funcao='Costureiro',
                    turno='2º Turno',
                    setor='ACABAMENTO',
                    ativo=True
                ),
                FuncionarioAcabamento(
                    nome_completo='Carlos Oliveira Acabamento',
                    funcao='Operador de Impressão',
                    turno='1º Turno',
                    setor='ACABAMENTO',
                    ativo=True
                ),
            ]
            
            for funcionario in funcionarios_exemplo:
                db.session.add(funcionario)
            
            db.session.commit()
            print("✓ Dados de exemplo inseridos com sucesso")
            print(f"  - {len(maquinas_exemplo)} máquinas adicionadas")
            print(f"  - {len(funcionarios_exemplo)} funcionários adicionados")
            
        except Exception as e:
            print(f"❌ Erro ao inserir dados de exemplo: {e}")
            db.session.rollback()
            import traceback
            traceback.print_exc()


if __name__ == '__main__':
    print("=" * 60)
    print("CRIAÇÃO DE TABELAS DO MÓDULO ACABAMENTO")
    print("=" * 60)
    
    if create_acabamento_tables():
        # Perguntar se deseja inserir dados de exemplo
        resposta = input("\n🤔 Deseja inserir dados de exemplo? (s/N): ").strip().lower()
        if resposta in ['s', 'sim', 'y', 'yes']:
            seed_exemplo_dados()
        
        print("\n" + "=" * 60)
        print("✅ PROCESSO CONCLUÍDO COM SUCESSO!")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ PROCESSO FINALIZADO COM ERROS")
        print("=" * 60)
        sys.exit(1)
