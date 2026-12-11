#!/usr/bin/env python3
"""
Script de migração para adicionar novos campos técnicos às máquinas e produtos
"""

import os
import sys
# Adicionar o diretório raiz do projeto ao path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app
from app.models.user import db

def migrate_database():
    """Executa migração para adicionar novos campos"""
    
    # Criar aplicação
    app = create_app('development')
    
    with app.app_context():
        print("Iniciando migração do banco de dados...")
        
        try:
            # Executar SQLs para adicionar colunas nas máquinas
            maquina_migrations = [
                "ALTER TABLE maquinas ADD COLUMN largura_util NUMERIC(6,3);",
                "ALTER TABLE maquinas ADD COLUMN velocidade_maxima NUMERIC(8,2);", 
                "ALTER TABLE maquinas ADD COLUMN velocidade_operacional NUMERIC(8,2);",
                "ALTER TABLE maquinas ADD COLUMN numero_quadros INTEGER;",
                "ALTER TABLE maquinas ADD COLUMN tipo_maquina VARCHAR(50);",
                "ALTER TABLE maquinas ADD COLUMN eficiencia_padrao NUMERIC(5,2) DEFAULT 85.0;"
            ]
            
            # Executar SQLs para adicionar colunas nos produtos
            produto_migrations = [
                "ALTER TABLE produtos ADD COLUMN gramatura NUMERIC(8,2);",
                "ALTER TABLE produtos ADD COLUMN largura_nominal NUMERIC(6,3);",
                "ALTER TABLE produtos ADD COLUMN tipo_fio VARCHAR(50);",
                "ALTER TABLE produtos ADD COLUMN densidade_urdume INTEGER;",
                "ALTER TABLE produtos ADD COLUMN densidade_trama INTEGER;"
            ]
            
            # Executar SQLs para adicionar colunas nas leituras_contador
            leitura_migrations = [
                "ALTER TABLE leituras_contador ADD COLUMN funcionario VARCHAR(100);",
                "ALTER TABLE leituras_contador ADD COLUMN leitura_anterior NUMERIC(12,3);",
                "ALTER TABLE leituras_contador ADD COLUMN producao_metros NUMERIC(10,3);"
            ]
            
            # Executar migrações de máquinas
            print("Adicionando novos campos nas máquinas...")
            for sql in maquina_migrations:
                try:
                    db.session.execute(db.text(sql))
                    print(f"✓ {sql}")
                except Exception as e:
                    if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                        print(f"⚠ Coluna já existe: {sql}")
                    else:
                        print(f"✗ Erro em: {sql} - {e}")
            
            # Executar migrações de produtos  
            print("Adicionando novos campos nos produtos...")
            for sql in produto_migrations:
                try:
                    db.session.execute(db.text(sql))
                    print(f"✓ {sql}")
                except Exception as e:
                    if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                        print(f"⚠ Coluna já existe: {sql}")
                    else:
                        print(f"✗ Erro em: {sql} - {e}")
            
            # Executar migrações de leituras_contador
            print("Adicionando novos campos nas leituras_contador...")
            for sql in leitura_migrations:
                try:
                    db.session.execute(db.text(sql))
                    print(f"✓ {sql}")
                except Exception as e:
                    if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                        print(f"⚠ Coluna já existe: {sql}")
                    else:
                        print(f"✗ Erro em: {sql} - {e}")
            
            # Commit das alterações
            db.session.commit()
            print("\n✅ Migração concluída com sucesso!")
            
            # Inserir dados de exemplo se não existirem máquinas
            from app.models.Tecelagem import Maquina, Produto
            
            if Maquina.query.count() == 0:
                print("Inserindo máquinas de exemplo...")
                maquinas_exemplo = [
                    Maquina(
                        codigo="T001",
                        nome="Tear Principal 01", 
                        largura_util=2.0,
                        velocidade_maxima=200,
                        velocidade_operacional=150,
                        numero_quadros=8,
                        tipo_maquina="RX",
                        eficiencia_padrao=85.0,
                        status="Operando"
                    ),
                    Maquina(
                        codigo="T002", 
                        nome="Tear Secundário 02",
                        largura_util=1.5,
                        velocidade_maxima=180,
                        velocidade_operacional=140,
                        numero_quadros=6,
                        tipo_maquina="SL8", 
                        eficiencia_padrao=82.0,
                        status="Operando"
                    ),
                    Maquina(
                        codigo="T003",
                        nome="Tear Jacquard 03",
                        largura_util=1.8,
                        velocidade_maxima=120,
                        velocidade_operacional=90,
                        numero_quadros=16,
                        tipo_maquina="LSL8",
                        eficiencia_padrao=78.0,
                        status="Manutenção"
                    )
                ]
                
                for maquina in maquinas_exemplo:
                    maquina.atualizar_capacidade_padrao()
                    db.session.add(maquina)
                
                print("✓ Máquinas de exemplo adicionadas")
            
            if Produto.query.count() == 0:
                print("Inserindo produtos de exemplo...")
                produtos_exemplo = [
                    Produto(
                        codigo="TC001",
                        nome="Tecido Algodão 200g",
                        descricao="Tecido 100% algodão, gramatura média",
                        gramatura=200,
                        largura_nominal=1.5,
                        tipo_fio="Algodão",
                        densidade_urdume=20,
                        densidade_trama=18
                    ),
                    Produto(
                        codigo="TC002", 
                        nome="Tecido Poliéster 150g",
                        descricao="Tecido poliéster leve",
                        gramatura=150,
                        largura_nominal=1.2,
                        tipo_fio="Poliéster",
                        densidade_urdume=24,
                        densidade_trama=22
                    ),
                    Produto(
                        codigo="TC003",
                        nome="Tecido Misto 300g", 
                        descricao="Tecido misto algodão/poliéster pesado",
                        gramatura=300,
                        largura_nominal=2.0,
                        tipo_fio="Misto",
                        densidade_urdume=18,
                        densidade_trama=16
                    )
                ]
                
                for produto in produtos_exemplo:
                    produto.calcular_peso_metro()
                    db.session.add(produto)
                
                print("✓ Produtos de exemplo adicionados")
            
            db.session.commit()
            print("\n🎉 Sistema atualizado e pronto para uso!")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro na migração: {e}")
            return False
            
    return True

if __name__ == '__main__':
    migrate_database()