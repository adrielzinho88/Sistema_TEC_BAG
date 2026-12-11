#!/usr/bin/env python3
"""
Script para adicionar mais teares (máquinas) e operadores ao sistema
"""

import os
import sys

# Adicionar o diretório raiz do projeto ao path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app
from app.models.user import db
from app.models.Tecelagem import Maquina
from app.models.funcionario import Funcionario

def adicionar_teares_operadores():
    """Adiciona mais teares e operadores ao sistema"""
    
    app = create_app('development')
    
    with app.app_context():
        print("=" * 70)
        print("ADICIONANDO MAIS TEARES E OPERADORES")
        print("=" * 70)
        
        # ===== ADICIONAR MAIS TEARES =====
        print("\n🏭 Adicionando novos teares...")
        
        novos_teares = [
            {
                "codigo": "T138",
                "nome": "TEAR 138",
                "tipo_maquina": "RX",
                "largura_util": 1.9,
                "velocidade_maxima": 210,
                "velocidade_operacional": 160,
                "numero_quadros": 8,
                "eficiencia_padrao": 86.0,
                "status": "Operando"
            },
            {
                "codigo": "T106",
                "nome": "TEAR 106",
                "tipo_maquina": "SL8",
                "largura_util": 1.6,
                "velocidade_maxima": 190,
                "velocidade_operacional": 145,
                "numero_quadros": 6,
                "eficiencia_padrao": 83.0,
                "status": "Operando"
            },
            {
                "codigo": "T139",
                "nome": "TEAR 139",
                "tipo_maquina": "LSL8",
                "largura_util": 1.85,
                "velocidade_maxima": 125,
                "velocidade_operacional": 95,
                "numero_quadros": 16,
                "tipo_maquina": "LSL8",
                "eficiencia_padrao": 79.0,
                "status": "Operando"
            },
            {
                "codigo": "T140",
                "nome": "TEAR 140",
                "tipo_maquina": "RX",
                "largura_util": 2.1,
                "velocidade_maxima": 205,
                "velocidade_operacional": 155,
                "numero_quadros": 8,
                "eficiencia_padrao": 87.0,
                "status": "Operando"
            },
            {
                "codigo": "T107",
                "nome": "TEAR 107",
                "tipo_maquina": "SL8",
                "largura_util": 1.55,
                "velocidade_maxima": 185,
                "velocidade_operacional": 142,
                "numero_quadros": 6,
                "eficiencia_padrao": 81.0,
                "status": "Parada"
            },
            {
                "codigo": "T141",
                "nome": "TEAR 141",
                "tipo_maquina": "RX",
                "largura_util": 1.95,
                "velocidade_maxima": 215,
                "velocidade_operacional": 165,
                "numero_quadros": 8,
                "eficiencia_padrao": 88.0,
                "status": "Operando"
            },
            {
                "codigo": "T108",
                "nome": "TEAR 108",
                "tipo_maquina": "SL8",
                "largura_util": 1.65,
                "velocidade_maxima": 195,
                "velocidade_operacional": 148,
                "numero_quadros": 6,
                "eficiencia_padrao": 84.0,
                "status": "Operando"
            },
            {
                "codigo": "T142",
                "nome": "TEAR 142",
                "tipo_maquina": "LSL8",
                "largura_util": 1.75,
                "velocidade_maxima": 130,
                "velocidade_operacional": 98,
                "numero_quadros": 16,
                "eficiencia_padrao": 80.0,
                "status": "Manutenção"
            }
        ]
        
        teares_adicionados = 0
        for tear_data in novos_teares:
            # Verificar se já existe
            existe = Maquina.query.filter_by(codigo=tear_data['codigo']).first()
            if existe:
                print(f"  ⚠️  Tear {tear_data['codigo']} já existe, pulando...")
                continue
            
            tear = Maquina(**tear_data)
            tear.atualizar_capacidade_padrao()
            db.session.add(tear)
            teares_adicionados += 1
            print(f"  ✓ Tear {tear_data['codigo']} - {tear_data['nome']} adicionado")
        
        # ===== ADICIONAR MAIS OPERADORES =====
        print(f"\n👥 Adicionando novos operadores...")
        
        novos_operadores = [
            {
                "username": "func005",
                "email": "roberto@empresa.com",
                "nome_completo": "Roberto Almeida",
                "turno": "Turno A",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func006",
                "email": "juliana@empresa.com",
                "nome_completo": "Juliana Ferreira",
                "turno": "Turno B",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func007",
                "email": "marcos@empresa.com",
                "nome_completo": "Marcos Rodrigues",
                "turno": "Turno C",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func008",
                "email": "fernanda@empresa.com",
                "nome_completo": "Fernanda Lima",
                "turno": "Turno A",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func009",
                "email": "paulo@empresa.com",
                "nome_completo": "Paulo Henrique",
                "turno": "Turno B",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func010",
                "email": "carla@empresa.com",
                "nome_completo": "Carla Mendes",
                "turno": "Turno C",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func011",
                "email": "andre@empresa.com",
                "nome_completo": "André Souza",
                "turno": "Turno A",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func012",
                "email": "patricia@empresa.com",
                "nome_completo": "Patricia Ribeiro",
                "turno": "Turno B",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func013",
                "email": "ricardo@empresa.com",
                "nome_completo": "Ricardo Santos",
                "turno": "Turno C",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func014",
                "email": "luciana@empresa.com",
                "nome_completo": "Luciana Costa",
                "turno": "Turno A",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func015",
                "email": "diego@empresa.com",
                "nome_completo": "Diego Martins",
                "turno": "Turno B",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func016",
                "email": "renata@empresa.com",
                "nome_completo": "Renata Silva",
                "turno": "Turno C",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func017",
                "email": "gustavo@empresa.com",
                "nome_completo": "Gustavo Pereira",
                "turno": "Turno A",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func018",
                "email": "amanda@empresa.com",
                "nome_completo": "Amanda Oliveira",
                "turno": "Turno B",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func019",
                "email": "rafael@empresa.com",
                "nome_completo": "Rafael Araújo",
                "turno": "Turno C",
                "funcao": "Tecelão",
                "ativo": True
            },
            {
                "username": "func020",
                "email": "camila@empresa.com",
                "nome_completo": "Camila Barbosa",
                "turno": "Turno A",
                "funcao": "Tecelão",
                "ativo": True
            }
        ]
        
        operadores_adicionados = 0
        for op_data in novos_operadores:
            # Verificar se já existe
            existe = Funcionario.query.filter_by(username=op_data['username']).first()
            if existe:
                print(f"  ⚠️  Operador {op_data['username']} já existe, pulando...")
                continue
            
            operador = Funcionario(**op_data)
            db.session.add(operador)
            operadores_adicionados += 1
            print(f"  ✓ {op_data['nome_completo']} ({op_data['turno']}) adicionado")
        
        # Commit das alterações
        try:
            db.session.commit()
            print(f"\n✅ Processo concluído com sucesso!")
            print(f"   • {teares_adicionados} novos teares adicionados")
            print(f"   • {operadores_adicionados} novos operadores adicionados")
            
            # Estatísticas finais
            print("\n" + "=" * 70)
            print("ESTATÍSTICAS FINAIS:")
            print("=" * 70)
            total_teares = Maquina.query.count()
            total_operadores = Funcionario.query.filter_by(ativo=True).count()
            print(f"   Total de Teares: {total_teares}")
            print(f"   Total de Operadores Ativos: {total_operadores}")
            print("=" * 70)
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Erro ao salvar dados: {e}")
            return

if __name__ == '__main__':
    try:
        adicionar_teares_operadores()
    except KeyboardInterrupt:
        print("\n\n❌ Processo interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
