from app.models.user import db
from app.models.funcionario import FuncionarioRafibag
from app.models.Tecelagem import MaquinaRafibag
from datetime import datetime, date
from app.utils.timezone import agora, hoje


class LancamentoCelulaCorte(db.Model):
    """Modelo para lançamentos de produção da Célula de Corte - RAFIBAG"""
    __tablename__ = 'lancamentos_celula_corte'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Dados temporais
    data_lancamento = db.Column(db.Date, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)  # ex: 08:00, 09:00, etc
    hora_fim = db.Column(db.Time, nullable=False)  # ex: 08:00, 09:00, etc
    turno = db.Column(db.String(20), nullable=False)  # Turno A, B ou C
    
    # Dados da máquina/setor
    maquina = db.Column(db.String(50), nullable=False)  # MAQ FLAP, MAQ 04, MAQ 02, CORPO, etc
    
    # Dados do operador
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_rafibag.id'), nullable=True)
    funcionario_nome = db.Column(db.String(100), nullable=False)  # Nome do operador
    
    # Operadores adicionais (para máquinas IMP 01, IMP 02, MAQ 01)
    funcionario2_id = db.Column(db.Integer, db.ForeignKey('funcionarios_rafibag.id'), nullable=True)
    funcionario2_nome = db.Column(db.String(100), nullable=True)
    funcionario3_id = db.Column(db.Integer, db.ForeignKey('funcionarios_rafibag.id'), nullable=True)
    funcionario3_nome = db.Column(db.String(100), nullable=True)
    
    # Dados de produção
    quantidade_produzida = db.Column(db.Numeric(12, 2), nullable=False, default=0)  # unidades produzidas na hora
    unidade_medida = db.Column(db.String(20), default='unidades')  # unidades, peças, kg, etc.
    tipo_produto = db.Column(db.String(100))  # Tipo de produto trabalhado
    lote = db.Column(db.String(50))  # Número do lote
    
    # Observações e controle
    observacoes = db.Column(db.Text)
    ativo = db.Column(db.Boolean, default=True)
    data_hora_registro = db.Column(db.DateTime, default=agora)
    usuario_registro = db.Column(db.String(100))  # Quem fez o registro
    
    # Relacionamentos
    funcionario = db.relationship('FuncionarioRafibag', foreign_keys=[funcionario_id], backref='lancamentos_celula_corte')
    funcionario2 = db.relationship('FuncionarioRafibag', foreign_keys=[funcionario2_id])
    funcionario3 = db.relationship('FuncionarioRafibag', foreign_keys=[funcionario3_id])
    
    def __repr__(self):
        return f'<LancamentoCelulaCorte {self.data_lancamento} {self.hora_inicio}-{self.hora_fim}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'data_lancamento': self.data_lancamento.isoformat() if self.data_lancamento else None,
            'hora_inicio': self.hora_inicio.strftime('%H:%M') if self.hora_inicio else None,
            'hora_fim': self.hora_fim.strftime('%H:%M') if self.hora_fim else None,
            'turno': self.turno,
            'maquina': self.maquina,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario_nome,
            'funcionario2_id': self.funcionario2_id,
            'funcionario2_nome': self.funcionario2_nome,
            'funcionario3_id': self.funcionario3_id,
            'funcionario3_nome': self.funcionario3_nome,
            'quantidade_produzida': float(self.quantidade_produzida) if self.quantidade_produzida else 0,
            'unidade_medida': self.unidade_medida,
            'tipo_produto': self.tipo_produto,
            'lote': self.lote,
            'observacoes': self.observacoes,
            'ativo': self.ativo,
            'data_hora_registro': self.data_hora_registro.isoformat() if self.data_hora_registro else None,
            'usuario_registro': self.usuario_registro
        }


class RefugoRafibag(db.Model):
    """Modelo para controle de refugos e não conformidades - RAFIBAG"""
    __tablename__ = 'refugos_rafibag'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Referência à máquina RAFIBAG
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_rafibag.id'), nullable=False)
    
    # Referência ao funcionário RAFIBAG (opcional)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_rafibag.id'), nullable=True)
    
    # Dados temporais
    data_refugo = db.Column(db.Date, nullable=False, default=hoje)
    hora_refugo = db.Column(db.String(5))  # HH:MM
    turno = db.Column(db.String(20))  # Turno A, B ou C
    
    # Dados do refugo
    tipo_produto = db.Column(db.String(100))  # Tipo de produto onde ocorreu o refugo
    tipo_defeito = db.Column(db.String(100), nullable=False)  # Tipo do defeito encontrado
    quantidade_metros = db.Column(db.Numeric(10, 2))  # Quantidade refugada em metros
    peso_kg = db.Column(db.Numeric(10, 2))  # Peso refugado em kg
    quantidade_unidades = db.Column(db.Numeric(10, 2))  # Quantidade em unidades/peças
    
    # Classificação
    gravidade = db.Column(db.String(20), default='MEDIA')  # BAIXA, MEDIA, ALTA, CRITICA
    
    # Descrições e ações
    descricao = db.Column(db.Text)  # Descrição detalhada do defeito
    causa_raiz = db.Column(db.Text)  # Causa raiz identificada
    acao_corretiva = db.Column(db.Text)  # Ação corretiva tomada
    acao_preventiva = db.Column(db.Text)  # Ação preventiva para evitar recorrência
    
    # Controle e rastreabilidade
    lote = db.Column(db.String(50))  # Lote do produto
    responsavel_analise = db.Column(db.String(100))  # Quem analisou o refugo
    data_registro = db.Column(db.DateTime, default=agora)
    usuario_registro = db.Column(db.String(100))  # Usuário que fez o registro
    ativo = db.Column(db.Boolean, default=True)
    
    # Relacionamentos
    maquina = db.relationship('MaquinaRafibag', backref='refugos')
    funcionario = db.relationship('FuncionarioRafibag', backref='refugos')
    
    def __repr__(self):
        return f'<RefugoRafibag {self.tipo_defeito} - {self.quantidade_metros or self.peso_kg or self.quantidade_unidades}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario.nome_completo if self.funcionario else None,
            'data_refugo': self.data_refugo.isoformat() if self.data_refugo else None,
            'hora_refugo': self.hora_refugo,
            'turno': self.turno,
            'tipo_produto': self.tipo_produto,
            'tipo_defeito': self.tipo_defeito,
            'quantidade_metros': float(self.quantidade_metros) if self.quantidade_metros else None,
            'peso_kg': float(self.peso_kg) if self.peso_kg else None,
            'quantidade_unidades': float(self.quantidade_unidades) if self.quantidade_unidades else None,
            'gravidade': self.gravidade,
            'descricao': self.descricao,
            'causa_raiz': self.causa_raiz,
            'acao_corretiva': self.acao_corretiva,
            'acao_preventiva': self.acao_preventiva,
            'lote': self.lote,
            'responsavel_analise': self.responsavel_analise,
            'data_registro': self.data_registro.isoformat() if self.data_registro else None,
            'usuario_registro': self.usuario_registro,
            'ativo': self.ativo
        }

