#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys

os.environ['DATABASE_URL'] = 'sqlite:///./test_preventiva.db'

from app import create_app
from app.models.user import db, User

app = create_app('development')

with app.app_context():
    # Verificar usuários
    users = User.query.all()
    print("[DB] Usuarios no banco: {}".format(len(users)))
    
    # Se não tiver ninguém, criar admin
    if len(users) == 0:
        print("[*] Criando usuario admin...")
        admin = User()
        admin.username = 'admin'
        admin.set_password('admin')
        admin.email = 'admin@test.local'
        admin.name = 'Administrador'
        admin.ativo = True
        db.session.add(admin)
        db.session.commit()
        print("[OK] Usuario criado: admin / admin")
    else:
        print("[OK] Usuarios ja existem")
        for u in users:
            print("     - {}".format(u.username))
