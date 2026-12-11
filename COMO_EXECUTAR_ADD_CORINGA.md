"""
Execute este script para adicionar a coluna coringa:
python -c "from app import create_app, db; from sqlalchemy import text; app = create_app(); app.app_context().push(); db.session.execute(text('ALTER TABLE leituras_contador ADD COLUMN IF NOT EXISTS coringa VARCHAR(100)')); db.session.commit(); print('Coluna coringa adicionada com sucesso!')"
"""
