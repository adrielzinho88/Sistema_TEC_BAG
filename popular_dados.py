#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Script para testar e popular dados de preventiva"""
import os
import sys

os.environ['DATABASE_URL'] = 'sqlite:///./test_preventiva.db'

from app import create_app
from app.models.user import db
from app.models.preventivas import TipoManutencao, ModeloPreventiva, ItemPreventiva

app = create_app('development')

with app.app_context():
    print("=" * 60)
    print("CRIANDO MODELO RQ10.004 - Teste Completo")
    print("=" * 60)
    print()
    
    try:
        # 1. Verificar tipos
        print("[1] Verificando tipos de manutencao...")
        tipo = TipoManutencao.query.filter_by(nome='Eletrica').first()
        if not tipo:
            print("    Criando tipo Eletrica...")
            tipo = TipoManutencao(nome='Eletrica', descricao='Manutencao eletrica', ativo=True)
            db.session.add(tipo)
            db.session.commit()
        print("    [OK] Tipo Eletrica ID: {}".format(tipo.id))
        
        # 2. Criar modelo
        print("\n[2] Criando modelo RQ10.004...")
        modelo = ModeloPreventiva(
            codigo='RQ10.004',
            titulo='Controle de Execucao - Botoeiras e Motores',
            descricao='Verificacao semanal de seguranca',
            tipo_manutencao_id=tipo.id,
            setor='Sala de Maquinas',
            intervalo_dias=7,
            responsavel_padrao='Joao da Manutencao',
            duracao_estimada_minutos=60,
            criado_por='admin',
            atualizado_por='admin',
            ativo=True
        )
        db.session.add(modelo)
        db.session.commit()
        print("    [OK] Modelo criado ID: {}".format(modelo.id))
        
        # 3. Criar itens
        print("\n[3] Criando 4 itens do checklist...")
        
        itens_data = [
            {
                'numero_item': '1',
                'descricao': 'Verificar funcionamento de botoeiras de emergencia',
                'tipo_resposta': 'SIM_NAO',
                'valor_nominal': '1'
            },
            {
                'numero_item': '2',
                'descricao': 'Tensao da rede (V)',
                'tipo_resposta': 'VALOR_NUMERICO',
                'valor_minimo': '220',
                'valor_maximo': '240',
                'valor_nominal': '230',
                'unidade': 'V'
            },
            {
                'numero_item': '3',
                'descricao': 'Temperatura do motor principal (C)',
                'tipo_resposta': 'TEMPERATURA',
                'valor_minimo': '50',
                'valor_maximo': '80',
                'valor_nominal': '65',
                'unidade': 'C'
            },
            {
                'numero_item': '4',
                'descricao': 'Observacoes gerais',
                'tipo_resposta': 'LIVRE',
                'valor_nominal': None
            }
        ]
        
        from decimal import Decimal
        for idx, item_data in enumerate(itens_data, 1):
            item = ItemPreventiva(
                modelo_id=modelo.id,
                numero_item=item_data['numero_item'],
                descricao=item_data['descricao'],
                tipo_resposta=item_data['tipo_resposta'],
                unidade=item_data.get('unidade', ''),
                valor_minimo=Decimal(item_data.get('valor_minimo', 0)) if item_data.get('valor_minimo') else None,
                valor_maximo=Decimal(item_data.get('valor_maximo', 0)) if item_data.get('valor_maximo') else None,
                valor_nominal=Decimal(item_data.get('valor_nominal', 0)) if item_data.get('valor_nominal') else None,
                ordem=idx,
                ativo=True
            )
            db.session.add(item)
        
        db.session.commit()
        print("    [OK] 4 itens criados")
        
        # 4. Resumo
        print("\n[4] Resumo do modelo criado:")
        print("    * Codigo: {}".format(modelo.codigo))
        print("    * Titulo: {}".format(modelo.titulo))
        print("    * Tipo: {}".format(tipo.nome))
        print("    * Setor: {}".format(modelo.setor))
        print("    * Intervalo: {} dias".format(modelo.intervalo_dias))
        print("    * Duracao: {} minutos".format(modelo.duracao_estimada_minutos))
        print("    * Itens: {}".format(len(modelo.itens)))
        
        for item in modelo.itens:
            print("      {}. {} ({})".format(item.numero_item, item.descricao, item.tipo_resposta))
        
        print("\n[OK] Modelo RQ10.004 pronto para teste!")
        print("\nAcesse: http://127.0.0.1:5000/preventiva/modelos")
        print("Login: admin / admin")
        
    except Exception as e:
        print("[ERR] {}".format(str(e)))
        import traceback
        traceback.print_exc()
        sys.exit(1)
