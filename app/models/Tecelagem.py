from app.models.user import db
from datetime import datetime, date, timedelta
from decimal import Decimal
from app.utils.timezone import agora, hoje

class Produto(db.Model):
    __tablename__ = 'produtos'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    
    # Características físicas do tecido
    gramatura = db.Column(db.Numeric(8, 2))  # g/m²
    largura_nominal = db.Column(db.Numeric(6, 3))  # metros (largura padrão do tecido)
    tipo_fio = db.Column(db.String(50))  # Algodão, Poliéster, etc.
    densidade_urdume = db.Column(db.Integer)  # fios por cm
    densidade_trama = db.Column(db.Integer)  # fios por cm
    
    # Campos calculados (mantido para compatibilidade)
    peso_metro = db.Column(db.Numeric(8, 3))  # kg por metro (calculado: gramatura × largura / 1000)
    status = db.Column(db.String(20), default='Ativo')
    
    def __repr__(self):
        return f'<Produto {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'descricao': self.descricao,
            'gramatura': float(self.gramatura) if self.gramatura else None,
            'largura_nominal': float(self.largura_nominal) if self.largura_nominal else None,
            'tipo_fio': self.tipo_fio,
            'densidade_urdume': self.densidade_urdume,
            'densidade_trama': self.densidade_trama,
            'peso_metro': float(self.peso_metro) if self.peso_metro else None,
            'status': self.status
        }
    
    def calcular_peso_metro(self):
        """Calcula peso por metro baseado na gramatura e largura"""
        if self.gramatura and self.largura_nominal:
            # gramatura (g/m²) × largura (m) ÷ 1000 = kg/m
            self.peso_metro = (self.gramatura * self.largura_nominal) / 1000
        return self.peso_metro

class Maquina(db.Model):
    __tablename__ = 'maquinas_tec_bag'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    setor = db.Column(db.String(100), nullable=True)  # Setor onde a máquina está localizada
    
    # Tipo de tecido (principal classificação)
    tipo_maquina = db.Column(db.String(50), nullable=False)  # CORPO, FUNDO ou AMBOS
    tipos_suportados = db.Column(db.String(200))  # Novos tipos que a máquina pode produzir (ex: "CORPO 90,FUNDO,CORPO 100")
    gramaturas_suportadas = db.Column(db.String(200))  # Gramaturas que a máquina pode produzir (ex: "0.16,0.19,0.20")
    meta_diaria = db.Column(db.String(100))  # Meta de produção diária em KG (ex: "878" ou "548" ou "878,548")
    
    # Campos mantidos para compatibilidade (opcionais)
    largura_util = db.Column(db.Numeric(6, 3), default=1.0)  # metros (largura útil de tecelagem)
    velocidade_operacional = db.Column(db.Numeric(8, 2), default=1.0)  # metros/minuto (velocidade real de trabalho)
    eficiencia_padrao = db.Column(db.Numeric(5, 2), default=85.0)  # % eficiência padrão
    velocidade_maxima = db.Column(db.Numeric(8, 2))  # metros/minuto
    numero_quadros = db.Column(db.Integer)  # número de quadros da máquina
    
    # Capacidade calculada automaticamente
    capacidade_turno = db.Column(db.Numeric(8, 2))  # kg por turno (calculado)
    
    status = db.Column(db.String(30), default='Operando')  # Operando, Parada, Manutenção
    
    # Contador inicial da máquina (valor físico do contador quando a máquina foi cadastrada no sistema)
    contador_inicial = db.Column(db.Numeric(12, 3), default=0.0)  # metros - valor do contador físico da máquina ao iniciar registro
    
    ativo = db.Column(db.Boolean, default=True)
    
    # Relacionamentos
    # apontamentos = db.relationship('ApontamentoProducao', backref='maquina', lazy=True)  # Comentado - classe ApontamentoProducao não está em uso
    
    def __repr__(self):
        return f'<Maquina {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'setor': self.setor,
            'largura_util': float(self.largura_util) if self.largura_util else None,
            'velocidade_maxima': float(self.velocidade_maxima) if self.velocidade_maxima else None,
            'velocidade_operacional': float(self.velocidade_operacional) if self.velocidade_operacional else None,
            'numero_quadros': self.numero_quadros,
            'tipo_maquina': self.tipo_maquina,
            'tipos_suportados': self.tipos_suportados,
            'gramaturas_suportadas': self.gramaturas_suportadas,
            'meta_diaria': self.meta_diaria,
            'eficiencia_padrao': float(self.eficiencia_padrao) if self.eficiencia_padrao else None,
            'capacidade_turno': float(self.capacidade_turno) if self.capacidade_turno else None,
            'contador_inicial': float(self.contador_inicial) if self.contador_inicial else 0.0,
            'status': self.status,
            'ativo': self.ativo
        }
    
    def calcular_capacidade_produto(self, produto):
        
        if not all([self.velocidade_operacional, self.largura_util, self.eficiencia_padrao]):
            return None
            
        if not all([produto.gramatura]):
            return None
            
        # Cálculo: m/min × m × g/m² × % × min/h ÷ g/kg
        capacidade_kg_h = (
            float(self.velocidade_operacional) * 
            float(self.largura_util) * 
            float(produto.gramatura) * 
            (float(self.eficiencia_padrao) / 100) * 
            60 / 1000
        )
        
        return round(capacidade_kg_h, 2)
    
    def atualizar_capacidade_padrao(self):
        """Atualiza capacidade padrão baseada em um produto médio de 200g/m² para um turno de 8h"""
        if self.velocidade_operacional and self.largura_util and self.eficiencia_padrao:
            # Usar gramatura padrão de 200 g/m² para cálculo base
            # Turno de 8 horas (480 minutos)
            gramatura_padrao = 200
            minutos_turno = 480
            self.capacidade_turno = (
                float(self.velocidade_operacional) * 
                float(self.largura_util) * 
                gramatura_padrao * 
                (float(self.eficiencia_padrao) / 100) * 
                minutos_turno / 1000
            )
        return self.capacidade_turno


class MaquinaRafibag(db.Model):
    __tablename__ = 'maquinas_rafibag'

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(30), default='Operando')
    setor = db.Column(db.String(50), nullable=True)  # Célula de Corte, Tecelagem, etc.
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)

    def __repr__(self):
        return f'<MaquinaRafibag {self.nome}>'

    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'status': self.status,
            'setor': self.setor,
            'ativo': self.ativo,
            'contador_inicial': 0,
            'tipo_maquina': None,
            'tipos_suportados': None,
            'gramaturas_suportadas': None,
            'meta_diaria': None
        }

#class ApontamentoProducao(db.Model):
#    __tablename__ = 'apontamentos_producao'
    
#    id = db.Column(db.Integer, primary_key=True)
#    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas.id'), nullable=False)
#    data_inicio = db.Column(db.DateTime, nullable=False)
#    data_fim = db.Column(db.DateTime)
#    quantidade_produzida = db.Column(db.Numeric(10, 2))  # kg produzidos neste apontamento
#    tipo_evento = db.Column(db.String(20), default='Producao')  # Producao, Parada, Setup
#    motivo_parada = db.Column(db.String(100))  # Para quando tipo_evento = 'Parada'
#    observacoes = db.Column(db.Text)
    
#    def __repr__(self):
#        return f'<ApontamentoProducao ID:{self.id}>'
    
#    @property
#   def tempo_decorrido_minutos(self):
#        """Calcula tempo decorrido em minutos"""
#        if self.data_inicio and self.data_fim:
#            delta = self.data_fim - self.data_inicio
#            return delta.total_seconds() / 60
#        return 0
    
#    def to_dict(self):
#        return {
#            'id': self.id,
#            'maquina_id': self.maquina_id,
#            'maquina_nome': self.maquina.nome if self.maquina else None,
#            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
#            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
#            'quantidade_produzida': float(self.quantidade_produzida) if self.quantidade_produzida else None,
#            'tipo_evento': self.tipo_evento,
#            'motivo_parada': self.motivo_parada,
#            'observacoes': self.observacoes,
#            'tempo_decorrido_minutos': self.tempo_decorrido_minutos
#        }
class LeituraContador(db.Model):
    """Modelo para leituras do contador acumulativo da máquina
    """
    __tablename__ = 'leituras_contador'
    
    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'), nullable=False)
    leitura_anterior = db.Column(db.Numeric(12, 3))
    leitura_atual = db.Column(db.Numeric(12, 3), nullable=False)
    producao_metros = db.Column(db.Numeric(12, 3))
    producao_kg = db.Column(db.Numeric(12, 3))  # Produção em kg (calculado: metros × largura × gramatura / 1000)
    meta_producao_metros = db.Column(db.Numeric(12, 3))
    turno = db.Column(db.String(20), nullable=False)
    data_leitura = db.Column(db.Date, nullable=False)
    hora_leitura = db.Column(db.Time, nullable=True)
    data_hora_registro = db.Column(db.DateTime, default=agora)
    observacoes = db.Column(db.Text)
    usuario_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    funcionario = db.Column(db.String(100))
    urdumeiro = db.Column(db.String(100))
    coringa = db.Column(db.String(100))
    gramatura = db.Column(db.Numeric(8, 4))
    largura = db.Column(db.Numeric(6, 3))
    tipo_tecido = db.Column(db.String(50))
    em_treinamento = db.Column(db.Boolean, default=False)  # Se o operador estava em treinamento nesta leitura
    
    # Relacionamentos
    maquina = db.relationship('Maquina', backref='leituras_contador', lazy=True)
    
    def __repr__(self):
        return f'<LeituraContador Máquina:{self.maquina_id} Leitura:{self.leitura_atual}>'
    
    def calcular_producao(self): 
        if self.leitura_anterior is not None and self.leitura_atual:
            self.producao_metros = self.leitura_atual - self.leitura_anterior
            # Calcular produção em kg se houver gramatura e largura
            self.calcular_producao_kg()
        return self.producao_metros
    
    
    def calcular_producao_kg(self):
        """Calcula produção em kg baseado em metros, largura e gramatura
        """
        if self.producao_metros and self.largura and self.gramatura:
            gramatura_valor = float(self.gramatura)
            
            # Se gramatura está em kg/m² (valores menores que 10), converter para g/m²
            if gramatura_valor < 10:
                gramatura_g_m2 = gramatura_valor * 1000  # Converter kg/m² para g/m²
            else:
                gramatura_g_m2 = gramatura_valor  # Já está em g/m²
            
            # Fórmula: metros × largura (m) × gramatura (g/m²) / 1000 = kg
            producao_kg_calculada = (
                float(self.producao_metros) * 
                float(self.largura) * 
                gramatura_g_m2 / 1000
            )
            # Arredondar para a casas decimais para evitar imprecisão de ponto flutuante
            self.producao_kg = round(producao_kg_calculada, 2)
        return self.producao_kg
    
    def calcular_meta_producao(self, maquina):
        """Calcula meta de produção em metros baseado na meta cadastrada ou na velocidade/eficiência da máquina"""
        if not self.turno:
            return None
        
        # Tentar buscar meta cadastrada no sistema
        from app.models.Tecelagem import MetaPremiacao

        tipo_leitura = str(self.tipo_tecido or '').strip().upper()
        gramatura_leitura = float(self.gramatura) if self.gramatura is not None else None
        largura_leitura = float(self.largura) if self.largura is not None else None
        tolerance = 0.001

        def _turno_matches(meta_turno):
            if not meta_turno:
                return False
            turnos = [t.strip().upper() for t in str(meta_turno).split(',') if t and t.strip()]
            return str(self.turno).strip().upper() in turnos

        def _tipo_matches(meta_tipo):
            if not meta_tipo:
                return False
            meta_tipo_norm = str(meta_tipo).strip().upper()
            return meta_tipo_norm == 'AMBOS' or meta_tipo_norm == tipo_leitura

        def _gramatura_matches(meta_gramatura):
            if gramatura_leitura is None or not meta_gramatura:
                return False

            candidatos_leitura = [float(gramatura_leitura)]
            if gramatura_leitura < 10:
                candidatos_leitura.append(float(gramatura_leitura) * 1000)
            else:
                candidatos_leitura.append(float(gramatura_leitura) / 1000)

            valores = [v.strip() for v in str(meta_gramatura).split(',') if v and v.strip()]
            for valor in valores:
                try:
                    meta_valor = float(valor.replace(',', '.'))
                    candidatos_meta = [float(meta_valor)]
                    if meta_valor < 10:
                        candidatos_meta.append(float(meta_valor) * 1000)
                    else:
                        candidatos_meta.append(float(meta_valor) / 1000)

                    if any(abs(item - meta) <= tolerance for item in candidatos_leitura for meta in candidatos_meta):
                        return True
                except ValueError:
                    continue
            return False

        def _largura_matches(meta_largura):
            if largura_leitura is None or meta_largura is None:
                return False
            try:
                return abs(largura_leitura - float(meta_largura)) <= tolerance
            except (TypeError, ValueError):
                return False

        metas_ativas = MetaPremiacao.query.filter(
            MetaPremiacao.ativo == True,
            MetaPremiacao.meta_metros.isnot(None)
        ).order_by(MetaPremiacao.data_atualizacao.desc(), MetaPremiacao.id.desc()).all()

        meta_cadastrada = None

        # 1) turno + tipo + gramatura + largura
        if self.turno and tipo_leitura and gramatura_leitura is not None and largura_leitura is not None:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and _tipo_matches(m.tipo_tecido) and _gramatura_matches(m.gramatura) and _largura_matches(m.largura)), None)

        # 2) turno + tipo + gramatura
        if not meta_cadastrada and self.turno and tipo_leitura and gramatura_leitura is not None:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and _tipo_matches(m.tipo_tecido) and _gramatura_matches(m.gramatura)), None)

        # 3) turno + tipo
        if not meta_cadastrada and self.turno and tipo_leitura:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and _tipo_matches(m.tipo_tecido)), None)

        # 4) apenas tipo
        if not meta_cadastrada and tipo_leitura:
            meta_cadastrada = next((m for m in metas_ativas if not m.turno and _tipo_matches(m.tipo_tecido)), None)

        # 5) apenas turno
        if not meta_cadastrada and self.turno:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and not m.tipo_tecido), None)
        
        # Se encontrou meta cadastrada, usar esse valor
        if meta_cadastrada and meta_cadastrada.meta_metros:
            self.meta_producao_metros = float(meta_cadastrada.meta_metros)
            return self.meta_producao_metros
        
        # Fallback desativado: meta deve vir apenas da tela de metas
        return None
    
    @staticmethod
    def obter_ultima_leitura(maquina_id):
        """Obtém a última leitura registrada para uma máquina"""
        return LeituraContador.query.filter_by(maquina_id=maquina_id)\
            .order_by(
                LeituraContador.data_hora_registro.desc(),
                LeituraContador.data_leitura.desc(),
                LeituraContador.hora_leitura.desc(),
                LeituraContador.id.desc()
            )\
            .first()
    
    def to_dict(self):
        # Processar leitura_atual - remover pontos (separadores de milhar) se for string
        leitura_atual_valor = self.leitura_atual
        if isinstance(leitura_atual_valor, str):
            leitura_atual_valor = float(leitura_atual_valor.replace('.', '').replace(',', '.'))
        else:
            leitura_atual_valor = float(leitura_atual_valor)
        
        # Processar leitura_anterior
        leitura_anterior_valor = None
        if self.leitura_anterior:
            if isinstance(self.leitura_anterior, str):
                leitura_anterior_valor = float(self.leitura_anterior.replace('.', '').replace(',', '.'))
            else:
                leitura_anterior_valor = float(self.leitura_anterior)
        
        # CORREÇÃO: Recalcular produção_metros corretamente
        producao_metros_calculada = None
        if leitura_anterior_valor is not None and leitura_atual_valor:
            producao_metros_calculada = max(0, leitura_atual_valor - leitura_anterior_valor)
            # Validar: produção deve ser razoável (entre 0 e 10000 metros)
            if producao_metros_calculada > 10000:
                producao_metros_calculada = None  # Valor absurdo, ignorar
        elif self.producao_metros:
            # Se não tem leitura_anterior, usar o valor do banco mas validar
            producao_metros_calculada = float(self.producao_metros)
            if producao_metros_calculada < 0 or producao_metros_calculada > 10000:
                producao_metros_calculada = None  # Valor inválido
        
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'leitura_atual': leitura_atual_valor,
            'leitura_anterior': leitura_anterior_valor,
            'producao_metros': producao_metros_calculada,
            'meta_producao_metros': float(self.meta_producao_metros) if self.meta_producao_metros else None,
            'turno': self.turno,
            'data_leitura': self.data_leitura.isoformat() if self.data_leitura else None,
            'hora_leitura': self.hora_leitura.isoformat() if self.hora_leitura else None,
            'data_hora_registro': self.data_hora_registro.isoformat() if self.data_hora_registro else None,
            'observacoes': self.observacoes,
            'usuario_id': self.usuario_id,
            'funcionario': self.funcionario,
            'urdumeiro': self.urdumeiro,
            'coringa': self.coringa,
            'gramatura': float(self.gramatura) if self.gramatura else None,
            'largura': float(self.largura) if self.largura else None,
            'tipo_tecido': self.tipo_tecido,
            'em_treinamento': self.em_treinamento
        }

class MetaPremiacao(db.Model):
    """Modelo para metas de premiação"""
    __tablename__ = 'metas_premiacao_tec_bag'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)  # Ex: "Meta Bronze", "Meta Prata"
    tipo = db.Column(db.String(20), nullable=False)  # INDIVIDUAL, EQUIPE, MAQUINA
    percentual_minimo = db.Column(db.Numeric(5, 2), nullable=False)  # % mínimo de atingimento
    valor_premio = db.Column(db.Numeric(10, 2), nullable=False)  # Valor do prêmio em R$
    periodo_avaliacao = db.Column(db.String(20), nullable=False)  # DIARIO, SEMANAL, MENSAL
    
    # Especificações opcionais por meta
    turno = db.Column(db.String(20))  # Turno A, Turno B, Turno C (null = todos os turnos)
    tipo_tecido = db.Column(db.String(20))  # CORPO, FUNDO, AMBOS (null = todos os tipos)
    gramatura = db.Column(db.String(200))  # Gramaturas específicas (ex: "0.16,0.18,0.20,0.22")
    largura = db.Column(db.Numeric(6, 3))  # Largura específica em metros (ex: 1.2, 2.0, 2.2)
    meta_metros = db.Column(db.Numeric(10, 2))  # Meta específica em metros (ex: 657 para Corpo Turno A/B)
    
    # Premiação progressiva
    valor_por_percentual = db.Column(db.Numeric(10, 2))  # Valor adicional por cada 1% acima da meta (ex: R$ 50)
    percentual_maximo = db.Column(db.Numeric(5, 2))  # Percentual máximo para bonificação (ex: 120%)
    
    ativo = db.Column(db.Boolean, default=True)
    descricao = db.Column(db.Text)
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<MetaPremiacao {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'tipo': self.tipo,
            'percentual_minimo': float(self.percentual_minimo),
            'valor_premio': float(self.valor_premio),
            'periodo_avaliacao': self.periodo_avaliacao,
            'turno': self.turno,
            'tipo_tecido': self.tipo_tecido,
            'gramatura': self.gramatura,
            'largura': float(self.largura) if self.largura else None,
            'meta_metros': float(self.meta_metros) if self.meta_metros else None,
            'valor_por_percentual': float(self.valor_por_percentual) if self.valor_por_percentual else None,
            'percentual_maximo': float(self.percentual_maximo) if self.percentual_maximo else None,
            'ativo': self.ativo,
            'descricao': self.descricao,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }



# ============================================================
# TECELAGEM LEVE — tabelas dedicadas (separadas de TEC_BAG)
# ============================================================

class MaquinaTecLeve(db.Model):
    """Máquinas do setor Tecelagem Leve (tabela exclusiva)"""
    __tablename__ = 'maquinas_tec_leve'

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)

    # Tipo de tecido
    tipo_maquina = db.Column(db.String(50), nullable=False)  # CORPO, FUNDO ou AMBOS
    tipos_suportados = db.Column(db.String(200))
    gramaturas_suportadas = db.Column(db.String(200))
    meta_diaria = db.Column(db.String(100))

    # Capacidade
    largura_util = db.Column(db.Numeric(6, 3), default=1.0)
    velocidade_operacional = db.Column(db.Numeric(8, 2), default=1.0)
    eficiencia_padrao = db.Column(db.Numeric(5, 2), default=85.0)
    velocidade_maxima = db.Column(db.Numeric(8, 2))
    numero_quadros = db.Column(db.Integer)
    capacidade_turno = db.Column(db.Numeric(8, 2))

    status = db.Column(db.String(30), default='Operando')
    contador_inicial = db.Column(db.Numeric(12, 3), default=0.0)
    ativo = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<MaquinaTecLeve {self.nome}>'

    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'setor': 'TEC_LEVE',
            'largura_util': float(self.largura_util) if self.largura_util else None,
            'velocidade_maxima': float(self.velocidade_maxima) if self.velocidade_maxima else None,
            'velocidade_operacional': float(self.velocidade_operacional) if self.velocidade_operacional else None,
            'numero_quadros': self.numero_quadros,
            'tipo_maquina': self.tipo_maquina,
            'tipos_suportados': self.tipos_suportados,
            'gramaturas_suportadas': self.gramaturas_suportadas,
            'meta_diaria': self.meta_diaria,
            'eficiencia_padrao': float(self.eficiencia_padrao) if self.eficiencia_padrao else None,
            'capacidade_turno': float(self.capacidade_turno) if self.capacidade_turno else None,
            'contador_inicial': float(self.contador_inicial) if self.contador_inicial else 0.0,
            'status': self.status,
            'ativo': self.ativo
        }


class MaquinaSupra(db.Model):
    """Máquinas do setor SUPRA (tabela exclusiva, separada de TEC_BAG/Polijuta)"""
    __tablename__ = 'maquinas_supra'

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    setor = db.Column(db.String(100), nullable=True)  # Setor onde a máquina está localizada

    tipo_maquina = db.Column(db.String(50), nullable=False)  # CORPO, FUNDO ou AMBOS
    tipos_suportados = db.Column(db.String(200))
    gramaturas_suportadas = db.Column(db.String(200))
    meta_diaria = db.Column(db.String(100))

    largura_util = db.Column(db.Numeric(6, 3), default=1.0)
    velocidade_operacional = db.Column(db.Numeric(8, 2), default=1.0)
    eficiencia_padrao = db.Column(db.Numeric(5, 2), default=85.0)
    velocidade_maxima = db.Column(db.Numeric(8, 2))
    numero_quadros = db.Column(db.Integer)
    capacidade_turno = db.Column(db.Numeric(8, 2))

    status = db.Column(db.String(30), default='Operando')
    contador_inicial = db.Column(db.Numeric(12, 3), default=0.0)
    ativo = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<MaquinaSupra {self.nome}>'

    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'nome': self.nome,
            'setor': self.setor,
            'largura_util': float(self.largura_util) if self.largura_util else None,
            'velocidade_maxima': float(self.velocidade_maxima) if self.velocidade_maxima else None,
            'velocidade_operacional': float(self.velocidade_operacional) if self.velocidade_operacional else None,
            'numero_quadros': self.numero_quadros,
            'tipo_maquina': self.tipo_maquina,
            'tipos_suportados': self.tipos_suportados,
            'gramaturas_suportadas': self.gramaturas_suportadas,
            'meta_diaria': self.meta_diaria,
            'eficiencia_padrao': float(self.eficiencia_padrao) if self.eficiencia_padrao else None,
            'capacidade_turno': float(self.capacidade_turno) if self.capacidade_turno else None,
            'contador_inicial': float(self.contador_inicial) if self.contador_inicial else 0.0,
            'status': self.status,
            'ativo': self.ativo
        }


class LeituraContadorTecLeve(db.Model):
    """Leituras do contador para o setor Tecelagem Leve (tabela exclusiva)"""
    __tablename__ = 'leituras_tec_leve'

    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_leve.id'), nullable=False)
    leitura_anterior = db.Column(db.Numeric(12, 3))
    leitura_atual = db.Column(db.Numeric(12, 3), nullable=False)
    producao_metros = db.Column(db.Numeric(12, 3))
    producao_kg = db.Column(db.Numeric(12, 3))
    meta_producao_metros = db.Column(db.Numeric(12, 3))
    turno = db.Column(db.String(20), nullable=False)
    data_leitura = db.Column(db.Date, nullable=False)
    hora_leitura = db.Column(db.Time, nullable=True)
    data_hora_registro = db.Column(db.DateTime, default=agora)
    observacoes = db.Column(db.Text)
    usuario_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    funcionario = db.Column(db.String(100))
    urdumeiro = db.Column(db.String(100))
    coringa = db.Column(db.String(100))
    gramatura = db.Column(db.Numeric(8, 4))
    largura = db.Column(db.Numeric(6, 3))
    tipo_tecido = db.Column(db.String(50))
    em_treinamento = db.Column(db.Boolean, default=False)

    # Relacionamento com a tabela dedicada
    maquina = db.relationship('MaquinaTecLeve', backref='leituras_tec_leve', lazy=True)

    def __repr__(self):
        return f'<LeituraContadorTecLeve Máquina:{self.maquina_id} Leitura:{self.leitura_atual}>'

    def calcular_producao(self):
        if self.leitura_anterior is not None and self.leitura_atual:
            self.producao_metros = self.leitura_atual - self.leitura_anterior
            self.calcular_producao_kg()
        return self.producao_metros

    def calcular_producao_kg(self):
        if self.producao_metros and self.largura and self.gramatura:
            gramatura_valor = float(self.gramatura)
            gramatura_g_m2 = gramatura_valor * 1000 if gramatura_valor < 10 else gramatura_valor
            self.producao_kg = round(
                float(self.producao_metros) * float(self.largura) * gramatura_g_m2 / 1000, 2
            )
        return self.producao_kg

    def calcular_meta_producao(self, maquina):
        if not self.turno:
            return None

        tipo_leitura = str(self.tipo_tecido or '').strip().upper()
        gramatura_leitura = float(self.gramatura) if self.gramatura is not None else None
        largura_leitura = float(self.largura) if self.largura is not None else None
        tolerance = 0.001

        def _turno_matches(meta_turno):
            if not meta_turno:
                return False
            turnos = [t.strip().upper() for t in str(meta_turno).split(',') if t and t.strip()]
            return str(self.turno).strip().upper() in turnos

        def _tipo_matches(meta_tipo):
            if not meta_tipo:
                return False
            meta_tipo_norm = str(meta_tipo).strip().upper()
            return meta_tipo_norm == 'AMBOS' or meta_tipo_norm == tipo_leitura

        def _gramatura_matches(meta_gramatura):
            if gramatura_leitura is None or not meta_gramatura:
                return False
            candidatos_leitura = [float(gramatura_leitura)]
            if gramatura_leitura < 10:
                candidatos_leitura.append(float(gramatura_leitura) * 1000)
            else:
                candidatos_leitura.append(float(gramatura_leitura) / 1000)
            valores = [v.strip() for v in str(meta_gramatura).split(',') if v and v.strip()]
            for valor in valores:
                try:
                    meta_valor = float(valor.replace(',', '.'))
                    candidatos_meta = [float(meta_valor)]
                    if meta_valor < 10:
                        candidatos_meta.append(float(meta_valor) * 1000)
                    else:
                        candidatos_meta.append(float(meta_valor) / 1000)
                    if any(abs(item - meta) <= tolerance for item in candidatos_leitura for meta in candidatos_meta):
                        return True
                except ValueError:
                    continue
            return False

        def _largura_matches(meta_largura):
            if largura_leitura is None or meta_largura is None:
                return False
            try:
                return abs(largura_leitura - float(meta_largura)) <= tolerance
            except (TypeError, ValueError):
                return False

        metas_ativas = MetaPremiacaoTecLeve.query.filter(
            MetaPremiacaoTecLeve.ativo == True,
            MetaPremiacaoTecLeve.meta_metros.isnot(None)
        ).order_by(MetaPremiacaoTecLeve.data_atualizacao.desc(), MetaPremiacaoTecLeve.id.desc()).all()

        meta_cadastrada = None
        if self.turno and tipo_leitura and gramatura_leitura is not None and largura_leitura is not None:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and _tipo_matches(m.tipo_tecido) and _gramatura_matches(m.gramatura) and _largura_matches(m.largura)), None)
        if not meta_cadastrada and self.turno and tipo_leitura and gramatura_leitura is not None:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and _tipo_matches(m.tipo_tecido) and _gramatura_matches(m.gramatura)), None)
        if not meta_cadastrada and self.turno and tipo_leitura:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and _tipo_matches(m.tipo_tecido)), None)
        if not meta_cadastrada and tipo_leitura:
            meta_cadastrada = next((m for m in metas_ativas if not m.turno and _tipo_matches(m.tipo_tecido)), None)
        if not meta_cadastrada and self.turno:
            meta_cadastrada = next((m for m in metas_ativas if _turno_matches(m.turno) and not m.tipo_tecido), None)

        if meta_cadastrada and meta_cadastrada.meta_metros:
            self.meta_producao_metros = float(meta_cadastrada.meta_metros)
            return self.meta_producao_metros
        return None

    @staticmethod
    def obter_ultima_leitura(maquina_id):
        return LeituraContadorTecLeve.query.filter_by(maquina_id=maquina_id)\
            .order_by(
                LeituraContadorTecLeve.data_hora_registro.desc(),
                LeituraContadorTecLeve.data_leitura.desc(),
                LeituraContadorTecLeve.hora_leitura.desc(),
                LeituraContadorTecLeve.id.desc()
            ).first()

    def to_dict(self):
        leitura_atual_valor = self.leitura_atual
        if isinstance(leitura_atual_valor, str):
            leitura_atual_valor = float(leitura_atual_valor.replace('.', '').replace(',', '.'))
        else:
            leitura_atual_valor = float(leitura_atual_valor)

        leitura_anterior_valor = None
        if self.leitura_anterior:
            if isinstance(self.leitura_anterior, str):
                leitura_anterior_valor = float(self.leitura_anterior.replace('.', '').replace(',', '.'))
            else:
                leitura_anterior_valor = float(self.leitura_anterior)

        producao_metros_calculada = None
        if leitura_anterior_valor is not None and leitura_atual_valor:
            producao_metros_calculada = max(0, leitura_atual_valor - leitura_anterior_valor)
            if producao_metros_calculada > 10000:
                producao_metros_calculada = None
        elif self.producao_metros:
            producao_metros_calculada = float(self.producao_metros)
            if producao_metros_calculada < 0 or producao_metros_calculada > 10000:
                producao_metros_calculada = None

        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'leitura_atual': leitura_atual_valor,
            'leitura_anterior': leitura_anterior_valor,
            'producao_metros': producao_metros_calculada,
            'meta_producao_metros': float(self.meta_producao_metros) if self.meta_producao_metros else None,
            'turno': self.turno,
            'data_leitura': self.data_leitura.isoformat() if self.data_leitura else None,
            'hora_leitura': self.hora_leitura.isoformat() if self.hora_leitura else None,
            'data_hora_registro': self.data_hora_registro.isoformat() if self.data_hora_registro else None,
            'observacoes': self.observacoes,
            'usuario_id': self.usuario_id,
            'funcionario': self.funcionario,
            'urdumeiro': self.urdumeiro,
            'coringa': self.coringa,
            'gramatura': float(self.gramatura) if self.gramatura else None,
            'largura': float(self.largura) if self.largura else None,
            'tipo_tecido': self.tipo_tecido,
            'em_treinamento': self.em_treinamento
        }


class LeituraContadorSupra(db.Model):
    """Leituras do contador para o setor SUPRA (tabela exclusiva)."""
    __tablename__ = 'leituras_contador_supra'

    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_supra.id'), nullable=False)
    leitura_anterior = db.Column(db.Numeric(12, 3))
    leitura_atual = db.Column(db.Numeric(12, 3), nullable=False)
    producao_metros = db.Column(db.Numeric(12, 3))
    producao_kg = db.Column(db.Numeric(12, 3))
    meta_producao_metros = db.Column(db.Numeric(12, 3))
    turno = db.Column(db.String(20), nullable=False)
    data_leitura = db.Column(db.Date, nullable=False)
    hora_leitura = db.Column(db.Time, nullable=True)
    data_hora_registro = db.Column(db.DateTime, default=agora)
    observacoes = db.Column(db.Text)
    usuario_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    funcionario = db.Column(db.String(100))
    urdumeiro = db.Column(db.String(100))
    coringa = db.Column(db.String(100))
    gramatura = db.Column(db.Numeric(8, 4))
    largura = db.Column(db.Numeric(6, 3))
    tipo_tecido = db.Column(db.String(50))
    em_treinamento = db.Column(db.Boolean, default=False)

    maquina = db.relationship('MaquinaSupra', backref='leituras_contador_supra', lazy=True)

    def calcular_producao_kg(self):
        if self.producao_metros and self.largura and self.gramatura:
            gramatura_valor = float(self.gramatura)
            gramatura_g_m2 = gramatura_valor * 1000 if gramatura_valor < 10 else gramatura_valor
            self.producao_kg = round(
                float(self.producao_metros) * float(self.largura) * gramatura_g_m2 / 1000, 2
            )
        return self.producao_kg

    def calcular_meta_producao(self, maquina):
        return self.meta_producao_metros

    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'leitura_atual': float(self.leitura_atual) if self.leitura_atual is not None else None,
            'leitura_anterior': float(self.leitura_anterior) if self.leitura_anterior is not None else None,
            'producao_metros': float(self.producao_metros) if self.producao_metros is not None else None,
            'meta_producao_metros': float(self.meta_producao_metros) if self.meta_producao_metros else None,
            'turno': self.turno,
            'data_leitura': self.data_leitura.isoformat() if self.data_leitura else None,
            'hora_leitura': self.hora_leitura.isoformat() if self.hora_leitura else None,
            'data_hora_registro': self.data_hora_registro.isoformat() if self.data_hora_registro else None,
            'observacoes': self.observacoes,
            'usuario_id': self.usuario_id,
            'funcionario': self.funcionario,
            'urdumeiro': self.urdumeiro,
            'coringa': self.coringa,
            'gramatura': float(self.gramatura) if self.gramatura else None,
            'largura': float(self.largura) if self.largura else None,
            'tipo_tecido': self.tipo_tecido,
            'em_treinamento': self.em_treinamento
        }


class MetaPremiacaoTecLeve(db.Model):
    """Metas de premiação do setor Tecelagem Leve (tabela exclusiva)"""
    __tablename__ = 'metas_premiacao_tec_leve'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    percentual_minimo = db.Column(db.Numeric(5, 2), nullable=False)
    valor_premio = db.Column(db.Numeric(10, 2), nullable=False)
    periodo_avaliacao = db.Column(db.String(20), nullable=False)

    turno = db.Column(db.String(20))
    tipo_tecido = db.Column(db.String(20))
    gramatura = db.Column(db.String(200))
    largura = db.Column(db.Numeric(6, 3))
    meta_metros = db.Column(db.Numeric(10, 2))

    valor_por_percentual = db.Column(db.Numeric(10, 2))
    percentual_maximo = db.Column(db.Numeric(5, 2))

    ativo = db.Column(db.Boolean, default=True)
    descricao = db.Column(db.Text)
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)

    def __repr__(self):
        return f'<MetaPremiacaoTecLeve {self.nome}>'

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'tipo': self.tipo,
            'percentual_minimo': float(self.percentual_minimo),
            'valor_premio': float(self.valor_premio),
            'periodo_avaliacao': self.periodo_avaliacao,
            'turno': self.turno,
            'tipo_tecido': self.tipo_tecido,
            'gramatura': self.gramatura,
            'largura': float(self.largura) if self.largura else None,
            'meta_metros': float(self.meta_metros) if self.meta_metros else None,
            'valor_por_percentual': float(self.valor_por_percentual) if self.valor_por_percentual else None,
            'percentual_maximo': float(self.percentual_maximo) if self.percentual_maximo else None,
            'ativo': self.ativo,
            'descricao': self.descricao,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }


class MetaPremiacaoSupra(db.Model):
    """Metas de premiação do setor SUPRA (tabela exclusiva)."""
    __tablename__ = 'metas_premiacao_supra'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    percentual_minimo = db.Column(db.Numeric(5, 2), nullable=False)
    valor_premio = db.Column(db.Numeric(10, 2), nullable=False)
    periodo_avaliacao = db.Column(db.String(20), nullable=False)
    turno = db.Column(db.String(20))
    tipo_tecido = db.Column(db.String(20))
    gramatura = db.Column(db.String(200))
    largura = db.Column(db.Numeric(6, 3))
    meta_metros = db.Column(db.Numeric(10, 2))
    valor_por_percentual = db.Column(db.Numeric(10, 2))
    percentual_maximo = db.Column(db.Numeric(5, 2))
    ativo = db.Column(db.Boolean, default=True)
    descricao = db.Column(db.Text)
    observacoes = db.Column(db.Text)
    data_criacao = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)

    def __repr__(self):
        return f'<MetaPremiacaoSupra {self.nome}>'

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'tipo': self.tipo,
            'percentual_minimo': float(self.percentual_minimo),
            'valor_premio': float(self.valor_premio),
            'periodo_avaliacao': self.periodo_avaliacao,
            'turno': self.turno,
            'tipo_tecido': self.tipo_tecido,
            'gramatura': self.gramatura,
            'largura': float(self.largura) if self.largura else None,
            'meta_metros': float(self.meta_metros) if self.meta_metros else None,
            'valor_por_percentual': float(self.valor_por_percentual) if self.valor_por_percentual else None,
            'percentual_maximo': float(self.percentual_maximo) if self.percentual_maximo else None,
            'ativo': self.ativo,
            'descricao': self.descricao,
            'observacoes': self.observacoes,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }


# ============================================================

class ParadaMaquina(db.Model):
    """Modelo para registro de paradas de máquinas"""
    __tablename__ = 'paradas_maquina_rafibag'
    
    id = db.Column(db.Integer, primary_key=True)
    setor_id = db.Column(db.String(100), nullable=True)  # Setor da máquina (Tecelagem, Acabamento, etc)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_rafibag.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_rafibag.id'), nullable=True)
    
    # Informações da parada
    turno = db.Column(db.String(20), nullable=True)  # Turno A, Turno B, Turno C
    data_parada = db.Column(db.Date, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fim = db.Column(db.Time, nullable=True)
    duracao_minutos = db.Column(db.Integer, nullable=True)  # Calculado automaticamente
    
    # Motivo da parada
    motivo = db.Column(db.String(50), nullable=False)  # Manutenção, Falta de Material, Troca de Tear, Setup, Quebra, Outros
    descricao = db.Column(db.Text, nullable=True)  # Descrição detalhada do problema
    observacoes = db.Column(db.Text, nullable=True)  # Observações e dados extras (JSON)
    
    # Status
    status = db.Column(db.String(20), default='Em Andamento')  # Em Andamento, Finalizada
    ativo = db.Column(db.Boolean, default=True)
    
    # Relacionamentos - RAFIBAG usa tabelas separadas
    maquina = db.relationship('MaquinaRafibag', backref='paradas', lazy=True)
    funcionario = db.relationship('FuncionarioRafibag', backref='paradas_registradas', lazy=True)
    
    # Auditoria
    usuario_registro = db.Column(db.String(100), nullable=True)
    data_registro = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<ParadaMaquina {self.id} - Máquina {self.maquina_id}>'
    
    def calcular_duracao(self):
        """Calcula a duração da parada em minutos"""
        if self.hora_inicio and self.hora_fim:
            inicio = datetime.combine(date.today(), self.hora_inicio)
            fim = datetime.combine(date.today(), self.hora_fim)
            
            # Se a hora de fim for menor que a de início, a parada passou da meia-noite
            if fim < inicio:
                fim += timedelta(days=1)
            
            duracao = fim - inicio
            self.duracao_minutos = int(duracao.total_seconds() / 60)
        return self.duracao_minutos
    
    def to_dict(self):
        return {
            'id': self.id,
            'setor_id': self.setor_id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'maquina_setor': self.maquina.setor if self.maquina else None,  # Setor da máquina
            'maquina_status': self.maquina.status if self.maquina else None,  # Status da máquina
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario.nome_completo if self.funcionario else None,
            'turno': self.turno,
            'data_parada': self.data_parada.isoformat() if self.data_parada else None,
            'hora_inicio': self.hora_inicio.strftime('%H:%M') if self.hora_inicio else None,
            'hora_fim': self.hora_fim.strftime('%H:%M') if self.hora_fim else None,
            'duracao_minutos': self.duracao_minutos,
            'motivo': self.motivo,
            'descricao': self.descricao,
            'observacoes': self.observacoes,
            'status': self.status,  # Status da parada (Em Andamento/Finalizada)
            'usuario_registro': self.usuario_registro,
            'data_registro': self.data_registro.isoformat() if self.data_registro else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }


class ParadaMaquinaPolijuta(db.Model):
    """Modelo para registro de paradas de máquinas POLIJUTA"""
    __tablename__ = 'paradas_maquina_polijuta'

    id = db.Column(db.Integer, primary_key=True)
    setor_id = db.Column(db.String(100), nullable=True)  # Setor da máquina (Tecelagem, Acabamento, etc)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_tec_bag.id'), nullable=True)

    # Informações da parada
    turno = db.Column(db.String(20), nullable=True)  # Turno A, Turno B, Turno C
    data_parada = db.Column(db.Date, nullable=False)
    data_fim = db.Column(db.Date, nullable=True)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fim = db.Column(db.Time, nullable=True)
    duracao_minutos = db.Column(db.Integer, nullable=True)  # Calculado automaticamente
    
    # Motivo da parada
    motivo = db.Column(db.String(50), nullable=False)  # Manutenção, Falta de Material, Troca de Tear, Setup, Quebra, Outros
    descricao = db.Column(db.Text, nullable=True)  # Descrição do problema (preenchida por quem abriu o chamado)
    descricao_servico = db.Column(db.Text, nullable=True)  # Descrição do serviço realizado (preenchida pela manutenção)
    tipo_manutencao = db.Column(db.String(100), nullable=True)  # Tipo de manutenção (Preventiva, Corretiva, etc.)
    tecnico = db.Column(db.String(100), nullable=True)  # Nome do técnico responsável
    num_pecas = db.Column(db.String(50), nullable=True)  # Número de peças trocadas
    observacoes = db.Column(db.Text, nullable=True)  # Observações livres

    # Status
    status = db.Column(db.String(20), default='Em Andamento')  # Em Andamento, Finalizada
    ativo = db.Column(db.Boolean, default=True)

    # Relacionamentos
    maquina = db.relationship('Maquina', backref='paradas_polijuta', lazy=True)
    funcionario = db.relationship('Funcionario', backref='paradas_registradas_polijuta', lazy=True)

    # Auditoria
    usuario_registro = db.Column(db.String(100), nullable=True)
    data_registro = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<ParadaMaquinaPolijuta {self.id} - Máquina {self.maquina_id}>'
    
    def calcular_duracao(self):
        """Calcula a duração da parada em minutos"""
        if self.hora_inicio and self.hora_fim:
            inicio = datetime.combine(date.today(), self.hora_inicio)
            fim = datetime.combine(date.today(), self.hora_fim)
            
            # Se a hora de fim for menor que a de início, a parada passou da meia-noite
            if fim < inicio:
                fim += timedelta(days=1)
            
            duracao = fim - inicio
            self.duracao_minutos = int(duracao.total_seconds() / 60)
        return self.duracao_minutos
    
    def to_dict(self):
        return {
            'id': self.id,
            'setor_id': self.setor_id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'maquina_setor': self.maquina.setor if self.maquina else None,  # Setor da máquina
            'maquina_status': self.maquina.status if self.maquina else None,  # Status da máquina
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario.nome_completo if self.funcionario else None,
            'turno': self.turno,
            'data_parada': self.data_parada.isoformat() if self.data_parada else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'hora_inicio': self.hora_inicio.strftime('%H:%M') if self.hora_inicio else None,
            'hora_fim': self.hora_fim.strftime('%H:%M') if self.hora_fim else None,
            'duracao_minutos': self.duracao_minutos,
            'motivo': self.motivo,
            'descricao': self.descricao,
            'descricao_servico': self.descricao_servico,
            'tipo_manutencao': self.tipo_manutencao,
            'tecnico': self.tecnico,
            'num_pecas': self.num_pecas,
            'observacoes': self.observacoes,
            'status': self.status,
            'usuario_registro': self.usuario_registro,
            'data_registro': self.data_registro.isoformat() if self.data_registro else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }


class Refugo(db.Model):
    """Modelo para controle de refugos e não conformidades"""
    __tablename__ = 'refugos_tec_bag'
    
    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'), nullable=True)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_tec_bag.id'))
    turno = db.Column(db.String(20))  # Turno A, B ou C
    data_refugo = db.Column(db.Date, nullable=False, default=hoje)
    hora_refugo = db.Column(db.String(5))  # HH:MM
    tipo_tecido = db.Column(db.String(20))  # CORPO 90, CORPO 100, FUNDO
    tipo_defeito = db.Column(db.String(100), nullable=True)  # Tipo do defeito encontrado (opcional para aparas)
    quantidade_metros = db.Column(db.Numeric(10, 2), default=0)  # Quantidade refugada em metros
    peso_kg = db.Column(db.Numeric(10, 2))  # Peso refugado em kg
    gravidade = db.Column(db.String(20), default='MEDIA')  # BAIXA, MEDIA, ALTA, CRITICA
    descricao = db.Column(db.Text)  # Descrição detalhada do defeito
    acao_corretiva = db.Column(db.Text)  # Ação corretiva tomada
    data_registro = db.Column(db.DateTime, default=agora)
    
    # Relacionamentos
    maquina = db.relationship('Maquina', backref='refugos')
    funcionario = db.relationship('Funcionario', backref='refugos')
    
    def __repr__(self):
        return f'<Refugo {self.tipo_defeito} - {self.quantidade_metros}m>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario.nome_completo if self.funcionario else None,
            'turno': self.turno,
            'data_refugo': self.data_refugo.isoformat() if self.data_refugo else None,
            'hora_refugo': self.hora_refugo,
            'tipo_tecido': self.tipo_tecido,
            'tipo_defeito': self.tipo_defeito,
            'quantidade_metros': float(self.quantidade_metros) if self.quantidade_metros else 0,
            'peso_kg': float(self.peso_kg) if self.peso_kg else 0,
            'gravidade': self.gravidade,
            'descricao': self.descricao,
            'acao_corretiva': self.acao_corretiva,
            'data_registro': self.data_registro.isoformat() if self.data_registro else None
        }


class NaoConforme(db.Model):
    """Modelo para controle de produtos não conformes e liberações"""
    __tablename__ = 'nao_conforme_polijuta'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_nc = db.Column(db.Integer, unique=True, nullable=False)  # Número sequencial da NC
    data_lancamento = db.Column(db.Date, nullable=False, default=hoje, index=True)
    hora_lancamento = db.Column(db.String(5))  # HH:MM
    
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'))
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'))
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_tec_bag.id'))
    
    setor = db.Column(db.String(100), nullable=False, index=True)  # Tecelagem, Acabamento, Costura, etc
    tipo_falha = db.Column(db.String(100), nullable=False, index=True)  # Tipo de falha encontrada
    observacoes = db.Column(db.Text)  # Observações gerais
    descricao_produto = db.Column(db.Text)  # Descrição do produto
    
    # Assinatura (armazenar como base64 ou referência)
    assinatura = db.Column(db.Boolean, default=False)
    
    # Status da NC
    status = db.Column(db.String(20), default='aberta', index=True)  # aberta, liberada, rejeitada
    
    # Dados de liberação
    data_liberacao = db.Column(db.Date)
    hora_liberacao = db.Column(db.String(5))  # HH:MM
    observacoes_liberacao = db.Column(db.Text)
    
    data_criacao = db.Column(db.DateTime, default=agora)
    
    # Relacionamentos
    maquina = db.relationship('Maquina', backref='nao_conformes')
    produto = db.relationship('Produto', backref='nao_conformes')
    funcionario = db.relationship('Funcionario', backref='nao_conformes')
    
    def __repr__(self):
        return f'<NaoConforme NC#{self.numero_nc} - {self.tipo_falha}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_nc': self.numero_nc,
            'data_lancamento': self.data_lancamento.isoformat() if self.data_lancamento else None,
            'hora_lancamento': self.hora_lancamento,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'produto_id': self.produto_id,
            'produto_nome': self.produto.nome if self.produto else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario.nome_completo if self.funcionario else None,
            'setor': self.setor,
            'tipo_falha': self.tipo_falha,
            'observacoes': self.observacoes,
            'descricao_produto': self.descricao_produto,
            'assinatura': self.assinatura,
            'status': self.status,
            'data_liberacao': self.data_liberacao.isoformat() if self.data_liberacao else None,
            'hora_liberacao': self.hora_liberacao,
            'observacoes_liberacao': self.observacoes_liberacao,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }


class NaoConformeRafibag(db.Model):
    """Modelo para controle de produtos não conformes e liberações do Rafibag"""
    __tablename__ = 'nao_conforme_rafibag'

    id = db.Column(db.Integer, primary_key=True)
    numero_nc = db.Column(db.Integer, unique=True, nullable=False)
    data_lancamento = db.Column(db.Date, nullable=False, default=hoje, index=True)
    hora_lancamento = db.Column(db.String(5))

    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_rafibag.id'))
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'))
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_rafibag.id'))

    setor = db.Column(db.String(100), nullable=False, index=True)
    tipo_falha = db.Column(db.String(100), nullable=False, index=True)
    observacoes = db.Column(db.Text)
    descricao_produto = db.Column(db.Text)

    assinatura = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='aberta', index=True)

    data_liberacao = db.Column(db.Date)
    hora_liberacao = db.Column(db.String(5))
    observacoes_liberacao = db.Column(db.Text)

    data_criacao = db.Column(db.DateTime, default=agora)

    maquina = db.relationship('MaquinaRafibag', backref='nao_conformes_rafibag')
    produto = db.relationship('Produto', backref='nao_conformes_rafibag')
    funcionario = db.relationship('FuncionarioRafibag', backref='nao_conformes_rafibag')

    def __repr__(self):
        return f'<NaoConformeRafibag NC#{self.numero_nc} - {self.tipo_falha}>'

    def to_dict(self):
        return {
            'id': self.id,
            'numero_nc': self.numero_nc,
            'data_lancamento': self.data_lancamento.isoformat() if self.data_lancamento else None,
            'hora_lancamento': self.hora_lancamento,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'produto_id': self.produto_id,
            'produto_nome': self.produto.nome if self.produto else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario.nome_completo if self.funcionario else None,
            'setor': self.setor,
            'tipo_falha': self.tipo_falha,
            'observacoes': self.observacoes,
            'descricao_produto': self.descricao_produto,
            'assinatura': self.assinatura,
            'status': self.status,
            'data_liberacao': self.data_liberacao.isoformat() if self.data_liberacao else None,
            'hora_liberacao': self.hora_liberacao,
            'observacoes_liberacao': self.observacoes_liberacao,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }


class NaoConformeSupra(db.Model):
    """Modelo para controle de produtos não conformes e liberações do Supra"""
    __tablename__ = 'nao_conforme_supra'

    id = db.Column(db.Integer, primary_key=True)
    numero_nc = db.Column(db.Integer, unique=True, nullable=False)  # Número sequencial da NC
    data_lancamento = db.Column(db.Date, nullable=False, default=hoje, index=True)
    hora_lancamento = db.Column(db.String(5))  # HH:MM

    # Supra utiliza as mesmas máquinas/produtos/funcionários da Tecelagem Bag
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'))
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'))
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_tec_bag.id'))

    setor = db.Column(db.String(100), nullable=False, index=True)
    tipo_falha = db.Column(db.String(100), nullable=False, index=True)
    observacoes = db.Column(db.Text)
    descricao_produto = db.Column(db.Text)

    assinatura = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='aberta', index=True)

    data_liberacao = db.Column(db.Date)
    hora_liberacao = db.Column(db.String(5))
    observacoes_liberacao = db.Column(db.Text)

    data_criacao = db.Column(db.DateTime, default=agora)

    maquina = db.relationship('Maquina', backref='nao_conformes_supra')
    produto = db.relationship('Produto', backref='nao_conformes_supra')
    funcionario = db.relationship('Funcionario', backref='nao_conformes_supra')

    def __repr__(self):
        return f'<NaoConformeSupra NC#{self.numero_nc} - {self.tipo_falha}>'

    def to_dict(self):
        return {
            'id': self.id,
            'numero_nc': self.numero_nc,
            'data_lancamento': self.data_lancamento.isoformat() if self.data_lancamento else None,
            'hora_lancamento': self.hora_lancamento,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'produto_id': self.produto_id,
            'produto_nome': self.produto.nome if self.produto else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario.nome_completo if self.funcionario else None,
            'setor': self.setor,
            'tipo_falha': self.tipo_falha,
            'observacoes': self.observacoes,
            'descricao_produto': self.descricao_produto,
            'assinatura': self.assinatura,
            'status': self.status,
            'data_liberacao': self.data_liberacao.isoformat() if self.data_liberacao else None,
            'hora_liberacao': self.hora_liberacao,
            'observacoes_liberacao': self.observacoes_liberacao,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }


class AparaSupra(db.Model):
    """Modelo para controle de aparas do setor Supra (Tecelagem BAG)"""
    __tablename__ = 'aparas_supra'

    id = db.Column(db.Integer, primary_key=True)
    turno = db.Column(db.String(20), nullable=False)
    data_apara = db.Column(db.Date, nullable=False, default=hoje)
    hora_apara = db.Column(db.String(5))  # HH:MM
    peso_kg = db.Column(db.Numeric(10, 2), nullable=False)
    descricao = db.Column(db.Text)
    acao_corretiva = db.Column(db.Text)
    data_registro = db.Column(db.DateTime, default=agora)

    def __repr__(self):
        return f'<AparaSupra {self.turno} - {self.peso_kg}kg>'

    def to_dict(self):
        return {
            'id': self.id,
            'turno': self.turno,
            'data_apara': self.data_apara.isoformat() if self.data_apara else None,
            'hora_apara': self.hora_apara,
            'peso_kg': float(self.peso_kg) if self.peso_kg else 0,
            'descricao': self.descricao,
            'acao_corretiva': self.acao_corretiva,
            'data_registro': self.data_registro.isoformat() if self.data_registro else None
        }


class ConfiguracaoPreventiva(db.Model):
    """Modelo para configuração de ativação/desativação de manutenções preventivas por setor"""
    __tablename__ = 'configuracoes_preventivas'
    
    id = db.Column(db.Integer, primary_key=True)
    setor = db.Column(db.String(50), unique=True, nullable=False)
    preventivas_ativas = db.Column(db.Boolean, default=True)
    data_alteracao = db.Column(db.DateTime, default=agora)
    usuario_alteracao = db.Column(db.String(100), nullable=True)
    
    def __repr__(self):
        return f'<ConfiguracaoPreventiva {self.setor} - {"Ativas" if self.preventivas_ativas else "Pausadas"}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'setor': self.setor,
            'preventivas_ativas': self.preventivas_ativas,
            'data_alteracao': self.data_alteracao.isoformat() if self.data_alteracao else None,
            'usuario_alteracao': self.usuario_alteracao
        }


class PreventivaPolijuta(db.Model):
    """Modelo para manutenções preventivas individuais da Polijuta"""
    __tablename__ = 'preventivas_polijuta'
    
    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_tec_bag.id'), nullable=True)
    funcionario_nome = db.Column(db.String(200), nullable=True)  # Nome do funcionário (texto livre)
    
    # Informações da preventiva
    descricao = db.Column(db.Text, nullable=True)  # Descrição da preventiva
    data_inicio = db.Column(db.DateTime, nullable=False, default=agora)
    data_fim = db.Column(db.DateTime, nullable=True)
    duracao_minutos = db.Column(db.Integer, nullable=True)
    
    # Status: 'ativa', 'pausada', 'concluida'
    status = db.Column(db.String(20), default='ativa')
    
    # Histórico de pausas/retomadas (JSON com lista de timestamps)
    historico_status = db.Column(db.Text, nullable=True)
    
    # Relacionamentos
    maquina = db.relationship('Maquina', backref='preventivas_polijuta', lazy=True)
    funcionario = db.relationship('Funcionario', backref='preventivas_registradas', lazy=True)
    
    # Auditoria
    usuario_criacao = db.Column(db.String(100), nullable=True)
    data_criacao = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<PreventivaPolijuta {self.id} - Máquina {self.maquina_id} - {self.status}>'
    
    def calcular_duracao(self):
        """Calcula a duração da preventiva em minutos"""
        if self.data_inicio and self.data_fim:
            duracao = self.data_fim - self.data_inicio
            self.duracao_minutos = int(duracao.total_seconds() / 60)
        return self.duracao_minutos
    
    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario_nome or (self.funcionario.nome_completo if self.funcionario else None),
            'descricao': self.descricao,
            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'duracao_minutos': self.duracao_minutos,
            'status': self.status,
            'historico_status': self.historico_status,
            'usuario_criacao': self.usuario_criacao,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }


class TipoTecido(db.Model):
    """Modelo para tipos de tecidos utilizados nas máquinas e metas"""
    __tablename__ = 'tipos_tecido_tec_bag'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)  # Ex: CORPO 90, FUNDO 100, PAINEL
    codigo = db.Column(db.String(20), unique=True, nullable=False)  # Código único
    descricao = db.Column(db.Text)  # Descrição do tipo de tecido
    categoria = db.Column(db.String(50))  # CORPO, FUNDO, PAINEL, ETC
    gramatura_minima = db.Column(db.Numeric(8, 2))  # Gramatura mínima em g/m²
    gramatura_maxima = db.Column(db.Numeric(8, 2))  # Gramatura máxima em g/m²
    largura_nominal = db.Column(db.Numeric(6, 3))  # Largura nominal em metros
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<TipoTecido {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'codigo': self.codigo,
            'descricao': self.descricao,
            'categoria': self.categoria,
            'gramatura_minima': float(self.gramatura_minima) if self.gramatura_minima else None,
            'gramatura_maxima': float(self.gramatura_maxima) if self.gramatura_maxima else None,
            'largura_nominal': float(self.largura_nominal) if self.largura_nominal else None,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }


class TipoTecidoSupra(db.Model):
    """Tipos de tecidos cadastrados exclusivamente para o módulo SUPRA."""
    __tablename__ = 'tipos_tecido_supra'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    descricao = db.Column(db.Text)
    categoria = db.Column(db.String(50))
    gramatura_minima = db.Column(db.Numeric(8, 2))
    gramatura_maxima = db.Column(db.Numeric(8, 2))
    largura_nominal = db.Column(db.Numeric(6, 3))
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=agora)
    atualizado_em = db.Column(db.DateTime, default=agora, onupdate=agora)

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'codigo': self.codigo,
            'descricao': self.descricao,
            'categoria': self.categoria,
            'gramatura_minima': float(self.gramatura_minima) if self.gramatura_minima else None,
            'gramatura_maxima': float(self.gramatura_maxima) if self.gramatura_maxima else None,
            'largura_nominal': float(self.largura_nominal) if self.largura_nominal else None,
            'ativo': self.ativo,
            'criado_em': self.criado_em.isoformat() if self.criado_em else None,
            'atualizado_em': self.atualizado_em.isoformat() if self.atualizado_em else None
        }


class PreventivaRafibag(db.Model):
    """Modelo para manutenções preventivas individuais do Rafibag"""
    __tablename__ = 'preventivas_rafibag'
    
    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_rafibag.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_rafibag.id'), nullable=True)
    funcionario_nome = db.Column(db.String(200), nullable=True)
    
    descricao = db.Column(db.Text, nullable=True)
    data_inicio = db.Column(db.DateTime, nullable=False, default=agora)
    data_fim = db.Column(db.DateTime, nullable=True)
    duracao_minutos = db.Column(db.Integer, nullable=True)
    
    status = db.Column(db.String(20), default='ativa')  # ativa, pausada, concluida
    historico_status = db.Column(db.Text, nullable=True)
    
    maquina = db.relationship('MaquinaRafibag', backref='preventivas_rafibag', lazy=True)
    funcionario = db.relationship('FuncionarioRafibag', backref='preventivas_registradas', lazy=True)
    
    usuario_criacao = db.Column(db.String(100), nullable=True)
    data_criacao = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<PreventivaRafibag {self.id} - Máquina {self.maquina_id} - {self.status}>'
    
    def calcular_duracao(self):
        if self.data_inicio and self.data_fim:
            duracao = self.data_fim - self.data_inicio
            self.duracao_minutos = int(duracao.total_seconds() / 60)
        return self.duracao_minutos
    
    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario_nome or (self.funcionario.nome_completo if self.funcionario else None),
            'descricao': self.descricao,
            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'duracao_minutos': self.duracao_minutos,
            'status': self.status,
            'historico_status': self.historico_status,
            'usuario_criacao': self.usuario_criacao,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }


class PreventivaSupra(db.Model):
    """Modelo para manutenções preventivas individuais do Supra"""
    __tablename__ = 'preventivas_supra'
    
    id = db.Column(db.Integer, primary_key=True)
    maquina_id = db.Column(db.Integer, db.ForeignKey('maquinas_tec_bag.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionarios_tec_bag.id'), nullable=True)
    funcionario_nome = db.Column(db.String(200), nullable=True)
    
    descricao = db.Column(db.Text, nullable=True)
    data_inicio = db.Column(db.DateTime, nullable=False, default=agora)
    data_fim = db.Column(db.DateTime, nullable=True)
    duracao_minutos = db.Column(db.Integer, nullable=True)
    
    status = db.Column(db.String(20), default='ativa')
    historico_status = db.Column(db.Text, nullable=True)
    
    maquina = db.relationship('Maquina', backref='preventivas_supra', lazy=True)
    funcionario = db.relationship('Funcionario', backref='preventivas_supra_registradas', lazy=True)
    
    usuario_criacao = db.Column(db.String(100), nullable=True)
    data_criacao = db.Column(db.DateTime, default=agora)
    data_atualizacao = db.Column(db.DateTime, default=agora, onupdate=agora)
    
    def __repr__(self):
        return f'<PreventivaSupra {self.id} - Máquina {self.maquina_id} - {self.status}>'
    
    def calcular_duracao(self):
        if self.data_inicio and self.data_fim:
            duracao = self.data_fim - self.data_inicio
            self.duracao_minutos = int(duracao.total_seconds() / 60)
        return self.duracao_minutos
    
    def to_dict(self):
        return {
            'id': self.id,
            'maquina_id': self.maquina_id,
            'maquina_nome': self.maquina.nome if self.maquina else None,
            'maquina_codigo': self.maquina.codigo if self.maquina else None,
            'funcionario_id': self.funcionario_id,
            'funcionario_nome': self.funcionario_nome or (self.funcionario.nome_completo if self.funcionario else None),
            'descricao': self.descricao,
            'data_inicio': self.data_inicio.isoformat() if self.data_inicio else None,
            'data_fim': self.data_fim.isoformat() if self.data_fim else None,
            'duracao_minutos': self.duracao_minutos,
            'status': self.status,
            'historico_status': self.historico_status,
            'usuario_criacao': self.usuario_criacao,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }
