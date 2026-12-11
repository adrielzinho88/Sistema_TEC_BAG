"""
Script para criar as tabelas do módulo de Produção Extrusão
Execute este script para criar as tabelas e popular dados iniciais
"""

import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.extrusao import MaterialExtrusao, MaquinaExtrusao, LancamentoExtrusao
from datetime import datetime

def create_tables():
    """Criar tabelas do módulo de extrusão"""
    app = create_app()
    
    with app.app_context():
        print("Criando tabelas do módulo de Produção Extrusão...")
        
        # Criar tabelas
        db.create_all()
        
        print("✓ Tabelas criadas com sucesso!")
        
        # Verificar se já existem dados
        if MaterialExtrusao.query.first() is not None:
            print("⚠ Já existem materiais cadastrados. Pulando inserção de dados iniciais.")
            return
        
        print("\nPopulando dados iniciais...")
        
        # ==================== MATERIAIS ====================
        materiais_iniciais = [
            {
                'codigo': 'H 503',
                'nome': 'Resina H 503',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Resina'
            },
            {
                'codigo': 'H 503 BAG',
                'nome': 'Resina H 503 BAG',
                'unidade_medida': 'BAG',
                'peso_por_unidade': 1250.0,
                'tipo': 'Resina'
            },
            {
                'codigo': 'ZARAPLAST',
                'nome': 'Resina ZARAPLAST',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Resina'
            },
            {
                'codigo': 'PG 480',
                'nome': 'Resina PG 480',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Resina'
            },
            {
                'codigo': 'PG 480 BAG',
                'nome': 'Resina PG 480 BAG',
                'unidade_medida': 'BAG',
                'peso_por_unidade': 1250.0,
                'tipo': 'Resina'
            },
            {
                'codigo': 'COMPOSTO BSA',
                'nome': 'Composto BSA',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Composto'
            },
            {
                'codigo': 'CP 741',
                'nome': 'Composto CP 741',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Composto'
            },
            {
                'codigo': 'RECICLADO',
                'nome': 'Material Reciclado',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Reciclado'
            },
            {
                'codigo': 'RECICLADO BAG',
                'nome': 'Material Reciclado BAG',
                'unidade_medida': 'BAG',
                'peso_por_unidade': 1250.0,
                'tipo': 'Reciclado'
            },
            {
                'codigo': 'ANTI-UV',
                'nome': 'Aditivo ANTI-UV',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Aditivo'
            },
            {
                'codigo': 'COMPOSTO BN',
                'nome': 'Composto BN',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Composto'
            },
            {
                'codigo': 'PIGMENTO COLORIDO',
                'nome': 'Pigmento Colorido',
                'unidade_medida': 'PACOTE',
                'peso_por_unidade': 25.0,
                'tipo': 'Pigmento'
            }
        ]
        
        for material_data in materiais_iniciais:
            material = MaterialExtrusao(**material_data)
            db.session.add(material)
        
        print(f"✓ {len(materiais_iniciais)} materiais cadastrados")
        
        # ==================== MÁQUINAS ====================
        maquinas_iniciais = [
            {
                'codigo': 'EXT-01',
                'nome': 'Máquina 1',
                'tipo': 'Extrusora',
                'capacidade_hora': 100.0
            },
            {
                'codigo': 'EXT-02',
                'nome': 'Máquina 2',
                'tipo': 'Extrusora',
                'capacidade_hora': 120.0
            },
            {
                'codigo': 'EXT-03',
                'nome': 'Máquina 3',
                'tipo': 'Extrusora',
                'capacidade_hora': 110.0
            },
            {
                'codigo': 'EXT-04',
                'nome': 'Máquina 4',
                'tipo': 'Extrusora',
                'capacidade_hora': 100.0
            },
            {
                'codigo': 'EXT-05',
                'nome': 'Máquina 5',
                'tipo': 'Extrusora',
                'capacidade_hora': 130.0
            },
            {
                'codigo': 'EXT-06',
                'nome': 'Máquina 6',
                'tipo': 'Extrusora',
                'capacidade_hora': 115.0
            }
        ]
        
        for maquina_data in maquinas_iniciais:
            maquina = MaquinaExtrusao(**maquina_data)
            db.session.add(maquina)
        
        print(f"✓ {len(maquinas_iniciais)} máquinas cadastradas")
        
        # Commit das alterações
        db.session.commit()
        
        print("\n✅ Dados iniciais populados com sucesso!")
        print("\n" + "="*60)
        print("Módulo de Produção Extrusão configurado!")
        print("="*60)
        print("\nPróximos passos:")
        print("1. Acesse /producao-extrusao no sistema")
        print("2. Configure permissões de acesso se necessário")
        print("3. Comece a registrar lançamentos de consumo")
        print("\nMateriais disponíveis: H 503, H 503 BAG, ZARAPLAST, PG 480,")
        print("PG 480 BAG, COMPOSTO BSA, CP 741, RECICLADO, ANTI-UV, etc.")
        print("\nMáquinas disponíveis: Máquina 1 a Máquina 6")
        print("\nTurnos disponíveis: TURNO A, TURNO B, TURNO C")

if __name__ == '__main__':
    try:
        create_tables()
    except Exception as e:
        print(f"\n❌ Erro ao executar migração: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
