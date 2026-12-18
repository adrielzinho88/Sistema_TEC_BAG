"""
Script para importar preventiva RQ10.004 da planilha Excel
e criar no banco de dados do sistema
"""

import sys
import os
from datetime import datetime
import openpyxl

# Adicionar path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configurar SQLite para teste
os.environ['DATABASE_URL'] = 'sqlite:///test_preventiva.db'
os.environ['FLASK_ENV'] = 'development'

from app import create_app
from app.models.user import db
from app.models.preventivas import TipoManutencao, ModeloPreventiva, ItemPreventiva

def importar_rq10004():
    """Importar RQ10.004 da planilha Excel"""
    
    app = create_app()
    
    with app.app_context():
        print("[INFO] Iniciando importacao de RQ10.004...")
        
        # Caminho da planilha
        file_path = r'a:\01. Controle de Manutenção\01. Manutenção Elétrica\i. Manutenção Preventiva 2025\RQ10.004 - Controle de Execução - Botoeiras e motores 2025.xlsx'
        
        if not os.path.exists(file_path):
            print(f"[ERRO] Arquivo nao encontrado: {file_path}")
            return
        
        try:
            wb = openpyxl.load_workbook(file_path)
            ws = wb['Base']
            
            print(f"[INFO] Arquivo carregado: {os.path.basename(file_path)}")
            
            # Verificar se ja existe
            modelo_existente = ModeloPreventiva.query.filter_by(codigo='RQ10.004').first()
            if modelo_existente:
                print("[AVISO] Modelo ja existe. Pulando...")
                return
            
            # Criar tipo de manutencao
            tipo = TipoManutencao.query.filter_by(nome='Eletrica').first()
            if not tipo:
                tipo = TipoManutencao(nome='Eletrica', descricao='Manutencao Eletrica')
                db.session.add(tipo)
                db.session.commit()
                print("[INFO] Tipo 'Eletrica' criado")
            
            # Criar modelo
            modelo = ModeloPreventiva(
                codigo='RQ10.004',
                titulo='Controle de Execucao - Botoeiras e Motores 2025',
                descricao='Preventiva de manutencao eletrica para botoeiras e motores',
                tipo_manutencao_id=tipo.id,
                setor='Sala de Maquinas',
                intervalo_dias=7,
                duracao_estimada_minutos=60,
                ativo=True
            )
            db.session.add(modelo)
            db.session.flush()  # Para obter o ID
            
            print(f"[INFO] Modelo RQ10.004 criado (ID: {modelo.id})")
            
            # Ler header (linha 3)
            header_row = 3
            campos = []
            for col_idx, cell in enumerate(ws.iter_cols(min_col=1, max_col=50, min_row=header_row, max_row=header_row), 1):
                if cell[0].value and col_idx > 5:  # Pular primeiras 5 colunas (OS, Semana, Data Plan, Data Exec, Lim)
                    campo = str(cell[0].value).strip()
                    if campo and campo != 'None':
                        campos.append(campo)
            
            print(f"[INFO] {len(campos)} campos encontrados na planilha")
            
            # Criar items baseado nos campos
            ordem = 1
            tipo_resposta_map = {
                'T1': 'VALOR_NUMERICO',
                'T2': 'VALOR_NUMERICO',
                'Rbot': 'SIM_NAO',
                'Temp': 'TEMPERATURA',
            }
            
            for campo in campos:
                if not campo:
                    continue
                
                # Determinar tipo de resposta
                tipo_resposta = 'TEXTO_LIVRE'
                valor_min = None
                valor_max = None
                
                if 'T1' in campo or 'T2' in campo:
                    tipo_resposta = 'VALOR_NUMERICO'
                    valor_min = 0
                    valor_max = 100
                elif 'Rbot' in campo:
                    tipo_resposta = 'SIM_NAO'
                elif 'Temp' in campo:
                    tipo_resposta = 'TEMPERATURA'
                    valor_min = 50
                    valor_max = 80
                
                # Criar item
                item = ItemPreventiva(
                    modelo_id=modelo.id,
                    numero_item=str(ordem),
                    descricao=campo,
                    tipo_resposta=tipo_resposta,
                    valor_minimo=valor_min,
                    valor_maximo=valor_max,
                    ordem=ordem,
                    ativo=True
                )
                db.session.add(item)
                ordem += 1
            
            db.session.commit()
            
            print(f"[OK] Modelo RQ10.004 importado com sucesso!")
            print(f"[OK] {ordem-1} itens criados")
            print(f"[OK] Modelo pronto em: /preventiva/modelos/{modelo.id}")
            
        except Exception as e:
            print(f"[ERRO] Falha ao importar: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

if __name__ == '__main__':
    importar_rq10004()
