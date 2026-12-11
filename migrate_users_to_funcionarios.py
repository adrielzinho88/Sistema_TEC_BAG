#!/usr/bin/env python3
"""
Script de migração: User -> Funcionario
Separa usuários do app (User) dos funcionários cadastrados (Funcionario)

Critério de migração:
- Registros com 'funcao' preenchida OU 'turno' preenchido (exceto admin=True) -> vão para Funcionario
- Usuários admin ou sem função/turno específicos -> permanecem em User
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import User, db
from app.models.funcionario import Funcionario

def migrate_users_to_funcionarios():
    """Migra registros de User para Funcionario baseado em critérios"""
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("MIGRAÇÃO: User -> Funcionario")
        print("=" * 60)
        
        # Criar tabelas se não existirem
        db.create_all()
        print("✓ Tabelas verificadas/criadas")
        
        # Buscar todos os usuários
        users = User.query.all()
        print(f"\n📊 Total de registros em User: {len(users)}")
        
        if len(users) == 0:
            print("⚠️  Nenhum registro encontrado na tabela User")
            return
        
        # Separar usuários que devem virar funcionários
        to_migrate = []
        to_keep = []
        
        for user in users:
            # Critério: tem função OU turno E não é admin
            is_funcionario = (user.funcao or user.turno) and not user.admin
            
            if is_funcionario:
                to_migrate.append(user)
            else:
                to_keep.append(user)
        
        print(f"\n📋 Análise:")
        print(f"   → {len(to_migrate)} registros serão migrados para Funcionario")
        print(f"   → {len(to_keep)} registros permanecerão em User")
        
        if len(to_migrate) == 0:
            print("\n✓ Nenhuma migração necessária")
            return
        
        # Confirmar migração
        print("\n" + "=" * 60)
        print("REGISTROS A MIGRAR:")
        print("=" * 60)
        for user in to_migrate:
            print(f"  • {user.username} ({user.nome_completo or 'sem nome'}) - {user.turno or 'sem turno'} - {user.funcao or 'sem função'}")
        
        resposta = input("\n⚠️  Confirma a migração? (sim/não): ").strip().lower()
        
        if resposta not in ['sim', 's', 'yes', 'y']:
            print("❌ Migração cancelada pelo usuário")
            return
        
        # Executar migração
        print("\n🔄 Iniciando migração...")
        migrated_count = 0
        error_count = 0
        
        for user in to_migrate:
            try:
                # Verificar se já existe funcionário com mesmo username
                existing = Funcionario.query.filter_by(username=user.username).first()
                
                if existing:
                    print(f"  ⚠️  Funcionário '{user.username}' já existe, pulando...")
                    continue
                
                # Criar novo funcionário
                funcionario = Funcionario(
                    username=user.username,
                    email=user.email,
                    nome_completo=user.nome_completo,
                    turno=user.turno,
                    funcao=user.funcao,
                    ativo=user.ativo,
                    criado_em=user.criado_em
                )
                
                db.session.add(funcionario)
                
                # Remover o usuário original
                db.session.delete(user)
                
                migrated_count += 1
                print(f"  ✓ Migrado: {user.username}")
                
            except Exception as e:
                error_count += 1
                print(f"  ❌ Erro ao migrar '{user.username}': {str(e)}")
                db.session.rollback()
                continue
        
        # Commit final
        try:
            db.session.commit()
            print(f"\n✅ Migração concluída!")
            print(f"   • {migrated_count} registros migrados com sucesso")
            if error_count > 0:
                print(f"   • {error_count} erros encontrados")
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro ao finalizar migração: {str(e)}")
            return
        
        # Estatísticas finais
        print("\n" + "=" * 60)
        print("ESTATÍSTICAS FINAIS:")
        print("=" * 60)
        users_final = User.query.count()
        funcionarios_final = Funcionario.query.count()
        print(f"   User: {users_final} registros")
        print(f"   Funcionario: {funcionarios_final} registros")
        print("=" * 60)

if __name__ == '__main__':
    try:
        migrate_users_to_funcionarios()
    except KeyboardInterrupt:
        print("\n\n❌ Migração interrompida pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro fatal: {str(e)}")
        import traceback
        traceback.print_exc()
