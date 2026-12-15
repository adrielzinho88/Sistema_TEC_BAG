from app.models.user import db
from datetime import datetime, date
from app.utils.timezone import agora


class MaquinaAcabamento(db.Model):
    """Modelo para máquinas do setor de Acabamento"""
    __tablename__ = 'maquinas_acabamento'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    setor = db.Column(db.String(100), nullable=True)  # Setor dentro de Acabamento
    tipo = db.Column(db.String(50))  # Cortadeira, Costura, Impressão, etc.
    capacidade_hora = db.Column(db.Numeric(8, 2))  # unidades por hora
    meta_diaria = db.Column(db.Numeric(10, 2))  # meta de produção diária
    status = db.Column(db.String(30), default='Operando')  # Operando, Parada, Manutenção
    observacoes = db.Column(db.Text)
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    
    def __repr__(self):
        return f'<MaquinaAcabamento {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'setor': self.setor,
            'tipo': self.tipo,
            'capacidade_hora': float(self.capacidade_hora) if self.capacidade_hora else None,
            'meta_diaria': float(self.meta_diaria) if self.meta_diaria else None,
            'status': self.status,
            'observacoes': self.observacoes,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None
        }


class FuncionarioAcabamento(db.Model):
    """Modelo para funcionários do setor de Acabamento"""
    __tablename__ = 'funcionarios_acabamento'
    
    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    turno = db.Column(db.String(50))
    funcao = db.Column(db.String(80))  # Cortador, Costureiro, Operador de Impressão, etc.
    setor = db.Column(db.String(30), default='ACABAMENTO')
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    
    # Campos de treinamento
    em_treinamento = db.Column(db.Boolean, default=False)
    data_inicio_treinamento = db.Column(db.DateTime, nullable=True)
    
    # Relação OPCIONAL com User (nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    user = db.relationship('User', backref=db.backref('funcionario_acabamento', uselist=False), foreign_keys=[user_id])

    def __repr__(self):
        return f'<FuncionarioAcabamento {self.nome_completo}>'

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


class LancamentoAcabamento(db.Model):
    """Modelo para lançamentos de produção no setor de Acabamento"""
    __tablename__ = 'lancamentos_acabamento'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Dados da máquina e operador
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_acabamento.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_acabamento.id'), nullable=True)
    funcionario_nome = db.Column(db.String(100))  # Nome do operador (redundância para histórico)
    
    # Dados temporais
    data_lancamento = db.Column(db.Date, nullable=False)
    hora_lancamento = db.Column(db.Time, nullable=True)
    turno = db.Column(db.String(20), nullable=False)
    data_hora_registro = db.Column(db.DateTime, default=agora)
    
    # Dados de produção
    quantidade_produzida = db.Column(db.Numeric(12, 2), nullable=False)  # unidades produzidas
    unidade_medida = db.Column(db.String(20), default='unidades')  # unidades, peças, kg, etc.
    tipo_produto = db.Column(db.String(100))  # Tipo de produto trabalhado
    lote = db.Column(db.String(50))  # Número do lote se aplicável
    
    # Meta e eficiência
    meta_producao = db.Column(db.Numeric(12, 2))  # meta do turno
    eficiencia = db.Column(db.Numeric(5, 2))  # % de eficiência calculada
    
    # Controle de qualidade
    quantidade_refugo = db.Column(db.Numeric(12, 2), default=0)  # refugo gerado
    quantidade_retrabalho = db.Column(db.Numeric(12, 2), default=0)  # itens retrabalho
    
    # Dados complementares
    observacoes = db.Column(db.Text)
    usuario_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    em_treinamento = db.Column(db.Boolean, default=False)  # Se o operador estava em treinamento
    ativo = db.Column(db.Boolean, default=True)
    
    # Relacionamentos
    maquina = db.relationship('MaquinaAcabamento', backref='lancamentos', lazy=True)
    funcionario = db.relationship('FuncionarioAcabamento', backref='lancamentos', lazy=True)
    usuario = db.relationship('User', foreign_keys=[usuario_id])
    
    def __repr__(self):
        return f'<LancamentoAcabamento Máquina:{self.maquina_id} Data:{self.data_lancamento}>'
    
    def calcular_eficiencia(self):
        """Calcula a eficiência baseada na quantidade produzida vs meta"""
        if self.meta_producao and self.meta_producao > 0:
            self.eficiencia = (self.quantidade_produzida / self.meta_producao) * 100
        else:
            self.eficiencia = 0
        return self.eficiencia
    
    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario_nome,
            'data_lancamento': self.data_lancamento.isoformat() if self.data_lancamento else None,
            'hora_lancamento': self.hora_lancamento.isoformat() if self.hora_lancamento else None,
            'turno': self.turno,
            'data_hora_registro': self.data_hora_registro.isoformat() if self.data_hora_registro else None,
            'quantidade_produzida': float(self.quantidade_produzida) if self.quantidade_produzida else 0,
            'unidade_medida': self.unidade_medida,
            'tipo_produto': self.tipo_produto,
            'lote': self.lote,
            'meta_producao': float(self.meta_producao) if self.meta_producao else None,
            'eficiencia': float(self.eficiencia) if self.eficiencia else 0,
            'quantidade_refugo': float(self.quantidade_refugo) if self.quantidade_refugo else 0,
            'quantidade_retrabalho': float(self.quantidade_retrabalho) if self.quantidade_retrabalho else 0,
            'observacoes': self.observacoes,
            'usuario_id': self.usuario_id,
            'em_treinamento': self.em_treinamento
        }
