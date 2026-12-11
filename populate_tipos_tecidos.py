#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para popular tipos de tecidos existentes no banco de dados.
Execute este script para inicializar a tabela tipos_tecidos com os tipos já em uso.
"""

import sys
from app import create_app
from app.models.user import db
from app.models.Tecelagem import TipoTecido, Maquina, LeituraContador
from datetime import datetime

def get_tipos_existentes():
    """Busca todos os tipos de tecidos únicos já em uso no sistema"""
    tipos_unicos = set()
    
    # Buscar tipos usados nas máquinas
    maquinas = Maquina.query.all()
    for maquina in maquinas:
        if maquina.tipo_maquina:
            tipos_unicos.add(maquina.tipo_maquina)
        if maquina.tipos_suportados:
            # Dividir por vírgula e adicionar cada um
            tipos = [t.strip() for t in maquina.tipos_suportados.split(',')]
            tipos_unicos.update(tipos)
    
    # Buscar tipos usados nas leituras
    leituras = db.session.query(LeituraContador.tipo_tecido).distinct().all()
    for leitura in leituras:
        if leitura[0]:
            tipos_unicos.add(leitura[0])
    
    return sorted(list(tipos_unicos))

def mapear_tipo_para_categoria(tipo_nome):
    """Mapeia o nome do tipo para sua categoria"""
    tipo_lower = tipo_nome.lower()
    
    if 'corpo' in tipo_lower:
        return 'CORPO'
    elif 'fundo' in tipo_lower:
        return 'FUNDO'
    elif 'painel' in tipo_lower or 'painel' in tipo_lower:
        return 'PAINEL'
    else:
        return 'OUTRO'

def gerar_codigo(tipo_nome):
    """Gera um código a partir do nome"""
    return tipo_nome.upper().replace(' ', '_')

def popular_tipos_tecidos():
    """Popula a tabela tipos_tecidos com tipos existentes"""
    
    app = create_app()
    
    with app.app_context():
        try:
            # Obter tipos existentes
            tipos_existentes = get_tipos_existentes()
            
            if not tipos_existentes:
                print("⚠️  Nenhum tipo de tecido encontrado no sistema.")
                print("   Inserindo tipos padrão...")
                tipos_existentes = [
                    'CORPO 90', 'CORPO 100', 'FUNDO 90', 'FUNDO 100', 'PAINEL'
                ]
            
            print(f"📊 Tipos encontrados: {len(tipos_existentes)}")
            print("-" * 60)
            
            tipos_inseridos = 0
            tipos_existentes_bd = 0
            
            for tipo_nome in tipos_existentes:
                # Verificar se já existe
                existente = TipoTecido.query.filter_by(nome=tipo_nome).first()
                
                if existente:
                    print(f"✓ '{tipo_nome}' já existe no banco")
                    tipos_existentes_bd += 1
                    continue
                
                # Criar novo tipo
                codigo = gerar_codigo(tipo_nome)
                categoria = mapear_tipo_para_categoria(tipo_nome)
                
                tipo_tecido = TipoTecido(
                    nome=tipo_nome,
                    codigo=codigo,
                    categoria=categoria,
                    descricao=f"Tipo de tecido {tipo_nome}",
                    ativo=True
                )
                
                db.session.add(tipo_tecido)
                print(f"➕ Adicionando: '{tipo_nome}' (Categoria: {categoria})")
                tipos_inseridos += 1
            
            # Commit
            if tipos_inseridos > 0:
                db.session.commit()
                print("-" * 60)
                print(f"✅ Sucesso! {tipos_inseridos} tipo(s) adicionado(s)")
            
            print(f"ℹ️  {tipos_existentes_bd} tipo(s) já existiam")
            print(f"📈 Total de tipos de tecidos: {TipoTecido.query.count()}")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erro: {str(e)}")
            return 1
    
    return 0

if __name__ == '__main__':
    exit_code = popular_tipos_tecidos()
    sys.exit(exit_code)
