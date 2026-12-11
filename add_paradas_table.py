"""
Script para adicionar a tabela de paradas_maquina ao banco de dados
"""
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models.user import db

def migrate_paradas_table():
    """Criar tabela de paradas de máquina"""
    app = create_app('development')
    
    with app.app_context():
        print("Criando tabela de paradas de máquina...")
        
        # Importar o modelo para garantir que está registrado
        from app.models.Tecelagem import ParadaMaquina
        
        # Criar todas as tabelas (incluindo a nova)
        db.create_all()
        
        print("✓ Tabela de paradas criada com sucesso!")
        print("\nEstrutura da tabela ParadaMaquina:")
        print("- id: Identificador único")
        print("- maquina_id: Referência à máquina")
        print("- funcionario_id: Referência ao funcionário (opcional)")
        print("- data_parada: Data da parada")
        print("- hora_inicio: Hora de início da parada")
        print("- hora_fim: Hora de fim da parada (opcional)")
        print("- duracao_minutos: Duração em minutos (calculado)")
        print("- motivo: Motivo da parada")
        print("- descricao: Descrição detalhada")
        print("- status: Em Andamento ou Finalizada")
        print("- usuario_registro: Usuário que registrou")
        print("- data_registro: Data/hora do registro")
        print("- data_atualizacao: Data/hora da última atualização")

if __name__ == '__main__':
    migrate_paradas_table()
