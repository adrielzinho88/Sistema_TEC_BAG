import json
from app.models.user import db


class CadastroEPI(db.Model):
    __tablename__ = 'cadastro_epi'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    marca = db.Column(db.String(150), nullable=True)
    modelo = db.Column(db.String(150), nullable=True)
    tamanho = db.Column(db.String(50), nullable=True)
    numero_ca = db.Column(db.String(50), nullable=True)
    ca_validade = db.Column(db.Date, nullable=True)
    codigo_interno = db.Column(db.String(100), nullable=True)
    data_aquisicao = db.Column(db.Date, nullable=True)
    vida_util = db.Column(db.Integer, nullable=True)
    descricao = db.Column(db.Text, nullable=True)
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    criado_em = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'marca': self.marca or '',
            'modelo': self.modelo or '',
            'tamanho': self.tamanho or '',
            'tamanhos': [t.strip() for t in (self.tamanho or '').split(',') if t.strip()],
            'numero_ca': self.numero_ca or '',
            'ca_validade': self.ca_validade.strftime('%Y-%m-%d') if self.ca_validade else '',
            'ca_validade_fmt': self.ca_validade.strftime('%d/%m/%Y') if self.ca_validade else '',
            'codigo_interno': self.codigo_interno or '',
            'data_aquisicao': self.data_aquisicao.strftime('%d/%m/%Y') if self.data_aquisicao else '',
            'vida_util': self.vida_util or '',
            'descricao': self.descricao or '',
            'ativo': self.ativo,
            'criado_em': self.criado_em.strftime('%d/%m/%Y') if self.criado_em else '',
        }


def _parse_epis(epi_descricao):
    if not epi_descricao:
        return []
    try:
        if epi_descricao.startswith('['):
            return json.loads(epi_descricao)
    except Exception:
        pass
    return [epi_descricao]


class SolicitacaoEPI(db.Model):
    __tablename__ = 'solicitacoes_epi'

    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, nullable=False)
    solicitante = db.Column(db.String(150), nullable=False)
    user_id = db.Column(db.Integer, nullable=True)
    colaborador = db.Column(db.String(150), nullable=True)
    epi_descricao = db.Column(db.Text, nullable=False)
    quantidade = db.Column(db.Integer, nullable=False, default=1)
    setor = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Pendente')
    data_solicitacao = db.Column(db.Date, nullable=False)
    hora_solicitacao = db.Column(db.String(10), nullable=True)
    observacoes = db.Column(db.Text, nullable=True)
    assinatura = db.Column(db.Text, nullable=True)
    foto_liberacao = db.Column(db.Text, nullable=True)
    data_liberacao = db.Column(db.Date, nullable=True)
    hora_liberacao = db.Column(db.String(10), nullable=True)
    liberado_por = db.Column(db.String(150), nullable=True)
    observacoes_liberacao = db.Column(db.Text, nullable=True)
    criado_em = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        epis = _parse_epis(self.epi_descricao)
        return {
            'id': self.id,
            'numero': self.numero,
            'solicitante': self.solicitante,
            'user_id': self.user_id,
            'colaborador': self.colaborador or '',
            'epi_descricao': self.epi_descricao,
            'epis': epis,
            'quantidade': self.quantidade,
            'setor': self.setor or '',
            'status': self.status,
            'data_solicitacao': self.data_solicitacao.strftime('%Y-%m-%d') if self.data_solicitacao else None,
            'data': self.data_solicitacao.strftime('%d/%m/%Y') if self.data_solicitacao else '',
            'hora_solicitacao': self.hora_solicitacao or '',
            'observacoes': self.observacoes or '',
            'assinatura': bool(self.assinatura),
            'foto_liberacao': bool(self.foto_liberacao),
            'data_liberacao': self.data_liberacao.strftime('%d/%m/%Y') if self.data_liberacao else '',
            'hora_liberacao': self.hora_liberacao or '',
            'liberado_por': self.liberado_por or '',
            'observacoes_liberacao': self.observacoes_liberacao or '',
        }
    