# -*- coding: utf-8 -*-
"""
Script para fazer demo local com SQLite (para teste sem PostgreSQL)
Este é apenas para fins de demonstração e teste local.
Para produção, use PostgreSQL conforme documentado.
"""

import os
import sys
from pathlib import Path

# Adicionar o diretório do projeto ao path
PROJECT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_DIR))

# Configurar DATABASE_URL para SQLite (apenas para teste)
os.environ['DATABASE_URL'] = 'sqlite:///./test_preventiva.db'
os.environ['FLASK_ENV'] = 'development'
os.environ['FLASK_DEBUG'] = '1'

from app import create_app
from app.models.user import db
from app.models.preventivas import TipoManutencao, ModeloPreventiva

def criar_database_teste():
    """Criar banco de dados SQLite e inserir dados de teste"""
    app = create_app('development')
    
    with app.app_context():
        # Criar tabelas
        print("[*] Criando tabelas...")
        db.create_all()
        print("[OK] Tabelas criadas com sucesso!")
        
        # Verificar se já tem dados
        if TipoManutencao.query.count() == 0:
            print("\n[*] Inserindo tipos de manutenção padrão...")
            
            tipos = [
                TipoManutencao(nome='Eletrica', descricao='Manutencao de sistemas eletricos', ativo=True),
                TipoManutencao(nome='Mecanica', descricao='Manutencao de partes mecanicas', ativo=True),
                TipoManutencao(nome='Hidraulica', descricao='Manutencao de sistemas hidraulicos', ativo=True),
                TipoManutencao(nome='Ar Comprimido', descricao='Manutencao de compressores e linhas', ativo=True),
                TipoManutencao(nome='Seguranca Industrial', descricao='Verificacoes de seguranca', ativo=True),
                TipoManutencao(nome='Outros', descricao='Outras manutencoes', ativo=True),
            ]
            
            for tipo in tipos:
                db.session.add(tipo)
            
            db.session.commit()
            print("[OK] {} tipos de manutencao inseridos!".format(len(tipos)))
        
        print("\n[DB] Resumo do banco:")
        print("     * Tipos de Manutencao: {}".format(TipoManutencao.query.count()))
        print("     * Modelos: {}".format(ModeloPreventiva.query.count()))
        
        return app

if __name__ == '__main__':
    print("\n========================================================")
    print("     TESTE LOCAL - Sistema de Preventivas (SQLite)      ")
    print("========================================================\n")
    
    try:
        app = criar_database_teste()
        
        print("\n[RUN] Iniciando Flask em http://localhost:5000")
        print("[URL] Acesso: http://localhost:5000/preventiva/modelos")
        print("\n[TIP] Pressione CTRL+C para parar\n")
        
        app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
        
    except Exception as e:
        print("\n[ERR] Erro: {}".format(e))
        import traceback
        traceback.print_exc()
        sys.exit(1)
