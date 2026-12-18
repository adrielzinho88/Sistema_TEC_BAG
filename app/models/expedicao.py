from datetime import datetime
import json
from app.models.user import db
from app.utils.timezone import agora


class ExpedicaoChecklist(db.Model):
    __tablename__ = 'expedicao_checklists'

    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer, nullable=True)
    motorista_nome = db.Column(db.String(250))
    transportadora = db.Column(db.String(250))
    inicio_carregamento = db.Column(db.DateTime, nullable=True)
    lacres = db.Column(db.Boolean, default=False)
    peso = db.Column(db.Boolean, default=False)
    etiqueta = db.Column(db.Boolean, default=False)
    documentos = db.Column(db.Boolean, default=False)
    paletizacao = db.Column(db.Boolean, default=False)
    carga_segura = db.Column(db.Boolean, default=False)
    etapa = db.Column(db.String(20), default='primeira')
    itens = db.Column(db.Text)
    observacoes = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    def to_dict(self):
        parsed_items = {}
        if self.itens:
            try:
                parsed_items = json.loads(self.itens)
            except Exception:
                parsed_items = {}

        return {
            'id': self.id,
            'data': self.data.isoformat() if self.data else None,
            'usuario_id': self.usuario_id,
            'motorista_nome': self.motorista_nome,
            'transportadora': self.transportadora,
            'inicio_carregamento': self.inicio_carregamento.isoformat() if self.inicio_carregamento else None,
            'lacres': bool(self.lacres),
            'peso': bool(self.peso),
            'etiqueta': bool(self.etiqueta),
            'documentos': bool(self.documentos),
            'paletizacao': bool(self.paletizacao),
            'carga_segura': bool(self.carga_segura),
            'etapa': self.etapa or 'primeira',
            'itens': parsed_items,
            'observacoes': self.observacoes,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None,
        }

    def __repr__(self):
        return f'<ExpedicaoChecklist {self.id} - {self.data}>'
