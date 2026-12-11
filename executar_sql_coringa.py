"""
Script simples para adicionar coluna coringa na tabela leituras_contador
Executa SQL bruto usando a conexão do Flask
"""
import sys
import os

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db

def executar_migracao():
    """Executa a migração para adicionar a coluna coringa"""
    app = create_app()
    
    with app.app_context():
        try:
            # SQL para adicionar a coluna
            sql = "ALTER TABLE leituras_contador ADD COLUMN IF NOT EXISTS coringa VARCHAR(100);"
            
            print("Executando migração...")
            print(f"SQL: {sql}")
            
            # Executar SQL bruto
            db.session.execute(db.text(sql))
            db.session.commit()
            
            print("✓ Migração executada com sucesso!")
            print("✓ Coluna 'coringa' adicionada à tabela 'leituras_contador'")
            
            # Verificar se a coluna foi criada
            resultado = db.session.execute(db.text(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_name='leituras_contador' AND column_name='coringa'"
            ))
            
            if resultado.fetchone():
                print("✓ Confirmado: Coluna 'coringa' existe na tabela")
            else:
                print("⚠ Aviso: Não foi possível confirmar a criação da coluna")
                
        except Exception as e:
            print(f"✗ Erro ao executar migração: {e}")
            db.session.rollback()
            return False
            
    return True

if __name__ == '__main__':
    sucesso = executar_migracao()
    sys.exit(0 if sucesso else 1)
