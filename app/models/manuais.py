import uuid
from app.models.user import db
from app.utils.timezone import agora


class ManualManutencao(db.Model):
    __tablename__ = 'manuais_manutencao'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    setor = db.Column(db.String(50), nullable=False, index=True)
    nome = db.Column(db.Text, nullable=False)
    descricao = db.Column(db.Text)
    arquivo_nome = db.Column(db.Text, nullable=False)
    arquivo_tipo = db.Column(db.Text, nullable=False)
    arquivo_caminho = db.Column(db.Text, nullable=False)
    qr_caminho = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)

    def to_dict(self):
        return {
            'id': self.id,
            'setor': self.setor,
            'nome': self.nome,
            'descricao': self.descricao,
            'arquivo_nome': self.arquivo_nome,
            'arquivo_tipo': self.arquivo_tipo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
        }
