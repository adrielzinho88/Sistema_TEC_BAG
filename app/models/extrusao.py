from app.models.user import db
from datetime import datetime
from app.utils.timezone import agora


class MaterialExtrusao(db.Model):
    """Modelo para materiais de extrusão e suas conversões"""
    __tablename__ = 'materiais_extrusao'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=True)  # Campo legado - não mais utilizado
    nome = db.Column(db.String(150), nullable=False, unique=True)
    unidade_medida = db.Column(db.String(50), nullable=False)  # PACOTE, BAG, etc.
    peso_por_unidade = db.Column(db.Numeric(10, 3), nullable=False)  # KG por unidade
    tipo = db.Column(db.String(100))  # Tipo do material (resina, pigmento, etc.)
    observacoes = db.Column(db.Text)
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<MaterialExtrusao {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'unidade_medida': self.unidade_medida,
            'peso_por_unidade': float(self.peso_por_unidade) if self.peso_por_unidade else None,
            'tipo': self.tipo,
            'observacoes': self.observacoes,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }


class MaquinaExtrusao(db.Model):
    """Modelo para máquinas de extrusão"""
    __tablename__ = 'maquinas_extrusao'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)  # Maquina 1, Maquina 2, etc.
    nome = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(100))  # Tipo da extrusora
    capacidade_hora = db.Column(db.Numeric(10, 2))  # Capacidade por hora
    setor = db.Column(db.String(100), default='EXTRUSAO')
    status = db.Column(db.String(30), default='Operando')  # Operando, Parada, Manutenção
    observacoes = db.Column(db.Text)
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    
    def __repr__(self):
        return f'<MaquinaExtrusao {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'tipo': self.tipo,
            'capacidade_hora': float(self.capacidade_hora) if self.capacidade_hora else None,
            'setor': self.setor,
            'status': self.status,
            'observacoes': self.observacoes,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None
        }

class ControleConsumoExtrusao(db.Model):
    """Modelo para controle de consumo de materiais por turno (setor)"""
    __tablename__ = 'controle_consumo_extrusao'

    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_extrusao.id'), nullable=True)
    material_id = db.Column(db.Integer, db.ForeignKey('materiais_extrusao.id'), nullable=False)
    data = db.Column(db.Date, nullable=False)
    turno = db.Column(db.String(50), nullable=False)  # TURNO A, TURNO B, TURNO C
    responsavel = db.Column(db.String(100))  # Nome do responsável pelo turno
    
    # Campos de controle
    turno_anterior = db.Column(db.Numeric(10, 2), default=0)  # Saldo do turno anterior
    entrada_turno = db.Column(db.Numeric(10, 2), default=0)  # Quantidade que entrou no turno
    total = db.Column(db.Numeric(10, 2), default=0)  # turno_anterior + entrada_turno
    consumo = db.Column(db.Numeric(10, 2), default=0)  # Quantidade consumida
    limpeza = db.Column(db.Numeric(10, 2), default=0)  # Desconto de limpeza
    calculo_material = db.Column(db.Numeric(10, 2), default=0)  # Cálculo em KG baseado no material
    saldo = db.Column(db.Numeric(10, 2), default=0)  # total - consumo - limpeza
    
    observacoes = db.Column(db.Text)
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    # Relacionamentos
    maquina = db.relationship('MaquinaExtrusao', backref=db.backref('controles_consumo', lazy='dynamic'))
    material = db.relationship('MaterialExtrusao', backref=db.backref('controles_consumo', lazy='dynamic'))
    
    def __repr__(self):
        return f'<ControleConsumoExtrusao {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'material_id': self.material_id,
            'material_nome': self.material.nome if self.material else None,
            'data': self.data.isoformat() if self.data else None,
            'turno': self.turno,
            'responsavel': self.responsavel,
            'turno_anterior': float(self.turno_anterior) if self.turno_anterior else 0,
            'entrada_turno': float(self.entrada_turno) if self.entrada_turno else 0,
            'total': float(self.total) if self.total else 0,
            'consumo': float(self.consumo) if self.consumo else 0,
            'limpeza': float(self.limpeza) if self.limpeza else 0,
            'calculo_material': float(self.calculo_material) if self.calculo_material else 0,
            'saldo': float(self.saldo) if self.saldo else 0,
            'observacoes': self.observacoes,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }


class ResiduoExtrusao(db.Model):
    """Modelo para lançamentos de resíduo por máquina e turno - Extrusão"""
    __tablename__ = 'residuo_extrusao'

    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_extrusao.id'), nullable=True)
    data = db.Column(db.Date, nullable=False)
    turno = db.Column(db.String(20), nullable=False)          # A, B, C
    tipo_residuo = db.Column(db.String(100), nullable=False)  # branco, colorido, borra, etc.
    peso = db.Column(db.Numeric(10, 3), nullable=False)       # kg
    observacoes = db.Column(db.Text)
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    maquina = db.relationship('MaquinaExtrusao', backref=db.backref('residuos', lazy='dynamic'))

    def __repr__(self):
        return f'<ResiduoExtrusao {self.id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'data': self.data.isoformat() if self.data else None,
            'turno': self.turno,
            'tipo_residuo': self.tipo_residuo,
            'peso': float(self.peso) if self.peso else 0,
            'observacoes': self.observacoes,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None,
        }


class BloqueioFaltaPecas(db.Model):
    """Bloqueio de bobinadeira específica por falta de peças — Extrusão"""
    __tablename__ = 'bloqueios_falta_pecas'

    id             = db.Column(db.Integer, primary_key=True)
    numero_maquina = db.Column(db.Integer, nullable=False)       # 1, 2, 3, 5, 6
    lado           = db.Column(db.String(5), nullable=False)     # 'esq' | 'dir'
    posicao        = db.Column(db.Integer, nullable=False)       # 1-250
    codigo         = db.Column(db.String(10), nullable=False)    # 'A1', 'G3', etc.
    motivo         = db.Column(db.Text, nullable=False)          # peças faltantes
    responsavel    = db.Column(db.String(120), nullable=False)   # mecânico que registrou
    criado_em      = db.Column(db.DateTime, default=agora)
    resolvido_em   = db.Column(db.DateTime, nullable=True)
    resolvido_por  = db.Column(db.String(120), nullable=True)
    ativo          = db.Column(db.Boolean, default=True)         # True = bobinadeira bloqueada

    def to_dict(self):
        return {
            'id':             self.id,
            'numero_maquina': self.numero_maquina,
            'lado':           self.lado,
            'posicao':        self.posicao,
            'codigo':         self.codigo,
            'motivo':         self.motivo,
            'responsavel':    self.responsavel,
            'criado_em':      self.criado_em.isoformat() if self.criado_em else None,
            'resolvido_em':   self.resolvido_em.isoformat() if self.resolvido_em else None,
            'resolvido_por':  self.resolvido_por,
            'ativo':          self.ativo,
        }


class ManutencaoBobinadeira(db.Model):
    """Registros de paradas e problemas das bobinadeiras de extrusão.

    - tipo_ocorrencia = 'parada'  : registrado apenas após 2 min contínuos parada.
                                    fim é preenchido quando retorna a 'rodando'.
    - tipo_ocorrencia = 'problema': registrado imediatamente ao marcar 'ruim'.
                                    fim é preenchido quando o estado muda.
    """
    __tablename__ = 'manutencao_bobinadeiras'

    id               = db.Column(db.Integer, primary_key=True)
    numero_maquina   = db.Column(db.Integer, nullable=False)          # 1, 2, 3, 5, 6
    lado             = db.Column(db.String(5), nullable=False)         # 'esq' | 'dir'
    posicao          = db.Column(db.Integer, nullable=False)          # 1 – 250
    codigo           = db.Column(db.String(10), nullable=False)       # ex.: 'A1', 'G3'
    tipo_ocorrencia  = db.Column(db.String(10), nullable=False)       # 'parada' | 'problema'
    inicio           = db.Column(db.DateTime, nullable=False)
    fim              = db.Column(db.DateTime, nullable=True)          # NULL = em curso
    duracao_minutos  = db.Column(db.Numeric(10, 2), nullable=True)    # calculado ao finalizar
    responsavel      = db.Column(db.String(120), nullable=True)
    criado_em        = db.Column(db.DateTime, default=agora)

    def to_dict(self):
        return {
            'id':              self.id,
            'numero_maquina':  self.numero_maquina,
            'lado':            self.lado,
            'posicao':         self.posicao,
            'codigo':          self.codigo,
            'tipo_ocorrencia': self.tipo_ocorrencia,
            'inicio':          self.inicio.isoformat() if self.inicio else None,
            'fim':             self.fim.isoformat() if self.fim else None,
            'duracao_minutos': float(self.duracao_minutos) if self.duracao_minutos else None,
            'responsavel':     self.responsavel,
            'criado_em':       self.criado_em.isoformat() if self.criado_em else None,
        }
