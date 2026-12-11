from flask import Blueprint, request, jsonify, render_template
from datetime import datetime, timedelta
from app.models.Tecelagem import Refugo, Maquina, AparaSupra
from app.models.funcionario import Funcionario
from app.models.user import db
from app.utils.timezone import agora, hoje

refugos_bp = Blueprint('refugos', __name__)

@refugos_bp.route('/refugos', methods=['GET'])
def listar_refugos():
    """Listar refugos com filtros"""
    try:
        periodo = request.args.get('periodo', 'semana')
        gravidade = request.args.get('gravidade', '')
        
        # Definir range de datas
        hoje = agora().date()
        
        if periodo == 'hoje':
            data_inicio = hoje
        elif periodo == 'semana':
            data_inicio = hoje - timedelta(days=hoje.weekday())
        elif periodo == 'mes':
            data_inicio = hoje.replace(day=1)
        else:  # todos
            data_inicio = datetime(2000, 1, 1).date()
        
        # Query base
        query = db.session.query(
            Refugo,
            Maquina.nome.label('maquina_nome'),
            Funcionario.nome_completo.label('funcionario_nome')
        ).outerjoin(
            Maquina, Maquina.id == Refugo.maquina_id
        ).outerjoin(
            Funcionario, Funcionario.id == Refugo.funcionario_id
        ).filter(
            Refugo.data_refugo >= data_inicio
        )
        
        # Filtrar por gravidade
        if gravidade:
            query = query.filter(Refugo.gravidade == gravidade)
        
        # Ordenar por data decrescente
        query = query.order_by(Refugo.data_refugo.desc(), Refugo.hora_refugo.desc())
        
        resultados = query.all()
        
        # Formatar resultados
        refugos_list = []
        for refugo, maquina_nome, funcionario_nome in resultados:
            refugos_list.append({
                'id': refugo.id,
                'maquina_id': refugo.maquina_id,
                'maquina_nome': maquina_nome,
                'funcionario_id': refugo.funcionario_id,
                'funcionario_nome': funcionario_nome,
                'turno': refugo.turno,
                'turno_a': refugo.turno == 'A',
                'turno_b': refugo.turno == 'B',
                'turno_c': refugo.turno == 'C',
                'data_refugo': refugo.data_refugo.isoformat() if refugo.data_refugo else None,
                'hora_refugo': refugo.hora_refugo,
                'tipo_tecido': refugo.tipo_tecido,
                'tipo_defeito': refugo.tipo_defeito,
                'quantidade_metros': float(refugo.quantidade_metros) if refugo.quantidade_metros else 0,
                'peso_kg': float(refugo.peso_kg) if refugo.peso_kg else 0,
                'gravidade': refugo.gravidade,
                'descricao': refugo.descricao,
                'acao_corretiva': refugo.acao_corretiva,
                'data_registro': refugo.data_registro.isoformat() if refugo.data_registro else None
            })
        
        return jsonify({
            'success': True,
            'data': refugos_list
        })
        
    except Exception as e:
        print(f"Erro ao listar refugos: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@refugos_bp.route('/refugos', methods=['POST'])
def criar_refugo():
    """Criar novo registro de refugo/apara"""
    try:
        data = request.get_json()
        
        # Validações - máquina não é obrigatória para lançamentos por turno (aparas)
        # Pelo menos um campo indicador deve estar presente
        if not data.get('turno') and not data.get('maquina_id'):
            return jsonify({'success': False, 'error': 'Turno ou Máquina é obrigatório'}), 400
        
        # Se não tiver tipo_defeito nem quantidade_metros, assume que é lançamento simples de apara
        # (apenas peso por turno)
        is_apara_simples = not data.get('tipo_defeito') and not data.get('quantidade_metros')
        
        if not is_apara_simples:
            # Validações para refugo completo
            if not data.get('tipo_defeito'):
                return jsonify({'success': False, 'error': 'Tipo de defeito é obrigatório'}), 400
            if not data.get('quantidade_metros'):
                return jsonify({'success': False, 'error': 'Quantidade é obrigatória'}), 400
        
        # Criar refugo/apara
        refugo = Refugo(
            maquina_id=data.get('maquina_id'),  # Pode ser None para lançamentos por turno
            funcionario_id=data.get('funcionario_id'),
            turno=data.get('turno'),
            data_refugo=datetime.strptime(data['data_refugo'], '%Y-%m-%d').date() if data.get('data_refugo') else agora().date(),
            hora_refugo=data.get('hora_refugo'),
            tipo_tecido=data.get('tipo_tecido'),
            tipo_defeito=data.get('tipo_defeito', 'Apara Geral'),  # Valor padrão para aparas simples
            quantidade_metros=float(data['quantidade_metros']) if data.get('quantidade_metros') else 0,
            peso_kg=float(data['peso_kg']) if data.get('peso_kg') else None,
            gravidade=data.get('gravidade', 'MEDIA'),
            descricao=data.get('descricao'),
            acao_corretiva=data.get('acao_corretiva'),
            data_registro=agora()
        )
        
        db.session.add(refugo)
        db.session.commit()
        
        tipo_registro = 'Apara' if is_apara_simples else 'Refugo'
        
        return jsonify({
            'success': True,
            'message': f'{tipo_registro} registrado com sucesso',
            'data': {'id': refugo.id}
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar refugo/apara: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@refugos_bp.route('/refugos/<int:refugo_id>', methods=['DELETE'])
def excluir_refugo(refugo_id):
    """Excluir refugo"""
    try:
        refugo = Refugo.query.get(refugo_id)
        if not refugo:
            return jsonify({'success': False, 'error': 'Refugo não encontrado'}), 404
        
        db.session.delete(refugo)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Refugo excluído com sucesso'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao excluir refugo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@refugos_bp.route('/refugos/estatisticas', methods=['GET'])
def estatisticas_refugos():
    """Estatísticas de refugos"""
    try:
        periodo = request.args.get('periodo', 'mes')
        hoje = agora().date()

        if periodo == 'hoje':
            data_inicio = hoje
        elif periodo == 'semana':
            data_inicio = hoje - timedelta(days=hoje.weekday())
        elif periodo == 'mes':
            data_inicio = hoje.replace(day=1)
        else:  # todos
            data_inicio = datetime(2000, 1, 1).date()
        
        # Total de refugos
        total_refugos = Refugo.query.filter(Refugo.data_refugo >= data_inicio).count()
        
        # Total em metros
        resultado = db.session.query(
            db.func.sum(Refugo.quantidade_metros).label('total_metros'),
            db.func.sum(Refugo.peso_kg).label('total_peso')
        ).filter(
            Refugo.data_refugo >= data_inicio
        ).first()
        
        total_metros = float(resultado.total_metros) if resultado.total_metros else 0
        total_peso = float(resultado.total_peso) if resultado.total_peso else 0
        
        # Calcular taxa de refugo (refugo / produção total * 100)
        # Buscar produção total do período
        from app.models.Tecelagem import LeituraContador
        producao_total = db.session.query(
            db.func.sum(LeituraContador.producao_metros)
        ).filter(
            LeituraContador.data_leitura >= data_inicio
        ).scalar()
        
        producao_total = float(producao_total) if producao_total else 0
        taxa_refugo = (total_metros / producao_total * 100) if producao_total > 0 else 0

        # Calcular total por turno
        resultado_turnos = db.session.query(
            Refugo.turno, db.func.sum(Refugo.peso_kg).label('total_peso_turno')
        ).filter(
            Refugo.data_refugo >= data_inicio
        ).group_by(Refugo.turno).all()

        return jsonify({
            'success': True,
            'data': {
                'total_refugos': total_refugos,
                'total_peso': total_peso,
                'taxa_refugo': taxa_refugo,
                'total_turnos': {
                    'turno_a': float(db.session.query(db.func.sum(Refugo.peso_kg)).filter(Refugo.data_refugo >= data_inicio, Refugo.turno.in_(['A', 'Turno A'])).scalar() or 0),
                    'turno_b': float(db.session.query(db.func.sum(Refugo.peso_kg)).filter(Refugo.data_refugo >= data_inicio, Refugo.turno.in_(['B', 'Turno B'])).scalar() or 0),
                    'turno_c': float(db.session.query(db.func.sum(Refugo.peso_kg)).filter(Refugo.data_refugo >= data_inicio, Refugo.turno.in_(['C', 'Turno C'])).scalar() or 0)
                }
            }
        })
        
    except Exception as e:
        print(f"Erro ao calcular estatísticas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ── APARAS SUPRA ─────────────────────────────────────────────────────────────

@refugos_bp.route('/aparas-supra', methods=['GET'])
def listar_aparas_supra():
    """Listar aparas do setor Supra com filtro de período"""
    try:
        periodo = request.args.get('periodo', 'semana')
        data_hoje = agora().date()

        if periodo == 'hoje':
            data_inicio = data_hoje
        elif periodo == 'semana':
            data_inicio = data_hoje - timedelta(days=data_hoje.weekday())
        elif periodo == 'mes':
            data_inicio = data_hoje.replace(day=1)
        else:
            data_inicio = datetime(2000, 1, 1).date()

        registros = AparaSupra.query.filter(
            AparaSupra.data_apara >= data_inicio
        ).order_by(AparaSupra.data_apara.desc(), AparaSupra.hora_apara.desc()).all()

        return jsonify({'success': True, 'data': [r.to_dict() for r in registros]})
    except Exception as e:
        print(f"Erro ao listar aparas supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_bp.route('/aparas-supra', methods=['POST'])
def criar_apara_supra():
    """Registrar nova apara do setor Supra"""
    try:
        data = request.get_json()

        if not data.get('turno'):
            return jsonify({'success': False, 'error': 'Turno é obrigatório'}), 400
        if not data.get('peso_kg'):
            return jsonify({'success': False, 'error': 'Peso (kg) é obrigatório'}), 400

        apara = AparaSupra(
            turno=data['turno'],
            data_apara=datetime.strptime(data['data_apara'], '%Y-%m-%d').date() if data.get('data_apara') else agora().date(),
            hora_apara=data.get('hora_apara'),
            peso_kg=float(data['peso_kg']),
            descricao=data.get('descricao'),
            acao_corretiva=data.get('acao_corretiva'),
            data_registro=agora()
        )

        db.session.add(apara)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Apara registrada com sucesso', 'data': {'id': apara.id}}), 201
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar apara supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_bp.route('/aparas-supra/<int:apara_id>', methods=['GET'])
def obter_apara_supra(apara_id):
    """Obter uma apara supra pelo ID"""
    apara = AparaSupra.query.get_or_404(apara_id)
    return jsonify({'success': True, 'data': apara.to_dict()})


@refugos_bp.route('/aparas-supra/<int:apara_id>', methods=['PUT'])
def atualizar_apara_supra(apara_id):
    """Atualizar apara supra"""
    try:
        apara = AparaSupra.query.get_or_404(apara_id)
        data = request.get_json()

        if data.get('turno'):
            apara.turno = data['turno']
        if data.get('data_apara'):
            apara.data_apara = datetime.strptime(data['data_apara'], '%Y-%m-%d').date()
        if data.get('hora_apara') is not None:
            apara.hora_apara = data['hora_apara']
        if data.get('peso_kg') is not None:
            apara.peso_kg = float(data['peso_kg'])
        if data.get('descricao') is not None:
            apara.descricao = data['descricao']
        if data.get('acao_corretiva') is not None:
            apara.acao_corretiva = data['acao_corretiva']

        db.session.commit()
        return jsonify({'success': True, 'message': 'Apara atualizada com sucesso', 'data': apara.to_dict()})
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao atualizar apara supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_bp.route('/aparas-supra/<int:apara_id>', methods=['DELETE'])
def excluir_apara_supra(apara_id):
    """Excluir apara supra"""
    try:
        apara = AparaSupra.query.get_or_404(apara_id)
        db.session.delete(apara)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Apara excluída com sucesso'})
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao excluir apara supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_bp.route('/aparas-supra/estatisticas', methods=['GET'])
def estatisticas_aparas_supra():
    """Estatísticas de aparas supra"""
    try:
        periodo = request.args.get('periodo', 'semana')
        data_hoje = agora().date()

        if periodo == 'hoje':
            data_inicio = data_hoje
        elif periodo == 'semana':
            data_inicio = data_hoje - timedelta(days=data_hoje.weekday())
        elif periodo == 'mes':
            data_inicio = data_hoje.replace(day=1)
        else:
            data_inicio = datetime(2000, 1, 1).date()

        total = AparaSupra.query.filter(AparaSupra.data_apara >= data_inicio).count()

        res = db.session.query(db.func.sum(AparaSupra.peso_kg)).filter(
            AparaSupra.data_apara >= data_inicio
        ).scalar()
        total_peso = float(res) if res else 0

        def peso_turno(turno_values):
            v = db.session.query(db.func.sum(AparaSupra.peso_kg)).filter(
                AparaSupra.data_apara >= data_inicio,
                AparaSupra.turno.in_(turno_values)
            ).scalar()
            return float(v) if v else 0

        return jsonify({
            'success': True,
            'data': {
                'total_refugos': total,
                'total_peso': total_peso,
                'total_turnos': {
                    'turno_a': peso_turno(['A', 'Turno A']),
                    'turno_b': peso_turno(['B', 'Turno B']),
                    'turno_c': peso_turno(['C', 'Turno C'])
                }
            }
        })
    except Exception as e:
        print(f"Erro ao calcular estatísticas aparas supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

