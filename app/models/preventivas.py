"""
Modelos para Gestão Integrada de Manutenção Preventiva
Suporta múltiplos setores (Elétrica, Mecânica, Hidráulica, etc)
"""

from app.models.user import db
from datetime import datetime
from decimal import Decimal
from app.utils.timezone import agora, hoje


class TipoManutencao(db.Model):
    """Tipos de manutenção (Elétrica, Mecânica, Hidráulica, etc)"""
    __tablename__ = 'tipos_manutencao'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)  # Ex: Elétrica, Mecânica
    descricao = db.Column(db.Text)
    setor = db.Column(db.String(50))  # Polijuta, Rafibag, Supra, etc
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    
    def __repr__(self):
        return f'<TipoManutencao {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'descricao': self.descricao,
            'setor': self.setor,
            'ativo': self.ativo
        }


class ModeloPreventiva(db.Model):
    """Modelo/Checklist de preventiva (reutilizável)"""
    __tablename__ = 'modelos_preventiva'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)  # Ex: RQ10.004
    titulo = db.Column(db.String(200), nullable=False)  # Ex: Controle de Execução - Botoeiras e motores
    descricao = db.Column(db.Text)
    tipo_manutencao_id = db.Column(db.Integer, db.ForeignKey('tipos_manutencao.id'), nullable=False)
    setor = db.Column(db.String(50), nullable=False)  # Polijuta, Rafibag, Supra, etc
    
    # Intervalo e frequência
    intervalo_dias = db.Column(db.Integer)  # Quantos dias para a próxima preventiva
    intervalo_horas = db.Column(db.Integer)  # Quantas horas de operação
    intervalo_ciclos = db.Column(db.Integer)  # Quantos ciclos de máquina
    
    # Dados de responsabilidade
    responsavel_padrao = db.Column(db.String(100))  # Nome do responsável padrão
    duracao_estimada_minutos = db.Column(db.Integer)  # Tempo estimado de execução
    
    # Versão
    versao = db.Column(db.String(20), default='1.0')
    ativo = db.Column(db.Boolean, default=True)
    
    # Auditoria
    criado_por = db.Column(db.String(100))
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_por = db.Column(db.String(100))
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    # Relacionamentos
    tipo_manutencao = db.relationship('TipoManutencao', backref='modelos_preventiva')
    itens = db.relationship('ItemPreventiva', backref='modelo', lazy=True, cascade='all, delete-orphan')
    execucoes = db.relationship('ExecutaoPreventiva', backref=db.backref('modelo_prev', uselist=False), lazy=True)
    
    def __repr__(self):
        return f'<ModeloPreventiva {self.codigo} - {self.titulo}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'titulo': self.titulo,
            'descricao': self.descricao,
            'tipo_manutencao_id': self.tipo_manutencao_id,
            'tipo_manutencao': self.tipo_manutencao.nome if self.tipo_manutencao else None,
            'setor': self.setor,
            'intervalo_dias': self.intervalo_dias,
            'intervalo_horas': self.intervalo_horas,
            'intervalo_ciclos': self.intervalo_ciclos,
            'responsavel_padrao': self.responsavel_padrao,
            'duracao_estimada_minutos': self.duracao_estimada_minutos,
            'versao': self.versao,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }


class ItemPreventiva(db.Model):
    """Item/Linha do checklist de preventiva"""
    __tablename__ = 'itens_preventiva'
    
    id = db.Column(db.Integer, primary_key=True)
    modelo_id = db.Column(db.Integer, db.ForeignKey('modelos_preventiva.id'), nullable=False)
    
    # Número e descrição do item
    numero_item = db.Column(db.String(20))  # Ex: 1, 2.1, 3.2.1
    descricao = db.Column(db.String(500), nullable=False)
    observacoes = db.Column(db.Text)
    
    # Tipo de resposta esperada
    tipo_resposta = db.Column(db.String(50), default='SIM_NAO')  # SIM_NAO, VALOR_NUMERICO, TEMPERATURA, LIVRE, N_A
    unidade = db.Column(db.String(20))  # °C, rpm, V, A, etc
    valor_minimo = db.Column(db.Numeric(10, 2))
    valor_maximo = db.Column(db.Numeric(10, 2))
    valor_nominal = db.Column(db.Numeric(10, 2))
    
    # Ordem de exibição
    ordem = db.Column(db.Integer, default=0)
    ativo = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<ItemPreventiva {self.numero_item} - {self.descricao[:50]}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'modelo_id': self.modelo_id,
            'numero_item': self.numero_item,
            'descricao': self.descricao,
            'observacoes': self.observacoes,
            'tipo_resposta': self.tipo_resposta,
            'unidade': self.unidade,
            'valor_minimo': float(self.valor_minimo) if self.valor_minimo else None,
            'valor_maximo': float(self.valor_maximo) if self.valor_maximo else None,
            'valor_nominal': float(self.valor_nominal) if self.valor_nominal else None,
            'ordem': self.ordem,
            'ativo': self.ativo
        }


class ExecutaoPreventiva(db.Model):
    """Execução de uma preventiva (registro de quando foi executada)"""
    __tablename__ = 'execucoes_preventiva'
    
    id = db.Column(db.Integer, primary_key=True)
    modelo_id = db.Column(db.Integer, db.ForeignKey('modelos_preventiva.id'), nullable=False)
    
    # Ordem de Serviço
    numero_os = db.Column(db.String(50), unique=True, nullable=False)
    
    # Datas e planejamento
    data_planejamento = db.Column(db.Date, nullable=False)
    data_execucao = db.Column(db.Date)
    hora_inicio = db.Column(db.Time)
    hora_fim = db.Column(db.Time)
    duracao_minutos = db.Column(db.Integer)
    dias_de_atraso = db.Column(db.Integer)  # Data execução - Data planejamento (pode ser negativo)
    
    # Responsáveis
    tecnico = db.Column(db.String(200))  # Técnico responsável
    supervisor = db.Column(db.String(200))  # Supervisor/Gerente
    
    # Status
    status = db.Column(db.String(20), default='Planejada')  # Planejada, Em Execução, Concluída, Cancelada
    justificativa_atraso = db.Column(db.Text)
    observacoes_gerais = db.Column(db.Text)
    
    # Conformidade geral
    em_conformidade = db.Column(db.Boolean)  # True se todos os itens passaram
    
    # Semana
    semana = db.Column(db.Integer)  # Número da semana ISO
    
    # Auditoria
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    # Relacionamentos
    modelo = db.relationship('ModeloPreventiva', backref='execucoes_registro')
    respostas_itens = db.relationship('RespostaItemPreventiva', backref='execucao_prev', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ExecutaoPreventiva OS{self.numero_os} - {self.status}>'
    
    def calcular_duracao(self):
        if self.hora_inicio and self.hora_fim:
            from datetime import datetime as dt
            inicio = dt.combine(hoje(), self.hora_inicio)
            fim = dt.combine(hoje(), self.hora_fim)
            if fim < inicio:
                fim = fim.replace(day=fim.day + 1)
            duracao = fim - inicio
            self.duracao_minutos = int(duracao.total_seconds() / 60)
        return self.duracao_minutos
    
    def calcular_dias_atraso(self):
        if self.data_execucao and self.data_planejamento:
            self.dias_de_atraso = (self.data_execucao - self.data_planejamento).days
        return self.dias_de_atraso
    
    def to_dict(self):
        return {
            'id': self.id,
            'modelo_id': self.modelo_id,
            'modelo_codigo': self.modelo.codigo if self.modelo else None,
            'numero_os': self.numero_os,
            'data_planejamento': self.data_planejamento.isoformat() if self.data_planejamento else None,
            'data_execucao': self.data_execucao.isoformat() if self.data_execucao else None,
            'hora_inicio': self.hora_inicio.isoformat() if self.hora_inicio else None,
            'hora_fim': self.hora_fim.isoformat() if self.hora_fim else None,
            'duracao_minutos': self.duracao_minutos,
            'dias_de_atraso': self.dias_de_atraso,
            'tecnico': self.tecnico,
            'supervisor': self.supervisor,
            'status': self.status,
            'justificativa_atraso': self.justificativa_atraso,
            'observacoes_gerais': self.observacoes_gerais,
            'em_conformidade': self.em_conformidade,
            'semana': self.semana,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }


class RespostaItemPreventiva(db.Model):
    """Resposta de um item na execução de uma preventiva"""
    __tablename__ = 'respostas_item_preventiva'
    
    id = db.Column(db.Integer, primary_key=True)
    execucao_id = db.Column(db.Integer, db.ForeignKey('execucoes_preventiva.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('itens_preventiva.id'), nullable=False)
    
    # Resposta registrada
    resposta = db.Column(db.String(500))  # Sim, Não, 72, 19.6, etc ou "X" (não aplicável)
    observacoes = db.Column(db.Text)
    
    # Conformidade do item
    em_conformidade = db.Column(db.Boolean)  # True se SIM, dentro da faixa, etc
    motivo_inconformidade = db.Column(db.Text)
    
    # Auditoria
    registrado_em = db.Column(db.DateTime, default=agora)
    
    # Relacionamentos
    execucao = db.relationship('ExecutaoPreventiva', backref='respostas_registro')
    item = db.relationship('ItemPreventiva', backref='respostas')
    
    def __repr__(self):
        return f'<RespostaItemPreventiva OS{self.execucao_id} - Item{self.item_id} = {self.resposta}>'
    
    def validar_conformidade(self):
        """Valida se a resposta atende aos critérios do item"""
        if not self.item:
            return None
        
        resposta_str = str(self.resposta).strip().upper()
        
        # Não aplicável
        if resposta_str == 'X' or resposta_str == 'N/A':
            self.em_conformidade = None
            return None
        
        # Tipo SIM/NÃO
        if self.item.tipo_resposta == 'SIM_NAO':
            self.em_conformidade = resposta_str in ['SIM', 'S', 'Y', 'YES', 'OK', 'CONFORME']
            return self.em_conformidade
        
        # Tipo Valor Numérico ou Temperatura
        if self.item.tipo_resposta in ['VALOR_NUMERICO', 'TEMPERATURA']:
            try:
                valor = float(self.resposta)
                if self.item.valor_minimo and self.item.valor_maximo:
                    self.em_conformidade = self.item.valor_minimo <= valor <= self.item.valor_maximo
                elif self.item.valor_minimo:
                    self.em_conformidade = valor >= self.item.valor_minimo
                elif self.item.valor_maximo:
                    self.em_conformidade = valor <= self.item.valor_maximo
                return self.em_conformidade
            except (ValueError, TypeError):
                self.em_conformidade = False
                self.motivo_inconformidade = 'Valor não numérico'
                return False
        
        # Tipo Livre - sempre conforme se preenchido
        if self.item.tipo_resposta == 'LIVRE':
            self.em_conformidade = bool(resposta_str)
            return self.em_conformidade
        
        return None
    
    def to_dict(self):
        return {
            'id': self.id,
            'execucao_id': self.execucao_id,
            'item_id': self.item_id,
            'numero_item': self.item.numero_item if self.item else None,
            'descricao_item': self.item.descricao if self.item else None,
            'resposta': self.resposta,
            'observacoes': self.observacoes,
            'em_conformidade': self.em_conformidade,
            'motivo_inconformidade': self.motivo_inconformidade,
            'registrado_em': self.registrado_em.isoformat() if self.registrado_em else None
        }


class Equipamento(db.Model):
    """Equipamentos/Máquinas que são mantidas"""
    __tablename__ = 'equipamentos'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)  # Ex: TEAR29, TEAR110
    nome = db.Column(db.String(200), nullable=False)  # Ex: Tecelagem 29
    descricao = db.Column(db.Text)
    setor = db.Column(db.String(50))  # Polijuta, Rafibag, Supra, etc
    tipo_equipamento = db.Column(db.String(100))  # Tear, Motor, Bobinador, etc
    localizacao = db.Column(db.String(200))
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    
    # Relacionamentos
    atividades = db.relationship('AtividadePreventiva', backref='equipamento', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Equipamento {self.codigo} - {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'descricao': self.descricao,
            'setor': self.setor,
            'tipo_equipamento': self.tipo_equipamento,
            'localizacao': self.localizacao,
            'ativo': self.ativo
        }


class AtividadePreventiva(db.Model):
    """Atividades específicas de manutenção para um equipamento em um modelo"""
    __tablename__ = 'atividades_preventiva'
    
    id = db.Column(db.Integer, primary_key=True)
    modelo_id = db.Column(db.Integer, db.ForeignKey('modelos_preventiva.id'), nullable=False)
    equipamento_id = db.Column(db.Integer, db.ForeignKey('equipamentos.id'), nullable=False)
    
    # Código e descrição da atividade
    codigo_atividade = db.Column(db.String(50), nullable=False)  # Ex: 0010, 0020, etc
    descricao = db.Column(db.String(500), nullable=False)  # Ex: Inspeção e regulagem das botoeiras eletrônicas
    
    # Ordem de execução
    ordem = db.Column(db.Integer, default=0)
    
    # Status
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    
    # Relacionamentos
    modelo = db.relationship('ModeloPreventiva', backref='atividades_equipamentos')
    
    def __repr__(self):
        return f'<AtividadePreventiva {self.codigo_atividade} - {self.descricao[:30]}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'modelo_id': self.modelo_id,
            'equipamento_id': self.equipamento_id,
            'equipamento_codigo': self.equipamento.codigo if self.equipamento else None,
            'equipamento_nome': self.equipamento.nome if self.equipamento else None,
            'codigo_atividade': self.codigo_atividade,
            'descricao': self.descricao,
            'ordem': self.ordem,
            'ativo': self.ativo
        }

