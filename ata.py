from datetime import datetime
from app.models.user import db
from app.utils.timezone import agora

class Ata(db.Model):
    """Modelo de Ata para registro de observações diárias da produção."""
    __tablename__ = 'atas_polijuta'
    
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, nullable=False)
    turno = db.Column(db.String(1), nullable=False)  # A, B ou C
    assistente = db.Column(db.String(100), nullable=False)
    tecelagem = db.Column(db.Text)
    impressao = db.Column(db.Text)
    acabamento = db.Column(db.Text)
    bpf = db.Column(db.Text)
    responsavel = db.Column(db.String(100))
    assinatura_tecelagem = db.Column(db.Text)
    assinatura_impressao = db.Column(db.Text)
    assinatura_acabamento = db.Column(db.Text)
    assinatura_bpf = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    def to_dict(self):
        """Converte o objeto Ata para dicionário."""
        return {
            'id': self.id,
            'data': self.data.isoformat() if self.data else None,
            'turno': self.turno,
            'assistente': self.assistente,
            'tecelagem': self.tecelagem,
            'impressao': self.impressao,
            'acabamento': self.acabamento,
            'bpf': self.bpf,
            'responsavel': self.responsavel,
            'assinatura_tecelagem': self.assinatura_tecelagem,
            'assinatura_impressao': self.assinatura_impressao,
            'assinatura_acabamento': self.assinatura_acabamento,
            'assinatura_bpf': self.assinatura_bpf,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }
    
    def __repr__(self):
        return f'<Ata Polijuta {self.data} - Turno {self.turno}>'


class AtaSupra(db.Model):
    """Modelo de Ata Supra para registro de observações diárias da produção."""
    __tablename__ = 'atas_supra'
    
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, nullable=False)
    turno = db.Column(db.String(1), nullable=False)  # A, B ou C
    assistente = db.Column(db.String(100), nullable=False)
    tecelagem = db.Column(db.Text)
    extrusao_pe = db.Column(db.Text)
    extrusao_pp = db.Column(db.Text)
    corte_solda = db.Column(db.Text)
    corte_acessorios = db.Column(db.Text)
    carimbadeira = db.Column(db.Text)
    acabamento = db.Column(db.Text)
    bpf = db.Column(db.Text)
    responsavel_producao_1 = db.Column(db.String(100))
    responsavel_producao_2 = db.Column(db.String(100))
    gerente_producao = db.Column(db.String(100))
    responsavel_qualidade = db.Column(db.String(100))
    assinatura_tecelagem = db.Column(db.Text)
    assinatura_extrusao_pe = db.Column(db.Text)
    assinatura_extrusao_pp = db.Column(db.Text)
    assinatura_corte_solda = db.Column(db.Text)
    assinatura_corte_acessorios = db.Column(db.Text)
    assinatura_carimbadeira = db.Column(db.Text)
    assinatura_acabamento = db.Column(db.Text)
    assinatura_bpf = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    def to_dict(self):
        """Converte o objeto AtaSupra para dicionário."""
        return {
            'id': self.id,
            'data': self.data.isoformat() if self.data else None,
            'turno': self.turno,
            'assistente': self.assistente,
            'tecelagem': self.tecelagem,
            'extrusao_pe': self.extrusao_pe,
            'extrusao_pp': self.extrusao_pp,
            'corte_solda': self.corte_solda,
            'corte_acessorios': self.corte_acessorios,
            'carimbadeira': self.carimbadeira,
            'acabamento': self.acabamento,
            'bpf': self.bpf,
            'responsavel_producao_1': self.responsavel_producao_1,
            'responsavel_producao_2': self.responsavel_producao_2,
            'gerente_producao': self.gerente_producao,
            'responsavel_qualidade': self.responsavel_qualidade,
            'assinatura_tecelagem': self.assinatura_tecelagem,
            'assinatura_extrusao_pe': self.assinatura_extrusao_pe,
            'assinatura_extrusao_pp': self.assinatura_extrusao_pp,
            'assinatura_corte_solda': self.assinatura_corte_solda,
            'assinatura_corte_acessorios': self.assinatura_corte_acessorios,
            'assinatura_carimbadeira': self.assinatura_carimbadeira,
            'assinatura_acabamento': self.assinatura_acabamento,
            'assinatura_bpf': self.assinatura_bpf,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }
    
    def __repr__(self):
        return f'<Ata Supra {self.data} - Turno {self.turno}>'


class AtaRafibag(db.Model):
    """Modelo de Ata Rafibag para registro de observações diárias da produção."""
    __tablename__ = 'atas_rafibag'

    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, nullable=False)
    turno = db.Column(db.String(1), nullable=False)  # A, B ou C
    assistente = db.Column(db.String(100), nullable=False)
    # Campos legados (mantidos para histórico)
    tecelagem = db.Column(db.Text)
    impressao = db.Column(db.Text)
    acabamento = db.Column(db.Text)
    # Novos campos
    corte_corpo = db.Column(db.Text)
    corte_acessorios = db.Column(db.Text)
    corte_alca = db.Column(db.Text)
    corte_trava = db.Column(db.Text)
    bpf = db.Column(db.Text)
    responsavel = db.Column(db.String(100))
    assinatura_corte_corpo = db.Column(db.Text)
    assinatura_corte_acessorios = db.Column(db.Text)
    assinatura_corte_alca = db.Column(db.Text)
    assinatura_corte_trava = db.Column(db.Text)
    assinatura_bpf = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    def to_dict(self):
        """Converte o objeto AtaRafibag para dicionário."""
        return {
            'id': self.id,
            'data': self.data.isoformat() if self.data else None,
            'turno': self.turno,
            'assistente': self.assistente,
            'corte_corpo': self.corte_corpo,
            'corte_acessorios': self.corte_acessorios,
            'corte_alca': self.corte_alca,
            'corte_trava': self.corte_trava,
            'bpf': self.bpf,
            'responsavel': self.responsavel,
            'assinatura_corte_corpo': self.assinatura_corte_corpo,
            'assinatura_corte_acessorios': self.assinatura_corte_acessorios,
            'assinatura_corte_alca': self.assinatura_corte_alca,
            'assinatura_corte_trava': self.assinatura_corte_trava,
            'assinatura_bpf': self.assinatura_bpf,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }

    def __repr__(self):
        return f'<Ata Rafibag {self.data} - Turno {self.turno}>'


class AtaSeguranca(db.Model):
    """Ata de Segurança do Trabalho — Polijuta."""
    __tablename__ = 'atas_seguranca'

    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, nullable=False)
    turno = db.Column(db.String(1), nullable=False)
    responsavel = db.Column(db.String(100), nullable=False)
    extrusao = db.Column(db.Text)
    tecelagem_leve = db.Column(db.Text)
    tecelagem_bag = db.Column(db.Text)
    impressao = db.Column(db.Text)
    acabamento = db.Column(db.Text)
    expedicao = db.Column(db.Text)
    assinatura_extrusao = db.Column(db.Text)
    assinatura_tecelagem_leve = db.Column(db.Text)
    assinatura_tecelagem_bag = db.Column(db.Text)
    assinatura_impressao = db.Column(db.Text)
    assinatura_acabamento = db.Column(db.Text)
    assinatura_expedicao = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    def to_dict(self):
        return {
            'id': self.id,
            'data': self.data.isoformat() if self.data else None,
            'turno': self.turno,
            'responsavel': self.responsavel,
            'extrusao': self.extrusao,
            'tecelagem_leve': self.tecelagem_leve,
            'tecelagem_bag': self.tecelagem_bag,
            'impressao': self.impressao,
            'acabamento': self.acabamento,
            'expedicao': self.expedicao,
            'assinatura_extrusao': self.assinatura_extrusao,
            'assinatura_tecelagem_leve': self.assinatura_tecelagem_leve,
            'assinatura_tecelagem_bag': self.assinatura_tecelagem_bag,
            'assinatura_impressao': self.assinatura_impressao,
            'assinatura_acabamento': self.assinatura_acabamento,
            'assinatura_expedicao': self.assinatura_expedicao,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None,
        }

    def __repr__(self):
        return f'<AtaSeguranca {self.data} - Turno {self.turno}>'


class AtaSegurancaRafibag(db.Model):
    """Ata de Segurança do Trabalho — Rafibag."""
    __tablename__ = 'atas_seguranca_rafibag'

    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.Date, nullable=False)
    turno = db.Column(db.String(1), nullable=False)
    responsavel = db.Column(db.String(100), nullable=False)
    extrusao = db.Column(db.Text)
    tecelagem_leve = db.Column(db.Text)
    tecelagem_bag = db.Column(db.Text)
    impressao = db.Column(db.Text)
    acabamento = db.Column(db.Text)
    expedicao = db.Column(db.Text)
    assinatura_extrusao = db.Column(db.Text)
    assinatura_tecelagem_leve = db.Column(db.Text)
    assinatura_tecelagem_bag = db.Column(db.Text)
    assinatura_impressao = db.Column(db.Text)
    assinatura_acabamento = db.Column(db.Text)
    assinatura_expedicao = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    def to_dict(self):
        return {
            'id': self.id,
            'data': self.data.isoformat() if self.data else None,
            'turno': self.turno,
            'responsavel': self.responsavel,
            'extrusao': self.extrusao,
            'tecelagem_leve': self.tecelagem_leve,
            'tecelagem_bag': self.tecelagem_bag,
            'impressao': self.impressao,
            'acabamento': self.acabamento,
            'expedicao': self.expedicao,
            'assinatura_extrusao': self.assinatura_extrusao,
            'assinatura_tecelagem_leve': self.assinatura_tecelagem_leve,
            'assinatura_tecelagem_bag': self.assinatura_tecelagem_bag,
            'assinatura_impressao': self.assinatura_impressao,
            'assinatura_acabamento': self.assinatura_acabamento,
            'assinatura_expedicao': self.assinatura_expedicao,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None,
        }

    def __repr__(self):
        return f'<AtaSegurancaRafibag {self.data} - Turno {self.turno}>'
