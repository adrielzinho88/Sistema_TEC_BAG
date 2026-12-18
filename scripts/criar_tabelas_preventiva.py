"""
Script de migração para criar as tabelas de Manutenção Preventiva
Execute: python scripts/criar_tabelas_preventiva.py
"""

import os
import sys

# Adicionar o diretório pai ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models.user import db
from app.models.preventivas import (
    TipoManutencao, 
    ModeloPreventiva, 
    ItemPreventiva, 
    ExecutaoPreventiva, 
    RespostaItemPreventiva
)

def criar_tabelas():
    """Cria todas as tabelas de preventiva no banco"""
    app = create_app('development')
    
    with app.app_context():
        print("🔧 Criando tabelas de Manutenção Preventiva...")
        
        try:
            # Criar todas as tabelas
            db.create_all()
            print("✅ Tabelas criadas com sucesso!")
            
            # Criar alguns tipos de manutenção padrão
            if TipoManutencao.query.count() == 0:
                tipos_padrao = [
                    TipoManutencao(nome='Elétrica', descricao='Manutenção de sistemas elétricos e eletrônicos'),
                    TipoManutencao(nome='Mecânica', descricao='Manutenção de partes mecânicas e estruturais'),
                    TipoManutencao(nome='Hidráulica', descricao='Manutenção de sistemas hidráulicos'),
                    TipoManutencao(nome='Pneumática', descricao='Manutenção de sistemas pneumáticos'),
                    TipoManutencao(nome='Lubrificação', descricao='Lubrificação de máquinas e equipamentos'),
                    TipoManutencao(nome='Limpeza', descricao='Limpeza e higiene de equipamentos'),
                ]
                
                for tipo in tipos_padrao:
                    db.session.add(tipo)
                
                db.session.commit()
                print(f"✅ {len(tipos_padrao)} tipos de manutenção criados como padrão")
            
            print("\n📋 Resumo:")
            print(f"  - Tipos de Manutenção: {TipoManutencao.query.count()}")
            print(f"  - Modelos de Preventiva: {ModeloPreventiva.query.count()}")
            print(f"  - Itens de Preventiva: {ItemPreventiva.query.count()}")
            print(f"  - Execuções de Preventiva: {ExecutaoPreventiva.query.count()}")
            print(f"  - Respostas de Itens: {RespostaItemPreventiva.query.count()}")
            
            print("\n✨ Manutenção Preventiva pronta para uso!")
            print("   Próximas etapas:")
            print("   1. Acesse: http://localhost:5000/preventiva/tipos-manutencao")
            print("   2. Crie um modelo de preventiva")
            print("   3. Adicione itens ao checklist")
            print("   4. Crie execuções e registre as respostas")
        
        except Exception as e:
            print(f"❌ Erro ao criar tabelas: {str(e)}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    criar_tabelas()
