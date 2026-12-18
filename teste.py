#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys

# IMPORTANTE: Definir DATABASE_URL ANTES de importar a app
os.environ['DATABASE_URL'] = 'sqlite:///./test_preventiva.db'
os.environ['FLASK_ENV'] = 'development'

from app import create_app
from app.models.user import db

print("=" * 60)
print("TESTE LOCAL - Sistema de Preventivas (SQLite)")
print("=" * 60)
print()

try:
    print("[1/3] Criando app...")
    app = create_app('development')
    print("[OK] App criada")
    
    print("[2/3] Criando tabelas...")
    with app.app_context():
        db.create_all()
    print("[OK] Tabelas criadas")
    
    print("[3/3] Iniciando Flask em http://127.0.0.1:5000")
    print()
    print("Digite CTRL+C para parar")
    print()
    
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    
except Exception as e:
    print("[ERR]", str(e))
    import traceback
    traceback.print_exc()
    sys.exit(1)
