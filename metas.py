from flask import Blueprint, request, jsonify, send_file
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from app.models.user import db
from app.models.Tecelagem import MetaPremiacao, LeituraContador, Maquina, MetaPremiacaoTecLeve, MetaPremiacaoSupra, LeituraContadorTecLeve, LeituraContadorSupra, MaquinaTecLeve, MaquinaSupra
from app.models.funcionario import Funcionario
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_
from app.utils.timezone import agora, hoje

metas_bp = Blueprint('metas', __name__)


def _meta_model(setor):
    setor_normalizado = str(setor or '').upper()
    if setor_normalizado == 'TEC_LEVE':
        return MetaPremiacaoTecLeve
    if setor_normalizado == 'SUPRA':
        return MetaPremiacaoSupra
    return MetaPremiacao


def _normalize_gramaturas(raw):
    if raw is None:
        return None

    if isinstance(raw, (list, tuple)):
        parts = raw
    else:
        parts = str(raw).split(',')

    cleaned = []
    for part in parts:
        value = str(part).strip()
        if not value:
            continue
        value = value.replace(',', '.')
        try:
            float(value)
        except ValueError as exc:
            raise ValueError('Gramatura inválida') from exc
        cleaned.append(value)

    return ','.join(cleaned) if cleaned else None


def _parse_gramaturas(raw):
    if not raw:
        return []

    parts = raw if isinstance(raw, (list, tuple)) else str(raw).split(',')
    values = []
    for part in parts:
        value = str(part).strip()
        if not value:
            continue
        try:
            values.append(float(value.replace(',', '.')))
        except ValueError:
            continue
    return values


def _gramatura_matches(meta_gramatura, gramatura_item, tolerance=0.001):
    if gramatura_item is None:
        return False

    candidatos_item = [float(gramatura_item)]
    if gramatura_item < 10:
        candidatos_item.append(float(gramatura_item) * 1000)
    else:
        candidatos_item.append(float(gramatura_item) / 1000)

    for value in _parse_gramaturas(meta_gramatura):
        candidatos_meta = [float(value)]
        if value < 10:
            candidatos_meta.append(float(value) * 1000)
        else:
            candidatos_meta.append(float(value) / 1000)

        if any(abs(item - meta) <= tolerance for item in candidatos_item for meta in candidatos_meta):
            return True
    return False

@metas_bp.route('/metas', methods=['GET'])
def get_metas():
    """Listar todas as metas de premiação"""
    try:
        setor = request.args.get('setor', '')
        ModelMeta = _meta_model(setor)
        metas = ModelMeta.query.order_by(ModelMeta.percentual_minimo.asc()).all()
        
        return jsonify({
            'success': True,
            'data': [meta.to_dict() for meta in metas]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@metas_bp.route('/metas', methods=['POST'])
def create_meta():
    """Criar nova meta de premiação"""
    try:
        data = request.get_json()
        setor = data.get('setor', '') or request.args.get('setor', '')
        ModelMeta = _meta_model(setor)

        # Validações
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        
        if not data.get('tipo') in ['INDIVIDUAL', 'EQUIPE', 'MAQUINA']:
            return jsonify({'success': False, 'error': 'Tipo inválido'}), 400
        
        if not data.get('periodo_avaliacao') in ['DIARIO', 'SEMANAL', 'MENSAL']:
            return jsonify({'success': False, 'error': 'Período de avaliação inválido'}), 400
        
        try:
            gramatura = _normalize_gramaturas(data.get('gramatura'))
        except ValueError as exc:
            return jsonify({'success': False, 'error': str(exc)}), 400

        meta = ModelMeta(
            nome=data['nome'],
            tipo=data['tipo'],
            percentual_minimo=data['percentual_minimo'],
            valor_premio=data['valor_premio'],
            periodo_avaliacao=data['periodo_avaliacao'],
            turno=data.get('turno'),
            tipo_tecido=data.get('tipo_tecido'),
            gramatura=gramatura,
            largura=data.get('largura'),
            meta_metros=data.get('meta_metros'),
            valor_por_percentual=data.get('valor_por_percentual'),
            percentual_maximo=data.get('percentual_maximo'),
            ativo=data.get('ativo', True),
            descricao=data.get('descricao'),
            observacoes=data.get('observacoes')
        )
        
        db.session.add(meta)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': meta.to_dict(),
            'message': 'Meta criada com sucesso'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@metas_bp.route('/metas/<int:meta_id>', methods=['GET'])
def get_meta(meta_id):
    """Obter uma meta específica"""
    try:
        setor = request.args.get('setor', '')
        meta = _meta_model(setor).query.get_or_404(meta_id)
        return jsonify({
            'success': True,
            'data': meta.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@metas_bp.route('/metas/<int:meta_id>', methods=['PUT'])
def update_meta(meta_id):
    """Atualizar meta de premiação"""
    try:
        data = request.get_json()
        setor = data.get('setor', '') or request.args.get('setor', '')
        meta = _meta_model(setor).query.get_or_404(meta_id)
        
        if 'nome' in data:
            meta.nome = data['nome']
        if 'tipo' in data:
            if data['tipo'] not in ['INDIVIDUAL', 'EQUIPE', 'MAQUINA']:
                return jsonify({'success': False, 'error': 'Tipo inválido'}), 400
            meta.tipo = data['tipo']
        if 'percentual_minimo' in data:
            meta.percentual_minimo = data['percentual_minimo']
        if 'valor_premio' in data:
            meta.valor_premio = data['valor_premio']
        if 'periodo_avaliacao' in data:
            if data['periodo_avaliacao'] not in ['DIARIO', 'SEMANAL', 'MENSAL']:
                return jsonify({'success': False, 'error': 'Período inválido'}), 400
            meta.periodo_avaliacao = data['periodo_avaliacao']
        if 'turno' in data:
            meta.turno = data['turno'] if data['turno'] else None
        if 'tipo_tecido' in data:
            meta.tipo_tecido = data['tipo_tecido'] if data['tipo_tecido'] else None
        if 'gramatura' in data:
            try:
                meta.gramatura = _normalize_gramaturas(data['gramatura'])
            except ValueError as exc:
                return jsonify({'success': False, 'error': str(exc)}), 400
        if 'largura' in data:
            # Largura pode vir como float ou string
            if data['largura']:
                if isinstance(data['largura'], str):
                    meta.largura = float(data['largura'].replace(',', '.'))
                else:
                    meta.largura = float(data['largura'])
            else:
                meta.largura = None
        if 'meta_metros' in data:
            meta.meta_metros = float(data['meta_metros']) if data['meta_metros'] else None
        if 'valor_por_percentual' in data:
            meta.valor_por_percentual = float(data['valor_por_percentual']) if data['valor_por_percentual'] else None
        if 'percentual_maximo' in data:
            meta.percentual_maximo = float(data['percentual_maximo']) if data['percentual_maximo'] else None
        if 'ativo' in data:
            meta.ativo = data['ativo']
        if 'descricao' in data:
            meta.descricao = data['descricao']
        if 'observacoes' in data:
            meta.observacoes = data['observacoes']
        
        meta.data_atualizacao = agora()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': meta.to_dict(),
            'message': 'Meta atualizada com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@metas_bp.route('/metas/<int:meta_id>', methods=['DELETE'])
def delete_meta(meta_id):
    """Excluir meta de premiação"""
    try:
        setor = request.args.get('setor', '')
        meta = _meta_model(setor).query.get_or_404(meta_id)
        
        db.session.delete(meta)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Meta excluída com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@metas_bp.route('/metas/ranking', methods=['GET'])
def get_ranking_premiacao():
    """Obter ranking de premiações baseado nas leituras do mês atual"""
    try:
        tipo = request.args.get('tipo', 'INDIVIDUAL')
        funcoes_permitidas = ['coringa', 'tecelao', 'tecelão']
        setor = request.args.get('setor', '')
        is_tec_leve = setor.upper() == 'TEC_LEVE'
        is_supra = setor.upper() == 'SUPRA'
        L = LeituraContadorTecLeve if is_tec_leve else (LeituraContadorSupra if is_supra else LeituraContador)
        M = MaquinaTecLeve if is_tec_leve else (MaquinaSupra if is_supra else Maquina)
        ModelMeta = _meta_model(setor)
        
        # Período: mês atual
        hoje = agora().date()
        primeiro_dia = hoje.replace(day=1)
        
        if tipo == 'INDIVIDUAL':
            ranking = db.session.query(
                L.funcionario.label('id'),
                func.coalesce(Funcionario.nome_completo, L.funcionario).label('nome'),
                func.sum(L.producao_metros).label('producao_total'),
                func.sum(L.meta_producao_metros).label('meta_total'),
                func.count(L.id).label('total_leituras'),
                L.turno.label('turno')
            ).outerjoin(
                Funcionario, Funcionario.id == func.cast(L.funcionario, db.Integer)
            ).filter(
                L.data_leitura >= primeiro_dia,
                L.producao_metros.isnot(None),
                L.producao_metros > 0,
                L.producao_metros < 10000,
                L.funcionario.isnot(None)
            ).group_by(
                L.funcionario,
                L.turno,
                func.coalesce(Funcionario.nome_completo, L.funcionario)
            ).all()
            
        elif tipo == 'EQUIPE':
            ranking = db.session.query(
                L.turno.label('id'),
                L.turno.label('nome'),
                func.sum(L.producao_metros).label('producao_total'),
                func.sum(L.meta_producao_metros).label('meta_total'),
                func.count(L.id).label('total_leituras')
            ).filter(
                L.data_leitura >= primeiro_dia,
                L.producao_metros.isnot(None),
                L.producao_metros > 0,
                L.producao_metros < 10000
            ).group_by(
                L.turno
            ).all()
            
        else:  # MAQUINA
            ranking = db.session.query(
                M.id.label('id'),
                M.nome.label('nome'),
                func.sum(L.producao_metros).label('producao_total'),
                func.sum(L.meta_producao_metros).label('meta_total'),
                func.count(L.id).label('total_leituras')
            ).join(
                L, L.maquina_id == M.id
            ).filter(
                L.data_leitura >= primeiro_dia,
                L.producao_metros.isnot(None),
                L.producao_metros > 0,
                L.producao_metros < 10000
            ).group_by(
                M.id, M.nome
            ).all()
        
        # Calcular percentuais e verificar premiações
        resultado = []
        metas_ativas = ModelMeta.query.filter_by(tipo=tipo, ativo=True).order_by(
            ModelMeta.percentual_minimo.asc()
        ).all()
        
        for item in ranking:
            producao = float(item.producao_total) if item.producao_total else 0
            meta = float(item.meta_total) if item.meta_total else 0
            percentual = (producao / meta * 100) if meta > 0 else 0
            
            # Obter turno (se aplicável)
            turno_item = getattr(item, 'turno', None) if tipo == 'INDIVIDUAL' else item.nome
            
            # Verificar quais metas foram atingidas
            premiacoes = []
            for meta_premio in metas_ativas:
                
                # Verificar se a meta é específica para um turno
                if meta_premio.turno and tipo == 'INDIVIDUAL':
                    turnos_meta = [t.strip() for t in meta_premio.turno.split(',')]
                    if turno_item not in turnos_meta:
                        continue
                
                # Verificar se a meta é específica para tipo de tecido
                if meta_premio.tipo_tecido:
                    if tipo == 'INDIVIDUAL':
                        tipo_tecido_query = db.session.query(L.tipo_tecido).filter(
                            L.funcionario == str(item.id),
                            L.turno == turno_item,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    elif tipo == 'EQUIPE':
                        tipo_tecido_query = db.session.query(L.tipo_tecido).filter(
                            L.turno == item.nome,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    else:  # MAQUINA
                        tipo_tecido_query = db.session.query(L.tipo_tecido).filter(
                            L.maquina_id == item.id,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    
                    tipo_tecido_item = tipo_tecido_query[0] if tipo_tecido_query else None
                    
                    if meta_premio.tipo_tecido != 'AMBOS' and tipo_tecido_item != meta_premio.tipo_tecido:
                        continue
                
                # Verificar gramatura específica (se definida na meta)
                if meta_premio.gramatura:
                    if tipo == 'INDIVIDUAL':
                        gramatura_query = db.session.query(L.gramatura).filter(
                            L.funcionario == str(item.id),
                            L.turno == turno_item,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    elif tipo == 'EQUIPE':
                        gramatura_query = db.session.query(L.gramatura).filter(
                            L.turno == item.nome,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    else:  # MAQUINA
                        gramatura_query = db.session.query(L.gramatura).filter(
                            L.maquina_id == item.id,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    
                    gramatura_item = float(gramatura_query[0]) if gramatura_query and gramatura_query[0] else None
                    
                    if gramatura_item and not _gramatura_matches(meta_premio.gramatura, gramatura_item):
                        continue
                
                # Verificar largura específica (se definida na meta)
                if meta_premio.largura:
                    # Buscar largura das leituras
                    if tipo == 'INDIVIDUAL':
                        largura_query = db.session.query(LeituraContador.largura).filter(
                            LeituraContador.funcionario == str(item.id),
                            LeituraContador.turno == turno_item,
                            LeituraContador.data_leitura >= primeiro_dia
                        ).first()
                    elif tipo == 'EQUIPE':
                        largura_query = db.session.query(L.largura).filter(
                            L.turno == item.nome,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    else:  # MAQUINA
                        largura_query = db.session.query(L.largura).filter(
                            L.maquina_id == item.id,
                            L.data_leitura >= primeiro_dia
                        ).first()
                    
                    largura_item = float(largura_query[0]) if largura_query and largura_query[0] else None
                    
                    # Se largura não corresponde, pular
                    if largura_item and abs(largura_item - float(meta_premio.largura)) > 0.001:
                        continue
                
                # Pagar somente se atingir mais de 1% acima da meta mínima
                if percentual > float(meta_premio.percentual_minimo):
                    # Calcular valor com premiação progressiva
                    valor_base = float(meta_premio.valor_premio)
                    valor_total = valor_base
                    
                    if meta_premio.valor_por_percentual and meta_premio.percentual_maximo:
                        # Calcular quantos % acima da meta mínima
                        percentual_acima = percentual - float(meta_premio.percentual_minimo)
                        percentual_max = float(meta_premio.percentual_maximo) - float(meta_premio.percentual_minimo)
                        
                        # Limitar ao percentual máximo
                        percentual_bonus = min(percentual_acima, percentual_max)
                        
                        # Arredondar para baixo - pagar apenas por percentuais completos
                        # Ex: 3,8% acima = paga por 3% completos = 3 x R$ 50 = R$ 150 de bônus adicional
                        percentual_bonus_inteiro = int(percentual_bonus)
                        
                        # Pagar bônus por cada percentual completo acima da meta
                        if percentual_bonus_inteiro > 0:
                            valor_adicional = percentual_bonus_inteiro * float(meta_premio.valor_por_percentual)
                            valor_total = valor_base + valor_adicional
                    
                    premiacoes.append({
                        'id': meta_premio.id,
                        'nome_meta': meta_premio.nome,
                        'valor_base': valor_base,
                        'valor_total': valor_total,
                        'valor_premio': valor_total  # Mantém compatibilidade
                    })
                    
                    # REGRA: Operador só pode conquistar UMA meta - sempre a PRIMEIRA
                    break
            
            resultado.append({
                'id': item.id,
                'nome': item.nome,
                'turno': turno_item if tipo == 'INDIVIDUAL' else None,  # Adicionar turno
                'producao_total': producao,
                'meta_total': meta,
                'percentual': percentual,
                'total_leituras': item.total_leituras,
                'premiacoes': premiacoes
            })
        
        # Ordenar por percentual (decrescente)
        resultado.sort(key=lambda x: x['percentual'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': resultado
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@metas_bp.route('/metas/relatorio-premiacao', methods=['GET'])
def relatorio_premiacao():
    """Gerar relatório de premiações a pagar por colaborador - usa mesma lógica do ranking"""
    try:
        formato = request.args.get('formato', '').lower()
        periodo = request.args.get('periodo', 'mes_atual')
        turno_filtro = request.args.get('turno', '')
        tipo_tecido = request.args.get('tipo_tecido', '')
        setor = request.args.get('setor', '')
        is_tec_leve = setor.upper() == 'TEC_LEVE'
        is_supra = setor.upper() == 'SUPRA'
        L = LeituraContadorTecLeve if is_tec_leve else (LeituraContadorSupra if is_supra else LeituraContador)
        M = MaquinaTecLeve if is_tec_leve else (MaquinaSupra if is_supra else Maquina)
        ModelMeta = _meta_model(setor)
        funcoes_permitidas = ['coringa', 'tecelao', 'tecelão']

        # Subquery de maquina_ids filtrada por setor (para SUPRA e similares)
        setor_maq_ids = None
        if setor and not is_tec_leve:
            setor_maq_ids = db.session.query(M.id).filter(M.setor.ilike(f'%{setor}%'))
        
        # Definir range de datas baseado no período
        hoje = agora().date()
        
        if periodo == 'personalizado':
            data_inicio_str = request.args.get('data_inicio')
            data_fim_str = request.args.get('data_fim')
            
            if not data_inicio_str or not data_fim_str:
                return jsonify({'success': False, 'error': 'Datas de início e fim são obrigatórias para período personalizado'}), 400
            
            try:
                data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d').date()
                data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'success': False, 'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400
            
            if data_inicio > data_fim:
                return jsonify({'success': False, 'error': 'Data de início deve ser anterior à data de fim'}), 400
                
        elif periodo == 'mes_atual':
            data_inicio = hoje.replace(day=1)
            data_fim = hoje
        elif periodo == 'mes_passado':
            primeiro_dia_mes_atual = hoje.replace(day=1)
            ultimo_dia_mes_passado = primeiro_dia_mes_atual - timedelta(days=1)
            data_inicio = ultimo_dia_mes_passado.replace(day=1)
            data_fim = ultimo_dia_mes_passado
        elif periodo == 'semana_atual':
            data_inicio = hoje - timedelta(days=hoje.weekday())
            data_fim = hoje
        elif periodo == 'semana_passada':
            data_inicio = hoje - timedelta(days=hoje.weekday() + 7)
            data_fim = data_inicio + timedelta(days=6)
        elif periodo == 'ultimos_7':
            data_inicio = hoje - timedelta(days=6)
            data_fim = hoje
        elif periodo == 'ultimos_15':
            data_inicio = hoje - timedelta(days=14)
            data_fim = hoje
        elif periodo == 'ultimos_30':
            data_inicio = hoje - timedelta(days=29)
            data_fim = hoje
        else:
            data_inicio = hoje.replace(day=1)
            data_fim = hoje
        
        # Ranking por operador (INDIVIDUAL)
        query = db.session.query(
            L.funcionario.label('id'),
            func.coalesce(Funcionario.nome_completo, L.funcionario).label('nome'),
            func.sum(L.producao_metros).label('producao_total'),
            func.count(L.id).label('total_leituras')
        ).outerjoin(
            Funcionario, Funcionario.id == func.cast(L.funcionario, db.Integer)
        ).filter(
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None),
            L.funcionario.isnot(None)
        )
        
        if turno_filtro:
            query = query.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            query = query.filter(L.maquina_id.in_(setor_maq_ids))
        if tipo_tecido:
            query = query.join(M, M.id == L.maquina_id).filter(
                M.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )
        
        ranking = query.group_by(
            L.funcionario,
            Funcionario.nome_completo
        ).all()
        
        ranking = list(ranking)
        ids_ja_incluidos = {r.id for r in ranking}
        
        # ===== BUSCAR FUNCIONÁRIOS QUE FORAM APENAS CORINGAS =====
        query_coringa = db.session.query(
            L.coringa.label('id'),
            func.coalesce(Funcionario.nome_completo, L.coringa).label('nome'),
            func.sum(L.producao_metros).label('producao_total'),
            func.count(L.id).label('total_leituras')
        ).outerjoin(
            Funcionario, Funcionario.id == func.cast(L.coringa, db.Integer)
        ).filter(
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None),
            L.coringa.isnot(None)
        )
        
        if turno_filtro:
            query_coringa = query_coringa.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            query_coringa = query_coringa.filter(L.maquina_id.in_(setor_maq_ids))
        if tipo_tecido:
            query_coringa = query_coringa.join(M, M.id == L.maquina_id).filter(
                M.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )
        
        coringas = query_coringa.group_by(
            L.coringa,
            Funcionario.nome_completo
        ).all()
        
        # Adicionar coringas que ainda não estão no ranking
        for coringa in coringas:
            if coringa.id not in ids_ja_incluidos:
                ranking.append(coringa)
                ids_ja_incluidos.add(coringa.id)
        
        # ===== BUSCAR FUNCIONÁRIOS QUE FORAM APENAS URDUMEIROS =====
        query_urdumeiro = db.session.query(
            L.urdumeiro.label('id'),
            func.coalesce(Funcionario.nome_completo, L.urdumeiro).label('nome'),
            func.sum(L.producao_metros).label('producao_total'),
            func.count(L.id).label('total_leituras')
        ).outerjoin(
            Funcionario, Funcionario.id == func.cast(L.urdumeiro, db.Integer)
        ).filter(
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None),
            L.urdumeiro.isnot(None)
        )
        
        if turno_filtro:
            query_urdumeiro = query_urdumeiro.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            query_urdumeiro = query_urdumeiro.filter(L.maquina_id.in_(setor_maq_ids))
        if tipo_tecido:
            query_urdumeiro = query_urdumeiro.join(M, M.id == L.maquina_id).filter(
                M.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )
        
        urdumeiros = query_urdumeiro.group_by(
            L.urdumeiro,
            Funcionario.nome_completo
        ).all()
        
        for urdumeiro in urdumeiros:
            if urdumeiro.id not in ids_ja_incluidos:
                ranking.append(urdumeiro)
                ids_ja_incluidos.add(urdumeiro.id)
        
        # Buscar metas ativas
        metas_ativas = ModelMeta.query.filter_by(tipo='INDIVIDUAL', ativo=True).order_by(
            ModelMeta.percentual_minimo.asc()
        ).all()
        
        metas_producao_ativas = ModelMeta.query.filter(
            ModelMeta.ativo == True,
            ModelMeta.meta_metros.isnot(None)
        ).order_by(
            ModelMeta.data_atualizacao.desc(),
            ModelMeta.id.desc()
        ).all()
        
        # ===== OTIMIZAÇÃO: BUSCAR TODAS AS LEITURAS DE UMA VEZ =====
        funcionario_ids = [item.id for item in ranking]
        
        leituras_todas_query = db.session.query(
            L, M.tipo_maquina
        ).join(
            M, M.id == L.maquina_id
        ).filter(
            L.funcionario.in_(funcionario_ids),
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None)
        )
        
        if turno_filtro:
            leituras_todas_query = leituras_todas_query.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            leituras_todas_query = leituras_todas_query.filter(L.maquina_id.in_(setor_maq_ids))
        if tipo_tecido:
            leituras_todas_query = leituras_todas_query.filter(M.tipo_maquina.ilike(f'%{tipo_tecido}%'))
        
        todas_leituras = leituras_todas_query.all()
        
        # Buscar TODAS as leituras onde esses funcionários foram CORINGA
        leituras_coringa_query = db.session.query(
            L, M.tipo_maquina
        ).join(
            M, M.id == L.maquina_id
        ).filter(
            L.coringa.in_(funcionario_ids),
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None)
        )
        
        if turno_filtro:
            leituras_coringa_query = leituras_coringa_query.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            leituras_coringa_query = leituras_coringa_query.filter(L.maquina_id.in_(setor_maq_ids))
        if tipo_tecido:
            leituras_coringa_query = leituras_coringa_query.filter(M.tipo_maquina.ilike(f'%{tipo_tecido}%'))
        
        leituras_coringa = leituras_coringa_query.all()
        
        # Buscar TODAS as leituras onde esses funcionários foram URDUMEIRO
        leituras_urdumeiro_query = db.session.query(
            L,
            M.tipo_maquina
        ).join(
            M, M.id == L.maquina_id
        ).filter(
            L.urdumeiro.in_(funcionario_ids),
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None)
        )
        
        if turno_filtro:
            leituras_urdumeiro_query = leituras_urdumeiro_query.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            leituras_urdumeiro_query = leituras_urdumeiro_query.filter(L.maquina_id.in_(setor_maq_ids))
        if tipo_tecido:
            leituras_urdumeiro_query = leituras_urdumeiro_query.filter(M.tipo_maquina.ilike(f'%{tipo_tecido}%'))
        
        leituras_urdumeiro = leituras_urdumeiro_query.all()
        
        # Agrupar leituras por funcionario_id (não por turno) para acesso rápido
        # Também criar dicionário para tipo_maquina por leitura_id
        from collections import defaultdict
        leituras_por_func = defaultdict(list)
        leituras_ids_por_func = defaultdict(set)  # Dedup por funcionário (não global)
        tipo_maquina_por_leitura = {}
        
        # Adicionar leituras como funcionário
        for leitura, tipo_maq in todas_leituras:
            leituras_por_func[leitura.funcionario].append(leitura)
            leituras_ids_por_func[leitura.funcionario].add(leitura.id)
            tipo_maquina_por_leitura[leitura.id] = tipo_maq
        
        # Adicionar leituras como coringa (dedup por funcionário, não global)
        for leitura, tipo_maq in leituras_coringa:
            if leitura.id not in leituras_ids_por_func[leitura.coringa]:
                leituras_por_func[leitura.coringa].append(leitura)
                leituras_ids_por_func[leitura.coringa].add(leitura.id)
            if leitura.id not in tipo_maquina_por_leitura:
                tipo_maquina_por_leitura[leitura.id] = tipo_maq
        
        # Adicionar leituras como urdumeiro (dedup por funcionário, não global)
        for leitura, tipo_maq in leituras_urdumeiro:
            if leitura.id not in leituras_ids_por_func[leitura.urdumeiro]:
                leituras_por_func[leitura.urdumeiro].append(leitura)
                leituras_ids_por_func[leitura.urdumeiro].add(leitura.id)
            if leitura.id not in tipo_maquina_por_leitura:
                tipo_maquina_por_leitura[leitura.id] = tipo_maq
        
        # Buscar tipos de tecido produzidos por cada funcionário em UMA QUERY
        # Incluir leituras onde foi funcionário, coringa ou urdumeiro
        tipos_query_func = db.session.query(
            L.funcionario,
            L.tipo_tecido
        ).distinct().filter(
            L.funcionario.in_(funcionario_ids),
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.tipo_tecido.isnot(None)
        )
        
        if turno_filtro:
            tipos_query_func = tipos_query_func.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            tipos_query_func = tipos_query_func.filter(L.maquina_id.in_(setor_maq_ids))
        
        tipos_produzidos_func = tipos_query_func.all()
        
        # Buscar tipos de tecido onde foram coringas
        tipos_query_coringa = db.session.query(
            L.coringa,
            L.tipo_tecido
        ).distinct().filter(
            L.coringa.in_(funcionario_ids),
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.tipo_tecido.isnot(None)
        )
        
        if turno_filtro:
            tipos_query_coringa = tipos_query_coringa.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            tipos_query_coringa = tipos_query_coringa.filter(L.maquina_id.in_(setor_maq_ids))
        
        tipos_produzidos_coringa = tipos_query_coringa.all()
        
        # Buscar tipos de tecido onde foram urdumeiros
        tipos_query_urdumeiro = db.session.query(
            L.urdumeiro,
            L.tipo_tecido
        ).distinct().filter(
            L.urdumeiro.in_(funcionario_ids),
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.tipo_tecido.isnot(None)
        )
        
        if turno_filtro:
            tipos_query_urdumeiro = tipos_query_urdumeiro.filter(L.turno == turno_filtro)
        if setor_maq_ids is not None:
            tipos_query_urdumeiro = tipos_query_urdumeiro.filter(L.maquina_id.in_(setor_maq_ids))
        
        tipos_produzidos_urdumeiro = tipos_query_urdumeiro.all()
        
        # Agrupar tipos por funcionario (não por turno)
        tipos_por_func = defaultdict(set)
        for func_id, tipo in tipos_produzidos_func:
            if tipo:
                tipos_por_func[func_id].add(tipo.strip().upper())
        for func_id, tipo in tipos_produzidos_coringa:
            if tipo:
                tipos_por_func[func_id].add(tipo.strip().upper())
        for func_id, tipo in tipos_produzidos_urdumeiro:
            if tipo:
                tipos_por_func[func_id].add(tipo.strip().upper())
        # ===== FIM DA OTIMIZAÇÃO =====
        
        # Função auxiliar para buscar meta de uma leitura (mesma lógica do modelo LeituraContador)
        def buscar_meta_leitura(leitura_obj, tipo_maquina_value):
            """Busca meta da leitura, usando meta salva ou buscando da tabela MetaPremiacao"""
            # Tentar usar meta salva
            if leitura_obj.meta_producao_metros:
                return float(leitura_obj.meta_producao_metros)
            
            # Se não tem meta salva, buscar da tabela
            tolerance = 0.05
            
            def _turno_matches(turno_meta, leitura_turno):
                if not turno_meta:
                    return True
                turnos_meta = [t.strip() for t in turno_meta.split(',')]
                return leitura_turno in turnos_meta if leitura_turno else False
            
            def _tipo_matches(tipo_meta, tipo_maq):
                if not tipo_meta or not tipo_maq:
                    return False
                meta_norm = tipo_meta.strip().upper()
                maq_norm = tipo_maq.strip().upper()
                return meta_norm == 'AMBOS' or meta_norm == maq_norm or meta_norm in maq_norm
            
            def _gramatura_matches(meta_gramatura, gram_leitura):
                if meta_gramatura is None:
                    return True
                if gram_leitura is None:
                    return False
                
                candidatos_leitura = [float(gram_leitura)]
                if gram_leitura < 10:
                    candidatos_leitura.append(float(gram_leitura) * 1000)
                else:
                    candidatos_leitura.append(float(gram_leitura) / 1000)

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
            
            def _largura_matches(meta_largura, larg_leitura):
                if larg_leitura is None or meta_largura is None:
                    return False
                try:
                    return abs(larg_leitura - float(meta_largura)) <= tolerance
                except (TypeError, ValueError):
                    return False
            
            tipo_leitura = leitura_obj.tipo_tecido or tipo_maquina_value
            gramatura_leitura = leitura_obj.gramatura
            largura_leitura = leitura_obj.largura
            
            meta_cadastrada = None
            
            # 1) turno + tipo + gramatura + largura
            if leitura_obj.turno and tipo_leitura and gramatura_leitura is not None and largura_leitura is not None:
                meta_cadastrada = next((m for m in metas_producao_ativas 
                    if _turno_matches(m.turno, leitura_obj.turno) 
                    and _tipo_matches(m.tipo_tecido, tipo_leitura) 
                    and _gramatura_matches(m.gramatura, gramatura_leitura) 
                    and _largura_matches(m.largura, largura_leitura)), None)
            
            # 2) turno + tipo + gramatura
            if not meta_cadastrada and leitura_obj.turno and tipo_leitura and gramatura_leitura is not None:
                meta_cadastrada = next((m for m in metas_producao_ativas 
                    if _turno_matches(m.turno, leitura_obj.turno) 
                    and _tipo_matches(m.tipo_tecido, tipo_leitura) 
                    and _gramatura_matches(m.gramatura, gramatura_leitura)), None)
            
            # 3) turno + tipo
            if not meta_cadastrada and leitura_obj.turno and tipo_leitura:
                meta_cadastrada = next((m for m in metas_producao_ativas 
                    if _turno_matches(m.turno, leitura_obj.turno) 
                    and _tipo_matches(m.tipo_tecido, tipo_leitura)), None)
            
            # 4) apenas tipo
            if not meta_cadastrada and tipo_leitura:
                meta_cadastrada = next((m for m in metas_producao_ativas 
                    if not m.turno 
                    and _tipo_matches(m.tipo_tecido, tipo_leitura)), None)
            
            # 5) apenas turno
            if not meta_cadastrada and leitura_obj.turno:
                meta_cadastrada = next((m for m in metas_producao_ativas 
                    if _turno_matches(m.turno, leitura_obj.turno) 
                    and not m.tipo_tecido), None)
            
            # Se encontrou, retornar o valor
            if meta_cadastrada and meta_cadastrada.meta_metros:
                return float(meta_cadastrada.meta_metros)
            
            return 0
        
        # Calcular premiações para OPERADORES (tecelões/coringas)
        resultado = []
        print(f"\n🔄 Iniciando cálculo de premiações para {len(ranking)} operadores...")
        for item in ranking:
            try:
                producao = float(item.producao_total) if item.producao_total and item.producao_total != 'MetaPremiacao' else 0
                # meta_total pode vir como None se não há meta_producao_metros nas leituras
                # Vamos recalcular a meta a partir das leituras individuais
                meta = 0
                
                # Buscar turno mais frequente do funcionário no período
                # Inclui leituras onde foi operador, coringa ou urdumeiro
                turno_operador = None
                try:
                    turno_query = db.session.query(
                        LeituraContador.turno,
                        func.count(LeituraContador.id).label('quantidade')
                    ).filter(
                        LeituraContador.data_leitura >= data_inicio,
                        LeituraContador.data_leitura <= data_fim,
                        or_(
                            LeituraContador.funcionario == item.id,
                            LeituraContador.coringa == item.id,
                            LeituraContador.urdumeiro == item.id
                        ),
                        LeituraContador.turno.isnot(None),
                        LeituraContador.turno != ''
                    )
                    
                    if turno_filtro:
                        turno_query = turno_query.filter(LeituraContador.turno == turno_filtro)
                    
                    turno_result = turno_query.group_by(LeituraContador.turno).order_by(func.count(LeituraContador.id).desc()).first()
                    
                    if turno_result:
                        turno_operador = turno_result[0]
                except Exception as e:
                    print(f"Erro ao buscar turno do funcionário {item.id}: {e}")
                    turno_operador = None
                    
            except (ValueError, TypeError) as e:
                print(f"Erro ao converter producao/meta para {item.id}: {str(e)}")
                continue
            
            # ===== USA DADOS PRÉ-CARREGADOS (sem queries - OTIIMIZADO) =====
            # Buscar leituras do funcionário (todos os turnos)
            # AGORA INCLUI leituras onde foi funcionário, coringa ou urdumeiro
            leituras_individuais = [l for l in leituras_por_func.get(item.id, []) if l.producao_metros and l.producao_metros > 0]
            
            # Recalcular produção total incluindo todas as leituras
            producao = sum(float(l.producao_metros) if l.producao_metros else 0 for l in leituras_individuais)
            
            # Calcular percentual individual de cada leitura
            percentuais_individuais = []
            meta_total_calculada = 0
            
            for leitura in leituras_individuais:
                prod = float(leitura.producao_metros) if leitura.producao_metros else 0

                # Buscar meta (salva ou da tabela MetaPremiacao)
                tipo_maq = tipo_maquina_por_leitura.get(leitura.id)
                meta_leitura = buscar_meta_leitura(leitura, tipo_maq)
                
                meta_total_calculada += meta_leitura
                if meta_leitura > 0 and prod > 0:
                    perc_individual = (prod / meta_leitura) * 100
                    percentuais_individuais.append(perc_individual)
            
            # Eficiência geral: produção total / meta total do período
            # (não é média simples dos percentuais por leitura)
            percentual = (producao / meta_total_calculada * 100) if meta_total_calculada > 0 else 0

            # MÉDIA DE ATINGIMENTO NO MESMO CRITÉRIO DO MODAL DE DETALHES
            # (usa meta_producao_metros da leitura ou busca da tabela, como em /metas/funcionario/<id>/detalhes)
            # Usa dados pré-carregados em vez de query (otimização N+1)
            leituras_modal = leituras_por_func.get(item.id, [])
            # Filtra apenas leituras com producao_metros não nulos
            leituras_modal = [l for l in leituras_modal if l.producao_metros is not None]
            percentuais_modal = []
            for leitura_modal in leituras_modal:
                prod_modal = float(leitura_modal.producao_metros) if leitura_modal.producao_metros else 0
                
                # Buscar meta (salva ou da tabela MetaPremiacao)
                tipo_maq_modal = tipo_maquina_por_leitura.get(leitura_modal.id)
                meta_modal = buscar_meta_leitura(leitura_modal, tipo_maq_modal)
                
                # IMPORTANTE: Só adicionar percentual se tiver meta válida
                # Senão estaria adicionando 0% e puxando a média para baixo
                if meta_modal > 0:
                    perc_modal = (prod_modal / meta_modal * 100)
                    percentuais_modal.append(perc_modal)

            media_atingimento_modal = sum(percentuais_modal) / len(percentuais_modal) if percentuais_modal else 0

            # Regra de premiação: usar média de atingimento como referência
            percentual_referencia_premio = media_atingimento_modal
            
            # Atualizar meta com a soma calculada
            meta = meta_total_calculada
            
            # Verificar quais metas foram atingidas
            premiacoes_conquistadas = []
            valor_total_premiacao = 0
            
            for meta_premio in metas_ativas:
                try:
                    # Verificar se a meta é específica para um turno
                    if meta_premio.turno:
                        # Meta específica para turno(s)
                        turnos_meta = [t.strip() for t in meta_premio.turno.split(',')]
                        # Se foi especificado filtro de turno OU se funcionário tem turno predominante
                        # verificar se o turno da meta corresponde
                        if turno_operador and turno_operador not in turnos_meta:
                            # Operador não está no turno desta meta, pular
                            continue
                    
                    # IMPORTANTE: Verificar se a meta tem tipo de tecido específico
                    # A meta só deve ser aplicada se o operador produziu nesse tipo de tecido
                    if meta_premio.tipo_tecido:
                        # Usa dados pré-carregados em vez de query (otimização N+1)
                        tipos_produzidos_set = tipos_por_func.get(item.id, set())
                        tipos_produzidos_list = list(tipos_produzidos_set)
                        
                        # Verificar se o tipo de tecido da meta está nos tipos produzidos
                        # Comparação case-insensitive e com strip para evitar problemas de espaços
                        meta_tipo_tecido = meta_premio.tipo_tecido.strip().upper()
                        encontrou_tipo = False
                        
                        for tipo_produzido in tipos_produzidos_list:
                            tipo_prod_normalizado = tipo_produzido.strip().upper()
                            # Verificar se são iguais ou se a meta está contida no tipo produzido
                            if meta_tipo_tecido == tipo_prod_normalizado or meta_tipo_tecido in tipo_prod_normalizado:
                                encontrou_tipo = True
                                break
                        
                        # Se não produziu neste tipo de tecido, pular esta meta
                        if not encontrou_tipo:
                            continue
                    
                    # Garantir conversão segura para float
                    try:
                        percentual_minimo = float(meta_premio.percentual_minimo) if meta_premio.percentual_minimo is not None else 0
                        valor_base = float(meta_premio.valor_premio) if meta_premio.valor_premio is not None else 0
                    except (ValueError, TypeError) as e:
                        print(f"Erro ao converter valores da meta {meta_premio.id}: percentual_minimo={meta_premio.percentual_minimo}, valor_premio={meta_premio.valor_premio}")
                        continue
                    
                    # Pagar conforme média de atingimento
                    if percentual_referencia_premio > percentual_minimo:
                        valor_meta = valor_base
                        
                        if meta_premio.valor_por_percentual and meta_premio.percentual_maximo:
                            try:
                                percentual_max_valor = float(meta_premio.percentual_maximo)
                                valor_por_percentual = float(meta_premio.valor_por_percentual)
                            except (ValueError, TypeError) as e:
                                print(f"Erro ao converter valores de bônus da meta {meta_premio.id}: {e}")
                                # Continua sem bônus
                                percentual_max_valor = None
                                valor_por_percentual = None
                            
                            if percentual_max_valor and valor_por_percentual:
                                percentual_acima = percentual_referencia_premio - percentual_minimo
                                percentual_max = percentual_max_valor - percentual_minimo
                                percentual_bonus = min(percentual_acima, percentual_max)
                                
                                # Arredondar para baixo - pagar apenas por percentuais completos
                                # Ex: 3,8% acima = paga por 3% completos = 3 x R$ 50 = R$ 150 de bônus adicional
                                percentual_bonus_inteiro = int(percentual_bonus)
                                
                                # Pagar bônus por cada percentual completo acima da meta
                                if percentual_bonus_inteiro > 0:
                                    valor_adicional = percentual_bonus_inteiro * valor_por_percentual
                                    valor_meta = valor_base + valor_adicional
                        
                        # REGRA: Operador só pode conquistar UMA meta - sempre a PRIMEIRA
                        premiacoes_conquistadas.append({
                            'nome_meta': meta_premio.nome,
                            'percentual_minimo': float(percentual_minimo),
                            'valor_base': float(valor_base),
                            'valor_total': float(valor_meta)
                        })
                        
                        valor_total_premiacao = valor_meta
                        
                        # Parar no primeiro prêmio conquistado
                        break
                except (ValueError, TypeError) as e:
                    print(f"Erro ao processar meta {meta_premio.id}: {e}")
                    continue
            
            resultado.append({
                'id': item.id,
                'nome': item.nome,
                'turno': turno_operador,  # Adicionar turno no retorno
                'producao_total': float(producao),
                'meta_total': float(meta),
                'percentual': float(percentual),
                'media_atingimento': float(media_atingimento_modal),
                'total_leituras': len(leituras_individuais),  # Conta real incluindo coringa/urdumeiro
                'premiacoes': premiacoes_conquistadas,
                'valor_total': float(valor_total_premiacao),
                'tipo': 'OPERADOR'
            })

        # ------------------------------------------------------------------
        # BLOCO URDUMEIROS
        # Urdumeiros recebem baseado na MÉDIA dos teares em que atuaram
        # (média das eficiências de cada máquina onde foram urdumeiro)
        # ------------------------------------------------------------------
        
        # Criar conjunto de IDs/nomes já processados como operadores para evitar duplicação
        ids_ja_processados = set()
        nomes_ja_processados = set()
        
        for item in resultado:
            ids_ja_processados.add(str(item['id']).strip())
            nomes_ja_processados.add(item['nome'].strip().upper())

        urdumeiros_query = db.session.query(LeituraContador.urdumeiro).filter(
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.urdumeiro.isnot(None),
            LeituraContador.urdumeiro != ''
        )

        if turno_filtro:
            urdumeiros_query = urdumeiros_query.filter(LeituraContador.turno == turno_filtro)

        if tipo_tecido:
            urdumeiros_query = urdumeiros_query.join(Maquina, Maquina.id == LeituraContador.maquina_id).filter(
                Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )

        nomes_urdumeiros = sorted({row[0] for row in urdumeiros_query.distinct().all()})

        for nome_urd in nomes_urdumeiros:
            # VERIFICAR SE JÁ FOI PROCESSADO COMO OPERADOR
            # Comparar como string para consistência com ids_ja_processados
            urd_id_str = str(nome_urd).strip()
            if urd_id_str in ids_ja_processados:
                continue  # Pular - já foi processado como operador
            
            # Verificar também por nome
            funcionario_urd_obj = None
            try:
                urd_id_check = int(str(nome_urd).strip())
                funcionario_urd_obj = Funcionario.query.get(urd_id_check)
                if funcionario_urd_obj and funcionario_urd_obj.nome_completo:
                    nome_urd_upper = funcionario_urd_obj.nome_completo.strip().upper()
                    if nome_urd_upper in nomes_ja_processados:
                        continue  # Pular - já foi processado como operador
            except (ValueError, TypeError):
                # Se não for numérico, comparar diretamente
                if str(nome_urd).strip().upper() in nomes_ja_processados:
                    continue
            
            # Buscar leituras individuais para este urdumeiro (com tipo_maquina)
            leituras_urd_query = db.session.query(
                LeituraContador,
                Maquina.tipo_maquina
            ).join(
                Maquina, Maquina.id == LeituraContador.maquina_id
            ).filter(
                LeituraContador.data_leitura >= data_inicio,
                LeituraContador.data_leitura <= data_fim,
                LeituraContador.producao_metros.isnot(None),
                LeituraContador.producao_metros > 0,
                LeituraContador.producao_metros < 10000,
                LeituraContador.urdumeiro == nome_urd
            )

            if turno_filtro:
                leituras_urd_query = leituras_urd_query.filter(LeituraContador.turno == turno_filtro)

            if tipo_tecido:
                leituras_urd_query = leituras_urd_query.filter(
                    Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')
                )

            leituras_urd_ind = leituras_urd_query.all()

            if not leituras_urd_ind:
                continue

            total_producao_urd = 0.0
            meta_total_urd = 0.0
            leituras_total_urd = 0
            # Agregar por máquina para cálculo de eficiência por máquina (premiação)
            producao_por_maq_urd = defaultdict(float)
            meta_por_maq_urd = defaultdict(float)
            # Percentuais por leitura (para média de atingimento consistente com modal)
            percentuais_leitura_urd = []

            for leitura_urd, tipo_maq_urd in leituras_urd_ind:
                p = float(leitura_urd.producao_metros) if leitura_urd.producao_metros else 0
                meta_urd_val = buscar_meta_leitura(leitura_urd, tipo_maq_urd)

                total_producao_urd += p
                meta_total_urd += meta_urd_val
                leituras_total_urd += 1

                producao_por_maq_urd[leitura_urd.maquina_id] += p
                meta_por_maq_urd[leitura_urd.maquina_id] += meta_urd_val

                if meta_urd_val > 0:
                    percentuais_leitura_urd.append((p / meta_urd_val) * 100.0)

            # Percentuais por máquina (para premiação)
            percentuais_maquinas = []
            for maq_id in producao_por_maq_urd:
                p_maq = producao_por_maq_urd[maq_id]
                m_maq = meta_por_maq_urd[maq_id]
                if m_maq > 0 and p_maq > 0:
                    percentuais_maquinas.append((p_maq / m_maq) * 100.0)

            # Eficiência geral (global) do período
            percentual_global_urd = (total_producao_urd / meta_total_urd * 100.0) if meta_total_urd > 0 else 0.0

            # MÉDIA das eficiências por máquina (critério de premiação do urdumeiro)
            media_atingimento_maquinas = (
                sum(percentuais_maquinas) / len(percentuais_maquinas)
                if percentuais_maquinas else 0.0
            )

            # Média de atingimento por leitura (para exibição no card, consistente com modal)
            media_atingimento_leitura_urd = (
                sum(percentuais_leitura_urd) / len(percentuais_leitura_urd)
                if percentuais_leitura_urd else 0.0
            )

            percentual_referencia_premio_urd = media_atingimento_maquinas

            # Buscar o turno mais frequente do urdumeiro no período
            turno_urdumeiro = None
            try:
                turno_query = db.session.query(
                    LeituraContador.turno,
                    func.count(LeituraContador.id).label('quantidade')
                ).filter(
                    LeituraContador.data_leitura >= data_inicio,
                    LeituraContador.data_leitura <= data_fim,
                    LeituraContador.urdumeiro == nome_urd,
                    LeituraContador.turno.isnot(None),
                    LeituraContador.turno != ''
                ).group_by(LeituraContador.turno).order_by(func.count(LeituraContador.id).desc()).first()
                
                if turno_query:
                    turno_urdumeiro = turno_query[0]
            except Exception as e:
                print(f"Erro ao buscar turno do urdumeiro {nome_urd}: {e}")
                turno_urdumeiro = None

            # Aplicar mesmas metas INDIVIDUAL usando a média das máquinas como referência
            premiacoes_conquistadas_urd = []
            valor_total_premiacao_urd = 0.0

            for meta_premio in metas_ativas:
                try:
                    # Metas de urdumeiro não dependem de turno de operador, então ignoramos meta_premio.turno

                    # Se meta restringe por tipo de tecido, garantir que o urdumeiro atuou nesse tipo
                    if meta_premio.tipo_tecido:
                        tipos_produzidos = db.session.query(LeituraContador.tipo_tecido).distinct().filter(
                            LeituraContador.data_leitura >= data_inicio,
                            LeituraContador.data_leitura <= data_fim,
                            LeituraContador.urdumeiro == nome_urd,
                            LeituraContador.tipo_tecido.isnot(None)
                        ).all()

                        tipos_produzidos_list = [t[0] for t in tipos_produzidos if t[0]]
                        meta_tipo_tecido = meta_premio.tipo_tecido.strip().upper()
                        encontrou_tipo = False
                        for tipo_prod in tipos_produzidos_list:
                            if meta_tipo_tecido in tipo_prod.strip().upper():
                                encontrou_tipo = True
                                break
                        if not encontrou_tipo:
                            continue

                    percentual_minimo = float(meta_premio.percentual_minimo or 0)
                    valor_base = float(meta_premio.valor_premio or 0)

                    if percentual_referencia_premio_urd > percentual_minimo:
                        valor_meta = valor_base

                        if meta_premio.valor_por_percentual and meta_premio.percentual_maximo:
                            percentual_max_valor = float(meta_premio.percentual_maximo)
                            valor_por_percentual = float(meta_premio.valor_por_percentual)

                            percentual_acima = percentual_referencia_premio_urd - percentual_minimo
                            percentual_max = percentual_max_valor - percentual_minimo
                            percentual_bonus = min(percentual_acima, percentual_max)

                            percentual_bonus_inteiro = int(percentual_bonus)
                            # Pagar bônus por cada percentual completo acima da meta
                            if percentual_bonus_inteiro > 0:
                                valor_adicional = percentual_bonus_inteiro * valor_por_percentual
                                valor_meta = valor_base + valor_adicional

                        premiacoes_conquistadas_urd.append({
                            'nome_meta': meta_premio.nome,
                            'percentual_minimo': float(percentual_minimo),
                            'valor_base': float(valor_base),
                            'valor_total': float(valor_meta)
                        })

                        valor_total_premiacao_urd = float(valor_meta)
                        break

                except (ValueError, TypeError) as e:
                    print(f"Erro ao processar meta (urdumeiro) {meta_premio.id}: {e}")
                    continue

            # Determinar nome de exibição do urdumeiro
            nome_urd_exibicao = nome_urd
            try:
                # Se o valor salvo em LeituraContador.urdumeiro for um ID numérico
                # tentar buscar o Funcionario correspondente para usar nome_completo
                urdumeiro_id_int = int(str(nome_urd).strip())
                funcionario_urd = Funcionario.query.get(urdumeiro_id_int)
                if funcionario_urd and getattr(funcionario_urd, 'nome_completo', None):
                    nome_urd_exibicao = funcionario_urd.nome_completo
            except (ValueError, TypeError):
                # Se não for numérico, mantém o valor original (já deve ser um nome)
                pass

            resultado.append({
                'id': f'URD-{nome_urd}',
                'nome': nome_urd_exibicao,
                'turno': turno_urdumeiro,
                'producao_total': float(total_producao_urd),
                'meta_total': float(meta_total_urd),
                'percentual': float(percentual_global_urd),
                'media_atingimento': float(media_atingimento_leitura_urd),
                'total_leituras': int(leituras_total_urd),
                'premiacoes': premiacoes_conquistadas_urd,
                'valor_total': float(valor_total_premiacao_urd),
                'tipo': 'URDUMEIRO'
            })
            
            # Adicionar ao conjunto de processados para evitar duplicação com coringas
            ids_ja_processados.add(f'URD-{nome_urd}')
            ids_ja_processados.add(str(nome_urd).strip())  # Também adicionar ID raw
            nomes_ja_processados.add(nome_urd_exibicao.strip().upper())

        # ------------------------------------------------------------------
        # BLOCO CORINGAS
        # Coringas recebem baseado na MÉDIA dos teares em que atuaram
        # (média das eficiências de cada máquina onde foram coringa)
        # ------------------------------------------------------------------

        coringas_query = db.session.query(LeituraContador.coringa).filter(
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.coringa.isnot(None),
            LeituraContador.coringa != ''
        )

        if turno_filtro:
            coringas_query = coringas_query.filter(LeituraContador.turno == turno_filtro)

        if tipo_tecido:
            coringas_query = coringas_query.join(Maquina, Maquina.id == LeituraContador.maquina_id).filter(
                Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )

        nomes_coringas = sorted({row[0] for row in coringas_query.distinct().all()})

        for nome_cor in nomes_coringas:
            # VERIFICAR SE JÁ FOI PROCESSADO COMO OPERADOR OU URDUMEIRO
            # Comparar como string para consistência com ids_ja_processados
            cor_id_str = str(nome_cor).strip()
            if cor_id_str in ids_ja_processados:
                continue  # Pular - já foi processado
            
            # Verificar também por nome
            funcionario_cor_obj = None
            try:
                cor_id_check = int(str(nome_cor).strip())
                funcionario_cor_obj = Funcionario.query.get(cor_id_check)
                if funcionario_cor_obj and funcionario_cor_obj.nome_completo:
                    nome_cor_upper = funcionario_cor_obj.nome_completo.strip().upper()
                    if nome_cor_upper in nomes_ja_processados:
                        continue  # Pular - já foi processado
            except (ValueError, TypeError):
                # Se não for numérico, comparar diretamente
                if str(nome_cor).strip().upper() in nomes_ja_processados:
                    continue
            
            # Buscar leituras individuais para este coringa (com tipo_maquina)
            leituras_cor_query = db.session.query(
                LeituraContador,
                Maquina.tipo_maquina
            ).join(
                Maquina, Maquina.id == LeituraContador.maquina_id
            ).filter(
                LeituraContador.data_leitura >= data_inicio,
                LeituraContador.data_leitura <= data_fim,
                LeituraContador.producao_metros.isnot(None),
                LeituraContador.producao_metros > 0,
                LeituraContador.producao_metros < 10000,
                LeituraContador.coringa == nome_cor
            )

            if turno_filtro:
                leituras_cor_query = leituras_cor_query.filter(LeituraContador.turno == turno_filtro)

            if tipo_tecido:
                leituras_cor_query = leituras_cor_query.filter(
                    Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')
                )

            leituras_cor_ind = leituras_cor_query.all()

            if not leituras_cor_ind:
                continue

            total_producao_cor = 0.0
            meta_total_cor = 0.0
            leituras_total_cor = 0
            # Agregar por máquina para cálculo de eficiência por máquina (premiação)
            producao_por_maq_cor = defaultdict(float)
            meta_por_maq_cor = defaultdict(float)
            # Percentuais por leitura (para média de atingimento consistente com modal)
            percentuais_leitura_cor = []

            for leitura_cor, tipo_maq_cor in leituras_cor_ind:
                p = float(leitura_cor.producao_metros) if leitura_cor.producao_metros else 0
                meta_cor_val = buscar_meta_leitura(leitura_cor, tipo_maq_cor)

                total_producao_cor += p
                meta_total_cor += meta_cor_val
                leituras_total_cor += 1

                producao_por_maq_cor[leitura_cor.maquina_id] += p
                meta_por_maq_cor[leitura_cor.maquina_id] += meta_cor_val

                if meta_cor_val > 0:
                    percentuais_leitura_cor.append((p / meta_cor_val) * 100.0)

            # Percentuais por máquina (para premiação)
            percentuais_maquinas_cor = []
            for maq_id in producao_por_maq_cor:
                p_maq = producao_por_maq_cor[maq_id]
                m_maq = meta_por_maq_cor[maq_id]
                if m_maq > 0 and p_maq > 0:
                    percentuais_maquinas_cor.append((p_maq / m_maq) * 100.0)

            # Eficiência geral (global) do período
            percentual_global_cor = (total_producao_cor / meta_total_cor * 100.0) if meta_total_cor > 0 else 0.0

            # MÉDIA das eficiências por máquina (critério de premiação do coringa)
            media_atingimento_maquinas_cor = (
                sum(percentuais_maquinas_cor) / len(percentuais_maquinas_cor)
                if percentuais_maquinas_cor else 0.0
            )

            # Média de atingimento por leitura (para exibição no card, consistente com modal)
            media_atingimento_leitura_cor = (
                sum(percentuais_leitura_cor) / len(percentuais_leitura_cor)
                if percentuais_leitura_cor else 0.0
            )

            percentual_referencia_premio_cor = media_atingimento_maquinas_cor

            # Buscar o turno mais frequente do coringa no período
            turno_coringa = None
            try:
                turno_query = db.session.query(
                    LeituraContador.turno,
                    func.count(LeituraContador.id).label('quantidade')
                ).filter(
                    LeituraContador.data_leitura >= data_inicio,
                    LeituraContador.data_leitura <= data_fim,
                    LeituraContador.coringa == nome_cor,
                    LeituraContador.turno.isnot(None),
                    LeituraContador.turno != ''
                ).group_by(LeituraContador.turno).order_by(func.count(LeituraContador.id).desc()).first()
                
                if turno_query:
                    turno_coringa = turno_query[0]
            except Exception as e:
                print(f"Erro ao buscar turno do coringa {nome_cor}: {e}")
                turno_coringa = None

            # Aplicar mesmas metas INDIVIDUAL usando a média das máquinas como referência
            premiacoes_conquistadas_cor = []
            valor_total_premiacao_cor = 0.0

            for meta_premio in metas_ativas:
                try:
                    # Metas de coringa não dependem de turno de operador, então ignoramos meta_premio.turno

                    # Se meta restringe por tipo de tecido, garantir que o coringa atuou nesse tipo
                    if meta_premio.tipo_tecido:
                        tipos_produzidos = db.session.query(LeituraContador.tipo_tecido).distinct().filter(
                            LeituraContador.data_leitura >= data_inicio,
                            LeituraContador.data_leitura <= data_fim,
                            LeituraContador.coringa == nome_cor,
                            LeituraContador.tipo_tecido.isnot(None)
                        ).all()

                        tipos_produzidos_list = [t[0] for t in tipos_produzidos if t[0]]
                        meta_tipo_tecido = meta_premio.tipo_tecido.strip().upper()
                        encontrou_tipo = False
                        for tipo_prod in tipos_produzidos_list:
                            if meta_tipo_tecido in tipo_prod.strip().upper():
                                encontrou_tipo = True
                                break
                        if not encontrou_tipo:
                            continue

                    percentual_minimo = float(meta_premio.percentual_minimo or 0)
                    valor_base = float(meta_premio.valor_premio or 0)

                    if percentual_referencia_premio_cor > percentual_minimo:
                        valor_meta = valor_base

                        if meta_premio.valor_por_percentual and meta_premio.percentual_maximo:
                            percentual_max_valor = float(meta_premio.percentual_maximo)
                            valor_por_percentual = float(meta_premio.valor_por_percentual)

                            percentual_acima = percentual_referencia_premio_cor - percentual_minimo
                            percentual_max = percentual_max_valor - percentual_minimo
                            percentual_bonus = min(percentual_acima, percentual_max)

                            percentual_bonus_inteiro = int(percentual_bonus)
                            # Pagar bônus por cada percentual completo acima da meta
                            if percentual_bonus_inteiro > 0:
                                valor_adicional = percentual_bonus_inteiro * valor_por_percentual
                                valor_meta = valor_base + valor_adicional

                        premiacoes_conquistadas_cor.append({
                            'nome_meta': meta_premio.nome,
                            'percentual_minimo': float(percentual_minimo),
                            'valor_base': float(valor_base),
                            'valor_total': float(valor_meta)
                        })

                        valor_total_premiacao_cor = float(valor_meta)
                        break

                except (ValueError, TypeError) as e:
                    print(f"Erro ao processar meta (coringa) {meta_premio.id}: {e}")
                    continue

            # Determinar nome de exibição do coringa
            nome_cor_exibicao = nome_cor
            try:
                # Se o valor salvo em LeituraContador.coringa for um ID numérico
                # tentar buscar o Funcionario correspondente para usar nome_completo
                coringa_id_int = int(str(nome_cor).strip())
                funcionario_cor = Funcionario.query.get(coringa_id_int)
                if funcionario_cor and getattr(funcionario_cor, 'nome_completo', None):
                    nome_cor_exibicao = funcionario_cor.nome_completo
            except (ValueError, TypeError):
                # Se não for numérico, mantém o valor original (já deve ser um nome)
                pass

            resultado.append({
                'id': f'COR-{nome_cor}',
                'nome': nome_cor_exibicao,
                'turno': turno_coringa,
                'producao_total': float(total_producao_cor),
                'meta_total': float(meta_total_cor),
                'percentual': float(percentual_global_cor),
                'media_atingimento': float(media_atingimento_leitura_cor),
                'total_leituras': int(leituras_total_cor),
                'premiacoes': premiacoes_conquistadas_cor,
                'valor_total': float(valor_total_premiacao_cor),
                'tipo': 'CORINGA'
            })
            
            # Marcar como processado
            ids_ja_processados.add(f'COR-{nome_cor}')
            nomes_ja_processados.add(nome_cor_exibicao.strip().upper())
        
        # Ordenar ranking por média de atingimento (decrescente)
        # Desempate por eficiência e depois por valor total.
        resultado.sort(
            key=lambda x: (
                x.get('media_atingimento', 0),
                x.get('percentual', 0),
                x.get('valor_total', 0)
            ),
            reverse=True
        )
        
        # Calcular totais
        total_colaboradores = len(resultado)
        colaboradores_premiados = sum(1 for r in resultado if r['valor_total'] > 0)
        total_geral = sum(r['valor_total'] for r in resultado)
        
        if formato in ('xlsx', 'excel'):
            wb = Workbook()
            ws = wb.active
            ws.title = 'Premiacoes'

            ws.append(['Relatorio de Premiacao'])
            ws.append(['Periodo', f"{data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')}"])
            ws.append(['Total de colaboradores', total_colaboradores])
            ws.append(['Colaboradores premiados', colaboradores_premiados])
            ws.append(['Total a pagar', total_geral])
            ws.append(['Média de pagamento por colaborador', total_geral / colaboradores_premiados if colaboradores_premiados > 0 else 0])

            headers = [
                'Posicao',
                'Colaborador',
                'Turno',
                'Producao Total (m)',
                'Meta Total (m)',
                'Eficiencia %',
                'Leituras',
                'Metas Conquistadas',
                'Média de Atingimento %',
                'Valor a Pagar'
            ]
            ws.append(headers)
            header_row = ws.max_row
            for cell in ws[header_row]:
                cell.font = Font(bold=True)

            for index, item in enumerate(resultado, start=1):
                metas_texto = '; '.join(
                    f"{meta['nome_meta']} (R$ {float(meta['valor_total']):.2f})"
                    for meta in item['premiacoes']
                ) or 'Nenhuma'
                percentual = float(item['percentual']) / 100 if item.get('percentual') is not None else 0
                media_atingimento = float(item['media_atingimento']) / 100 if item.get('media_atingimento') is not None else percentual

                ws.append([
                    index,
                    item.get('nome', ''),
                    item.get('turno') or '',
                    item.get('producao_total') or 0,
                    item.get('meta_total') or 0,
                    percentual,
                    item.get('total_leituras') or 0,
                    metas_texto,
                    media_atingimento,
                    item.get('valor_total') or 0
                ])

                row = ws[ws.max_row]
                row[3].number_format = '#,##0'
                row[4].number_format = '#,##0'
                row[5].number_format = '0.00%'
                row[6].number_format = '#,##0'
                row[8].number_format = '0.00%'
                row[9].number_format = '"R$" #,##0.00'

            ws['B5'].number_format = '"R$" #,##0.00'
            ws.freeze_panes = ws[f"A{header_row + 1}"]

            for column_cells in ws.columns:
                max_len = max(
                    (len(str(cell.value)) if cell.value is not None else 0)
                    for cell in column_cells
                )
                column_letter = get_column_letter(column_cells[0].column)
                ws.column_dimensions[column_letter].width = min(max_len + 2, 45)

            output = BytesIO()
            wb.save(output)
            output.seek(0)

            filename = f"relatorio_premiacoes_{data_inicio.strftime('%Y%m%d')}_{data_fim.strftime('%Y%m%d')}.xlsx"
            return send_file(
                output,
                as_attachment=True,
                download_name=filename,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )

        return jsonify({
            'success': True,
            'data': resultado,
            'resumo': {
                'total_colaboradores': total_colaboradores,
                'colaboradores_premiados': colaboradores_premiados,
                'total_a_pagar': total_geral,
                'periodo': periodo,
                'data_inicio': data_inicio.isoformat(),
                'data_fim': data_fim.isoformat()
            }
        })
        
    except Exception as e:
        import traceback
        print("=" * 80)
        print("ERRO COMPLETO NO RELATÓRIO DE PREMIAÇÃO:")
        print(traceback.format_exc())
        print("=" * 80)
        return jsonify({'success': False, 'error': str(e)}), 500

@metas_bp.route('/metas/buscar', methods=['GET'])
def buscar_meta_especifica():
    """Buscar meta específica baseada em turno, tipo de tecido, gramatura e largura"""
    try:
        turno = request.args.get('turno')
        tipo_tecido = request.args.get('tipo_tecido')
        gramatura = request.args.get('gramatura')
        largura = request.args.get('largura')
        setor = request.args.get('setor', '')
        ModelMeta = _meta_model(setor)
        
        if not turno or not tipo_tecido:
            return jsonify({'success': False, 'error': 'Turno e tipo de tecido são obrigatórios'}), 400
        
        # Converter gramatura e largura para float se fornecidos
        gramatura_float = float(gramatura.replace(',', '.')) if gramatura else None
        largura_float = float(largura.replace(',', '.')) if largura else None
        
        print(f"Buscando meta para: turno={turno}, tipo_tecido={tipo_tecido}, gramatura={gramatura_float}, largura={largura_float}")
        
        # Buscar meta mais específica
        # Prioridade: 1) Meta com turno, tipo_tecido, gramatura E largura
        #             2) Meta com turno, tipo_tecido E gramatura
        #             3) Meta com turno E tipo_tecido
        #             4) Meta com apenas tipo_tecido
        #             5) Meta com apenas turno
        
        # Tentar buscar com todos os parâmetros
        if gramatura_float and largura_float:
            metas = ModelMeta.query.filter(
                ModelMeta.ativo == True,
                ModelMeta.tipo_tecido == tipo_tecido,
                ModelMeta.largura == largura_float
            ).filter(
                (ModelMeta.turno == turno) | (ModelMeta.turno.like(f'%{turno}%'))
            ).all()
            meta = next((m for m in metas if _gramatura_matches(m.gramatura, gramatura_float)), None)
            if meta:
                print(f"Meta encontrada com todos os parâmetros: {meta.nome}")
                return jsonify({'success': True, 'data': meta.to_dict()})
        
        # Tentar com turno, tipo_tecido e gramatura
        if gramatura_float:
            metas = ModelMeta.query.filter(
                ModelMeta.ativo == True,
                ModelMeta.tipo_tecido == tipo_tecido
            ).filter(
                (ModelMeta.turno == turno) | (ModelMeta.turno.like(f'%{turno}%'))
            ).all()
            meta = next((m for m in metas if _gramatura_matches(m.gramatura, gramatura_float)), None)
            if meta:
                print(f"Meta encontrada com turno, tipo e gramatura: {meta.nome}")
                return jsonify({'success': True, 'data': meta.to_dict()})
        
        # Tentar apenas turno e tipo_tecido
        meta = ModelMeta.query.filter(
            ModelMeta.ativo == True,
            ModelMeta.tipo_tecido == tipo_tecido
        ).filter(
            (ModelMeta.turno == turno) | (ModelMeta.turno.like(f'%{turno}%'))
        ).first()
        
        if not meta:
            meta = ModelMeta.query.filter(
                ModelMeta.ativo == True,
                ModelMeta.tipo_tecido == tipo_tecido,
                ModelMeta.turno.is_(None)
            ).first()
        
        if not meta:
            meta = ModelMeta.query.filter(
                ModelMeta.ativo == True,
                ModelMeta.tipo_tecido.is_(None)
            ).filter(
                (ModelMeta.turno == turno) | (ModelMeta.turno.like(f'%{turno}%'))
            ).first()
        
        if meta:
            print(f"Meta encontrada (fallback): {meta.nome}")
            return jsonify({
                'success': True,
                'data': meta.to_dict()
            })
        else:
            print("Nenhuma meta encontrada")
            return jsonify({
                'success': False,
                'error': 'Nenhuma meta cadastrada para os parâmetros informados'
            }), 404
            
    except Exception as e:
        print(f"Erro ao buscar meta: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@metas_bp.route('/metas/funcionario/<funcionario_id>/detalhes', methods=['GET'])
def get_funcionario_premiacao_detalhes(funcionario_id):
    """Buscar leituras detalhadas de um funcionário para o período da premiação"""
    try:
        # Suportar também detalhes para URDUMEIRO: id no formato "URD-<nome>"
        # E CORINGA: id no formato "COR-<nome>"
        is_urdumeiro = False
        is_coringa = False
        urdumeiro_nome = None
        coringa_nome = None
        
        if isinstance(funcionario_id, str) and funcionario_id.startswith('URD-'):
            is_urdumeiro = True
            urdumeiro_nome = funcionario_id[4:]
        elif isinstance(funcionario_id, str) and funcionario_id.startswith('COR-'):
            is_coringa = True
            coringa_nome = funcionario_id[4:]

        periodo = request.args.get('periodo', 'mes_atual')
        turno_filtro = request.args.get('turno', '')
        tipo_tecido_filtro = request.args.get('tipo_tecido', '')
        setor = request.args.get('setor', '')
        is_tec_leve = setor.upper() == 'TEC_LEVE'
        is_supra = setor.upper() == 'SUPRA'
        L = LeituraContadorTecLeve if is_tec_leve else (LeituraContadorSupra if is_supra else LeituraContador)
        M = MaquinaTecLeve if is_tec_leve else (MaquinaSupra if is_supra else Maquina)
        ModelMeta = _meta_model(setor)
        
        # Definir range de datas baseado no período
        hoje = agora().date()
        
        if periodo == 'personalizado':
            data_inicio_str = request.args.get('data_inicio')
            data_fim_str = request.args.get('data_fim')
            
            if not data_inicio_str or not data_fim_str:
                return jsonify({'success': False, 'error': 'Datas de início e fim são obrigatórias'}), 400

            try:
                data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d').date()
                data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'success': False, 'error': 'Formato de data inválido'}), 400

            # Calcular dias em treinamento (dias distintos com leituras em_treinamento=True)
            if is_urdumeiro:
                filtro_treinamento = (L.urdumeiro == urdumeiro_nome)
            elif is_coringa:
                filtro_treinamento = (L.coringa == coringa_nome)
            else:
                filtro_treinamento = or_(
                    L.funcionario == funcionario_id,
                    L.coringa == funcionario_id,
                    L.urdumeiro == funcionario_id
                )
            dias_treinamento_query = db.session.query(L.data_leitura).distinct().filter(
                filtro_treinamento,
                L.data_leitura >= data_inicio,
                L.data_leitura <= data_fim,
                L.em_treinamento == True
            )
            dias_treinamento = set([row[0] for row in dias_treinamento_query.all()])
            total_dias_treinamento = len(dias_treinamento)

        elif periodo == 'mes_atual':
            data_inicio = hoje.replace(day=1)
            data_fim = hoje
        elif periodo == 'mes_passado':
            primeiro_dia_mes_atual = hoje.replace(day=1)
            ultimo_dia_mes_passado = primeiro_dia_mes_atual - timedelta(days=1)
            data_inicio = ultimo_dia_mes_passado.replace(day=1)
            data_fim = ultimo_dia_mes_passado
        elif periodo == 'semana_atual':
            data_inicio = hoje - timedelta(days=hoje.weekday())
            data_fim = hoje
        elif periodo == 'semana_passada':
            data_inicio = hoje - timedelta(days=hoje.weekday() + 7)
            data_fim = data_inicio + timedelta(days=6)
        elif periodo == 'ultimos_7':
            data_inicio = hoje - timedelta(days=6)
            data_fim = hoje
        elif periodo == 'ultimos_15':
            data_inicio = hoje - timedelta(days=14)
            data_fim = hoje
        elif periodo == 'ultimos_30':
            data_inicio = hoje - timedelta(days=29)
            data_fim = hoje
        else:
            data_inicio = hoje.replace(day=1)
            data_fim = hoje
        
        # Buscar leituras do funcionário, urdumeiro ou coringa
        # Para OPERADOR: incluir leituras onde foi funcionário, coringa ou urdumeiro
        if is_urdumeiro:
            filtro_funcionario = (L.urdumeiro == urdumeiro_nome)
        elif is_coringa:
            filtro_funcionario = (L.coringa == coringa_nome)
        else:
            # Operador: buscar TODAS as leituras onde participou (como operador, coringa ou urdumeiro)
            filtro_funcionario = or_(
                L.funcionario == funcionario_id,
                L.coringa == funcionario_id,
                L.urdumeiro == funcionario_id
            )
        
        query = db.session.query(
            L,
            M.nome.label('maquina_nome'),
            M.tipo_maquina.label('tipo_maquina')
        ).join(
            M, M.id == L.maquina_id
        ).filter(
            filtro_funcionario,
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None)
        )
        
        # Filtrar por turno se especificado
        if turno_filtro:
            query = query.filter(L.turno == turno_filtro)

        # Filtrar por tipo de tecido se especificado
        if tipo_tecido_filtro:
            query = query.filter(M.tipo_maquina.ilike(f'%{tipo_tecido_filtro}%'))
        
        leituras_raw = query.order_by(
            L.data_leitura.desc(),
            L.hora_leitura.desc(),
            L.id.desc()
        ).all()
        
        # Deduplicar leituras (OR pode retornar a mesma leitura se funcionario==id E coringa==id)
        seen_ids = set()
        leituras = []
        for row in leituras_raw:
            leitura_obj = row[0]
            if leitura_obj.id not in seen_ids:
                seen_ids.add(leitura_obj.id)
                leituras.append(row)
        
        # Buscar todas as metas ativas com meta_metros definida (para recalcular se necessário)
        metas_ativas = ModelMeta.query.filter(
            ModelMeta.ativo == True,
            ModelMeta.meta_metros.isnot(None)
        ).order_by(
            ModelMeta.data_atualizacao.desc(), 
            ModelMeta.id.desc()
        ).all()
        
        # Funções auxiliares para matching de meta (baseado no modelo LeituraContador)
        tolerance = 0.05  # Tolerância para comparações de gramatura e largura
        
        def _turno_matches(turno_meta, leitura_turno):
            if not turno_meta:
                return True
            turnos_meta = [t.strip() for t in turno_meta.split(',')]
            return leitura_turno in turnos_meta if leitura_turno else False
        
        def _tipo_matches(tipo_meta, tipo_maquina_value):
            if not tipo_meta or not tipo_maquina_value:
                return False
            meta_norm = tipo_meta.strip().upper()
            maq_norm = tipo_maquina_value.strip().upper()
            return meta_norm == 'AMBOS' or meta_norm == maq_norm or meta_norm in maq_norm
        
        def _gramatura_matches(meta_gramatura, gramatura_leitura):
            if meta_gramatura is None:
                return True
            if gramatura_leitura is None:
                return False
            
            # Lógica com tolerância e conversão de unidades (mesma do modelo)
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
        
        def _largura_matches(meta_largura, largura_leitura):
            if largura_leitura is None or meta_largura is None:
                return False
            try:
                return abs(largura_leitura - float(meta_largura)) <= tolerance
            except (TypeError, ValueError):
                return False
        
        # Formatar resultado
        leituras_formatadas = []
        for leitura_obj, maquina_nome, tipo_maquina in leituras:
            producao = float(leitura_obj.producao_metros) if leitura_obj.producao_metros else 0
            
            # Tentar usar a meta salva na leitura
            meta_valor = float(leitura_obj.meta_producao_metros) if leitura_obj.meta_producao_metros else 0
            
            # Usar tipo_tecido da leitura (prioridade) ou fallback para tipo_maquina
            tipo_tecido_real = leitura_obj.tipo_tecido or tipo_maquina
            
            # Se não há meta salva, buscar da tabela MetaPremiacao (mesma lógica do modelo)
            if meta_valor == 0:
                tipo_leitura = tipo_tecido_real
                gramatura_leitura = leitura_obj.gramatura
                largura_leitura = leitura_obj.largura
                
                meta_cadastrada = None
                
                # 1) turno + tipo + gramatura + largura (mais específica)
                if leitura_obj.turno and tipo_leitura and gramatura_leitura is not None and largura_leitura is not None:
                    meta_cadastrada = next((m for m in metas_ativas 
                        if _turno_matches(m.turno, leitura_obj.turno) 
                        and _tipo_matches(m.tipo_tecido, tipo_leitura) 
                        and _gramatura_matches(m.gramatura, gramatura_leitura) 
                        and _largura_matches(m.largura, largura_leitura)), None)
                
                # 2) turno + tipo + gramatura
                if not meta_cadastrada and leitura_obj.turno and tipo_leitura and gramatura_leitura is not None:
                    meta_cadastrada = next((m for m in metas_ativas 
                        if _turno_matches(m.turno, leitura_obj.turno) 
                        and _tipo_matches(m.tipo_tecido, tipo_leitura) 
                        and _gramatura_matches(m.gramatura, gramatura_leitura)), None)
                
                # 3) turno + tipo
                if not meta_cadastrada and leitura_obj.turno and tipo_leitura:
                    meta_cadastrada = next((m for m in metas_ativas 
                        if _turno_matches(m.turno, leitura_obj.turno) 
                        and _tipo_matches(m.tipo_tecido, tipo_leitura)), None)
                
                # 4) apenas tipo
                if not meta_cadastrada and tipo_leitura:
                    meta_cadastrada = next((m for m in metas_ativas 
                        if not m.turno 
                        and _tipo_matches(m.tipo_tecido, tipo_leitura)), None)
                
                # 5) apenas turno
                if not meta_cadastrada and leitura_obj.turno:
                    meta_cadastrada = next((m for m in metas_ativas 
                        if _turno_matches(m.turno, leitura_obj.turno) 
                        and not m.tipo_tecido), None)
                
                # Se encontrou meta cadastrada, usar esse valor
                if meta_cadastrada and meta_cadastrada.meta_metros:
                    meta_valor = float(meta_cadastrada.meta_metros)

            percentual = (producao / meta_valor * 100) if meta_valor > 0 else 0
            
            leituras_formatadas.append({
                'id': leitura_obj.id,
                'data': leitura_obj.data_leitura.strftime('%d/%m/%Y'),
                'turno': leitura_obj.turno,
                'maquina': maquina_nome,
                'tipo_maquina': tipo_tecido_real,
                'producao_metros': producao,
                'meta_metros': meta_valor,
                'percentual': round(percentual, 2),
                'atingiu_meta': percentual >= 100
            })
        
        # Calcular média de atingimento apenas das leituras com meta > 0
        # (mesma lógica do relatório principal)
        percentuais_validos = [l['percentual'] for l in leituras_formatadas if l['meta_metros'] > 0]
        media_percentual = sum(percentuais_validos) / len(percentuais_validos) if percentuais_validos else 0
        
        # Calcular premiações baseado nos dados filtrados
        premiacoes_conquistadas = []
        valor_total_premiacao = 0
        
        # Buscar metas de premiação ativas
        metas_premiacao = ModelMeta.query.filter(
            ModelMeta.ativo == True,
            ModelMeta.percentual_minimo.isnot(None)
        ).all()
        
        # Verificar quais metas foram atingidas com base na média de atingimento
        for meta in metas_premiacao:
            if media_percentual >= float(meta.percentual_minimo):
                valor_base = float(meta.valor_premio) if meta.valor_premio else 0
                premiacoes_conquistadas.append({
                    'nome_meta': meta.nome,
                    'percentual_minimo': float(meta.percentual_minimo),
                    'valor_base': valor_base,
                    'valor_total': valor_base
                })
                valor_total_premiacao += valor_base
        
        return jsonify({
            'success': True,
            'data': leituras_formatadas,
            'resumo': {
                'total_leituras': len(leituras_formatadas),
                'total_producao': sum(l['producao_metros'] for l in leituras_formatadas),
                'total_producao_kg': sum(getattr(leitura_obj, 'producao_kg', 0) for leitura_obj, _, _ in leituras),
                'total_meta': sum(l['meta_metros'] for l in leituras_formatadas),
                'media_percentual': media_percentual,
                'premiacoes': premiacoes_conquistadas,
                'valor_total': valor_total_premiacao
            }
        })
        
    except Exception as e:
        print(f"Erro ao buscar detalhes do funcionário: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
