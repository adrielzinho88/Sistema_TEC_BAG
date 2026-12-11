from datetime import datetime
from app.models.user import db
from app.utils.timezone import agora


class Funcionario(db.Model):
    __tablename__ = 'funcionarios_tec_bag'
    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    turno = db.Column(db.String(50))
    funcao = db.Column(db.String(80))
    setor = db.Column(db.String(30), default='TECELAGEM BAG')
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    
    # Campos de treinamento
    em_treinamento = db.Column(db.Boolean, default=False)
    data_inicio_treinamento = db.Column(db.DateTime, nullable=True)
    
    # Relação OPCIONAL com User (nullable=True)
    # Funcionário pode ou não ter usuário de login
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    user = db.relationship('User', backref=db.backref('funcionario', uselist=False), foreign_keys=[user_id])

    def __repr__(self):
        return f'<Funcionario {self.nome_completo}>'

    def to_dict(self):
        return {
            'id': self.id,
            'nome_completo': self.nome_completo,
            'email': self.email,
            'turno': self.turno,
            'funcao': self.funcao,
            'setor': self.setor,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'user_id': self.user_id,
            'tem_usuario': self.user_id is not None,
            'em_treinamento': self.em_treinamento,
            'data_inicio_treinamento': self.data_inicio_treinamento.isoformat() if self.data_inicio_treinamento else None
        }


class FuncionarioRafibag(db.Model):
    __tablename__ = 'funcionarios_rafibag'

    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(150), nullable=False)
    turno = db.Column(db.String(50))
    funcao = db.Column(db.String(80))
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)

    def __repr__(self):
        return f'<FuncionarioRafibag {self.nome_completo}>'

    def to_dict(self):
        return {
            'id': self.id,
            'nome_completo': self.nome_completo,
            'turno': self.turno,
            'funcao': self.funcao,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'setor': 'RAFIBAG'
        }
