#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para popular modelos de preventivas a partir de arquivos Excel
Lê preventivas do caminho de rede e insere no banco de dados
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

# Carregar variáveis de ambiente
from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.models.user import db
from app.models.preventivas import TipoManutencao, ModeloPreventiva, ItemPreventiva
from app.utils.timezone import agora, hoje
import openpyxl
from datetime import datetime
import json

# Inicializar aplicação
app = create_app()

PREVENTIVAS_PATH = r'a:\01. Controle de Manutenção'

TIPOS_MANUTENCAO = {
    'Elétrica': 'Manutenção Elétrica',
    'Mecânica': 'Manutenção Mecânica',
    'Hidráulica': 'Manutenção Hidráulica',
    'Sensores': 'Manutenção de Sensores',
}

# Mapeamento de tipos de manutenção por arquivo
ARQUIVO_TIPO_MAP = {
    'Botoeiras e motores': 'Elétrica',
    'Limpeza e Inspeção Elétrica': 'Elétrica',
    'Sensores': 'Sensores',
}

def extrair_preventivas_de_excel(arquivo_path):
    """Extrai dados de preventivas de um arquivo Excel"""
    try:
        wb = openpyxl.load_workbook(arquivo_path)
        
        # Encontrar aba de máquinas
        target_sheet = None
        for name in wb.sheetnames:
            if 'quinas' in name.lower() or 'maq' in name.lower():
                target_sheet = name
                break
        
        if not target_sheet:
            print(f"[!] Arquivo {os.path.basename(arquivo_path)}: Nenhuma aba de maquinas encontrada")
            return {}
        
        ws = wb[target_sheet]
        
        # Extrair nome da preventiva (da aba Base ou título)
        # Procuramos pelo título na primeira aba
        wb_base = openpyxl.load_workbook(arquivo_path)
        ws_base = wb_base.active
        titulo_full = ws_base.cell(1, 2).value or "Preventiva sem titulo"
        
        # Extrair código e tipos de preventiva
        preventivas = []
        
        # Linha 4 tem nomes das preventivas para Teares
        for row in ws.iter_rows(min_row=4, max_row=4):
            col_idx = 1
            for cell in row[1:]:  # Começar de B
                if cell.value and col_idx > 1:  # Pular primeira coluna "Teares"
                    preventivas.append({
                        'col': col_idx,
                        'nome': str(cell.value).strip()
                    })
                col_idx += 1
        
        # Extrair máquinas (linhas 5+)
        maquinas = []
        for row in ws.iter_rows(min_row=5, max_row=30):
            maq_num = row[1].value
            if maq_num and isinstance(maq_num, (int, float)):
                maquinas.append(int(maq_num))
        
        return {
            'titulo_completo': titulo_full,
            'preventivas': preventivas,
            'maquinas': maquinas,
            'arquivo': os.path.basename(arquivo_path)
        }
    
    except Exception as e:
        print(f"[!] Erro ao ler {arquivo_path}: {e}")
        return {}


def criar_tipos_manutencao():
    """Cria tipos de manutenção se não existirem"""
    tipos_criados = 0
    
    for tipo_nome, descricao in TIPOS_MANUTENCAO.items():
        tipo_existente = TipoManutencao.query.filter_by(nome=tipo_nome).first()
        if not tipo_existente:
            novo_tipo = TipoManutencao(
                nome=tipo_nome,
                descricao=descricao,
                setor='POLIJUTA',  # Default
                ativo=True
            )
            db.session.add(novo_tipo)
            tipos_criados += 1
            print(f"[OK] Tipo de Manutencao criado: {tipo_nome}")
    
    db.session.commit()
    return tipos_criados


def criar_modelo_preventiva(codigo, titulo, descricao, tipo_manutencao_nome, setor='POLIJUTA'):
    """Cria um modelo de preventiva"""
    
    # Verificar se já existe
    modelo_existente = ModeloPreventiva.query.filter_by(codigo=codigo).first()
    if modelo_existente:
        print(f"[!] Modelo {codigo} ja existe, pulando...")
        return None
    
    # Encontrar tipo de manutenção
    tipo = TipoManutencao.query.filter_by(nome=tipo_manutencao_nome).first()
    if not tipo:
        print(f"[!] Tipo de manutenção '{tipo_manutencao_nome}' nao encontrado")
        return None
    
    # Criar modelo
    novo_modelo = ModeloPreventiva(
        codigo=codigo,
        titulo=titulo,
        descricao=descricao,
        tipo_manutencao_id=tipo.id,
        setor=setor,
        intervalo_dias=14,  # Padrão: bi-semanal
        responsavel_padrao='Eletricista Polijuta',
        duracao_estimada_minutos=120,
        versao='1.0',
        ativo=True,
        criado_por='Sistema'
    )
    
    db.session.add(novo_modelo)
    db.session.flush()  # Para obter o ID
    
    print(f"[OK] Modelo criado: {codigo} - {titulo}")
    
    return novo_modelo


def criar_itens_modelo(modelo, descricoes_preventivas, maquinas):
    """Cria itens de checklist para o modelo"""
    
    items_criados = 0
    
    # Item 1: Seleção de máquina
    item = ItemPreventiva(
        modelo_id=modelo.id,
        numero_item='1',
        descricao='Qual maquina sera inspecionada?',
        tipo_resposta='LIVRE',
        ordem=1,
        ativo=True
    )
    db.session.add(item)
    items_criados += 1
    
    # Itens das preventivas
    ordem = 2
    for prev in descricoes_preventivas:
        nome = prev['nome']
        
        item = ItemPreventiva(
            modelo_id=modelo.id,
            numero_item=str(ordem),
            descricao=f"{nome} executada?",
            tipo_resposta='SIM_NAO',
            observacoes=f"Verificar e executar: {nome}",
            ordem=ordem,
            ativo=True
        )
        db.session.add(item)
        items_criados += 1
        ordem += 1
    
    # Item final: Observações gerais
    item = ItemPreventiva(
        modelo_id=modelo.id,
        numero_item=str(ordem),
        descricao='Observacoes gerais',
        tipo_resposta='LIVRE',
        ordem=ordem,
        ativo=True
    )
    db.session.add(item)
    items_criados += 1
    
    db.session.commit()
    
    print(f"  [OK] {items_criados} itens criados para o modelo")
    
    return items_criados


def main():
    with app.app_context():
        print("=" * 80)
        print("IMPORTADOR DE PREVENTIVAS DO EXCEL")
        print("=" * 80)
        
        # Passo 1: Criar tipos de manutenção
        print("\n[*] Passo 1: Criando tipos de manutenção...")
        tipos_criados = criar_tipos_manutencao()
        print(f"  [OK] {tipos_criados} tipos criados ou já existem")
        
        # Passo 2: Buscar arquivos Excel
        print("\n[*] Passo 2: Buscando arquivos Excel de preventivas...")
        
        arquivos_preventivas = [
            (r'a:\01. Controle de Manutenção\01. Manutenção Elétrica\i. Manutenção Preventiva 2025\RQ10.004 - Controle de Execução - Botoeiras e motores 2025.xlsx', 'Elétrica'),
            (r'a:\01. Controle de Manutenção\01. Manutenção Elétrica\i. Manutenção Preventiva 2025\RQ10.004 - Controle de Execução - Limpeza e Inspeção Elétrica 2025.xlsx', 'Elétrica'),
            (r'a:\01. Controle de Manutenção\01. Manutenção Elétrica\i. Manutenção Preventiva 2025\RQ10.004 - Controle de Execução - Sensores 2025.xlsx', 'Sensores'),
        ]
        
        modelos_total = 0
        itens_total = 0
        
        for arquivo_path, tipo_manutencao in arquivos_preventivas:
            if not os.path.exists(arquivo_path):
                print(f"[!] Arquivo nao encontrado: {arquivo_path}")
                continue
            
            print(f"\n[*] Processando: {os.path.basename(arquivo_path)}")
            
            dados = extrair_preventivas_de_excel(arquivo_path)
            if not dados:
                continue
            
            # Extrair código (formato: RQ10.004)
            titulo_completo = dados['titulo_completo']
            # Extrair RQ10.004 do caminho ou título
            import re
            match = re.search(r'RQ\d+\.\d+', str(titulo_completo))
            if match:
                codigo = match.group(0)
            else:
                # Se não encontrar no título, extrair do nome do arquivo
                match = re.search(r'RQ\d+\.\d+', os.path.basename(arquivo_path))
                codigo = match.group(0) if match else f"AUTO{modelos_total + 1}"
            
            # Criar modelo
            modelo = criar_modelo_preventiva(
                codigo=codigo,
                titulo=titulo_completo,
                descricao=f"Preventiva de {tipo_manutencao} com {len(dados['preventivas'])} itens de checklist",
                tipo_manutencao_nome=tipo_manutencao,
                setor='POLIJUTA'
            )
            
            if modelo:
                # Criar itens
                itens = criar_itens_modelo(modelo, dados['preventivas'], dados['maquinas'])
                modelos_total += 1
                itens_total += itens
        
        # Passo 3: Relatório final
        print("\n" + "=" * 80)
        print("[OK] IMPORTACAO CONCLUIDA COM SUCESSO!")
        print("=" * 80)
        print(f"[*] Resumo:")
        print(f"  - Modelos criados: {modelos_total}")
        print(f"  - Itens totais: {itens_total}")
        print(f"  - Tipos de manutencao: {TipoManutencao.query.count()}")
        print("\n[OK] Os modelos ja estao disponiveis no sistema em POLIJUTA > MANUTENCAO > Preventivas")


if __name__ == '__main__':
    main()
