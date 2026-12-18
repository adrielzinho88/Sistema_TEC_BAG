from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Modelo de Usuário para login no sistema.
    
    Importante: Nem todo usuário precisa ter um funcionário vinculado.
    Exemplos de usuários sem funcionário:
    - Administradores do sistema
    - Supervisores externos
    - Usuários de TI/Suporte
    
    A relação com Funcionario é opcional via backref 'funcionario'.
    """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), default='temp123')
    access_pages = db.Column(db.Text, default='[]')
    nome_completo = db.Column(db.String(150))
    turno = db.Column(db.String(50))
    funcao = db.Column(db.String(80))
    ativo = db.Column(db.Boolean, default=True)
    admin = db.Column(db.Boolean, default=False)
    ultimo_login = db.Column(db.DateTime)
    criado_em = db.Column(db.DateTime)
    notification_preference = db.relationship(
        'UserNotificationPreference',
        back_populates='user',
        uselist=False,
        cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nome_completo': self.nome_completo,
            'turno': self.turno,
            'funcao': self.funcao,
            'ativo': self.ativo,
            'admin': self.admin,
            'receive_machine_stop_notifications': bool(
                self.notification_preference
                and self.notification_preference.receive_machine_stop_notifications
            ),
            'access_pages': self.get_access_pages(),
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None
        }

    def get_access_pages(self):
        try:
            pages = json.loads(self.access_pages or '[]')
            return pages if isinstance(pages, list) else []
        except json.JSONDecodeError:
            return []

    def set_access_pages(self, pages):
        if pages is None:
            self.access_pages = '[]'
            return

        if isinstance(pages, list):
            self.access_pages = json.dumps(pages)
            return

        self.access_pages = '[]'

    def can_access(self, page_key):
        if self.admin:
            return True

        allowed = self.get_access_pages()
        if not allowed:
            return True

        return page_key in allowed

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        if not self.password_hash:
            return False

        try:
            if check_password_hash(self.password_hash, password):
                return True
        except (ValueError, TypeError):
            pass

        # Backward-compatible: allow legacy plain-text and upgrade on success.
        if self.password_hash == password:
            self.set_password(password)
            db.session.commit()
            return True

        return False


class UserNotificationPreference(db.Model):
    __tablename__ = 'user_notification_preferences'

    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), primary_key=True)
    receive_machine_stop_notifications = db.Column(db.Boolean, nullable=False, default=False)

    user = db.relationship('User', back_populates='notification_preference')
