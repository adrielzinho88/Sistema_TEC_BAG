"""
Script para marcar funcionários como em treinamento (para teste)
"""
import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app
from app.models.user import db
from app.models.funcionario import Funcionario
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    try:
        # Listar todos os funcionários
        funcionarios = Funcionario.query.filter(Funcionario.ativo == True).all()
        
        print(f"\n=== Funcionários Disponíveis ({len(funcionarios)}) ===\n")
        for f in funcionarios:
            print(f"{f.id}. {f.nome_completo or f.username} - {f.funcao}")
        
        # Marcar alguns funcionários como em treinamento
        print("\n=== Marcando operadores como em treinamento ===\n")
        
        # Exemplo: marcar os 2 primeiros como em treinamento
        if len(funcionarios) >= 1:
            f1 = funcionarios[0]
            f1.em_treinamento = True
            f1.data_inicio_treinamento = datetime.now() - timedelta(days=15)
            print(f"✓ {f1.nome_completo or f1.username} - 15 dias de treinamento")
        
        if len(funcionarios) >= 2:
            f2 = funcionarios[1]
            f2.em_treinamento = True
            f2.data_inicio_treinamento = datetime.now() - timedelta(days=45)
            print(f"✓ {f2.nome_completo or f2.username} - 45 dias de treinamento")
        
        if len(funcionarios) >= 3:
            f3 = funcionarios[2]
            f3.em_treinamento = True
            f3.data_inicio_treinamento = datetime.now() - timedelta(days=120)
            print(f"✓ {f3.nome_completo or f3.username} - 120 dias de treinamento")
        
        db.session.commit()
        print("\n✓ Funcionários marcados como em treinamento com sucesso!\n")
        
    except Exception as e:
        db.session.rollback()
        print(f"✗ Erro: {e}")
