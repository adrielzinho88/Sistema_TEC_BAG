from flask import Blueprint, request, jsonify, render_template
from datetime import datetime, timedelta
from app.models.celula_corte import RefugoRafibag
from app.models.Tecelagem import MaquinaRafibag
from app.models.funcionario import FuncionarioRafibag
from app.models.user import db
from app.utils.timezone import agora, hoje
from sqlalchemy import func

refugos_rafibag_bp = Blueprint('refugos_rafibag', __name__)


@refugos_rafibag_bp.route('/refugos-rafibag', methods=['GET'])
def listar_refugos_rafibag():
    """Listar refugos Rafibag com filtros"""
    try:
        periodo = request.args.get('periodo', 'semana')
        gravidade = request.args.get('gravidade', '')
        maquina_id = request.args.get('maquina_id', '')
        
        # Definir range de datas
        data_hoje = agora().date()
        
        if periodo == 'hoje':
            data_inicio = data_hoje
        elif periodo == 'semana':
            data_inicio = data_hoje - timedelta(days=data_hoje.weekday())
        elif periodo == 'mes':
            data_inicio = data_hoje.replace(day=1)
        else:  # todos
            data_inicio = datetime(2000, 1, 1).date()
        
        # Query base
        query = db.session.query(
            RefugoRafibag,
            MaquinaRafibag.nome.label('maquina_nome'),
            MaquinaRafibag.codigo.label('maquina_codigo'),
            FuncionarioRafibag.nome_completo.label('funcionario_nome')
        ).outerjoin(
            MaquinaRafibag, MaquinaRafibag.id == RefugoRafibag.maquina_id
        ).outerjoin(
            FuncionarioRafibag, FuncionarioRafibag.id == RefugoRafibag.funcionario_id
        ).filter(
            RefugoRafibag.data_refugo >= data_inicio,
            RefugoRafibag.ativo == True
        )
        
        # Filtrar por gravidade
        if gravidade:
            query = query.filter(RefugoRafibag.gravidade == gravidade)
        
        # Filtrar por máquina
        if maquina_id:
            query = query.filter(RefugoRafibag.maquina_id == int(maquina_id))
        
        # Ordenar por data decrescente
        query = query.order_by(RefugoRafibag.data_refugo.desc(), RefugoRafibag.hora_refugo.desc())
        
        resultados = query.all()
        
        # Formatar resultados
        refugos_list = []
        for refugo, maquina_nome, maquina_codigo, funcionario_nome in resultados:
            refugo_dict = refugo.to_dict()
            refugo_dict['maquina_nome'] = maquina_nome
            refugo_dict['maquina_codigo'] = maquina_codigo
            refugo_dict['funcionario_nome'] = funcionario_nome
            refugos_list.append(refugo_dict)
        
        return jsonify({
            'success': True,
            'data': refugos_list
        })
        
    except Exception as e:
        print(f"Erro ao listar refugos Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_rafibag_bp.route('/refugos-rafibag', methods=['POST'])
def criar_refugo_rafibag():
    """Criar novo registro de refugo Rafibag"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('maquina_id'):
            return jsonify({'success': False, 'error': 'Máquina é obrigatória'}), 400
        if not data.get('tipo_defeito'):
            return jsonify({'success': False, 'error': 'Tipo de defeito é obrigatório'}), 400
        
        # Validar que pelo menos uma quantidade foi informada
        if not any([data.get('quantidade_metros'), data.get('peso_kg'), data.get('quantidade_unidades')]):
            return jsonify({'success': False, 'error': 'Informe pelo menos uma quantidade (metros, kg ou unidades)'}), 400
        
        # Verificar se máquina existe
        maquina = MaquinaRafibag.query.get(data['maquina_id'])
        if not maquina:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
        
        # Criar refugo
        refugo = RefugoRafibag(
            maquina_id=data['maquina_id'],
            funcionario_id=data.get('funcionario_id'),
            data_refugo=datetime.strptime(data['data_refugo'], '%Y-%m-%d').date() if data.get('data_refugo') else hoje(),
            hora_refugo=data.get('hora_refugo'),
            turno=data.get('turno'),
            tipo_produto=data.get('tipo_produto'),
            tipo_defeito=data['tipo_defeito'],
            quantidade_metros=float(data['quantidade_metros']) if data.get('quantidade_metros') else None,
            peso_kg=float(data['peso_kg']) if data.get('peso_kg') else None,
            quantidade_unidades=float(data['quantidade_unidades']) if data.get('quantidade_unidades') else None,
            gravidade=data.get('gravidade', 'MEDIA'),
            descricao=data.get('descricao'),
            causa_raiz=data.get('causa_raiz'),
            acao_corretiva=data.get('acao_corretiva'),
            acao_preventiva=data.get('acao_preventiva'),
            lote=data.get('lote'),
            responsavel_analise=data.get('responsavel_analise'),
            usuario_registro=data.get('usuario_registro'),
            data_registro=agora(),
            ativo=True
        )
        
        db.session.add(refugo)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Refugo registrado com sucesso',
            'data': refugo.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar refugo Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_rafibag_bp.route('/refugos-rafibag/<int:refugo_id>', methods=['GET'])
def obter_refugo_rafibag(refugo_id):
    """Obter detalhes de um refugo específico"""
    try:
        refugo = RefugoRafibag.query.get_or_404(refugo_id)
        return jsonify({
            'success': True,
            'data': refugo.to_dict()
        })
    except Exception as e:
        print(f"Erro ao obter refugo Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_rafibag_bp.route('/refugos-rafibag/<int:refugo_id>', methods=['PUT'])
def atualizar_refugo_rafibag(refugo_id):
    """Atualizar registro de refugo Rafibag"""
    try:
        refugo = RefugoRafibag.query.get_or_404(refugo_id)
        data = request.get_json()
        
        # Atualizar campos permitidos
        if 'maquina_id' in data:
            refugo.maquina_id = data['maquina_id']
        if 'funcionario_id' in data:
            refugo.funcionario_id = data['funcionario_id']
        if 'data_refugo' in data:
            refugo.data_refugo = datetime.strptime(data['data_refugo'], '%Y-%m-%d').date()
        if 'hora_refugo' in data:
            refugo.hora_refugo = data['hora_refugo']
        if 'turno' in data:
            refugo.turno = data['turno']
        if 'tipo_produto' in data:
            refugo.tipo_produto = data['tipo_produto']
        if 'tipo_defeito' in data:
            refugo.tipo_defeito = data['tipo_defeito']
        if 'quantidade_metros' in data:
            refugo.quantidade_metros = float(data['quantidade_metros']) if data['quantidade_metros'] else None
        if 'peso_kg' in data:
            refugo.peso_kg = float(data['peso_kg']) if data['peso_kg'] else None
        if 'quantidade_unidades' in data:
            refugo.quantidade_unidades = float(data['quantidade_unidades']) if data['quantidade_unidades'] else None
        if 'gravidade' in data:
            refugo.gravidade = data['gravidade']
        if 'descricao' in data:
            refugo.descricao = data['descricao']
        if 'causa_raiz' in data:
            refugo.causa_raiz = data['causa_raiz']
        if 'acao_corretiva' in data:
            refugo.acao_corretiva = data['acao_corretiva']
        if 'acao_preventiva' in data:
            refugo.acao_preventiva = data['acao_preventiva']
        if 'lote' in data:
            refugo.lote = data['lote']
        if 'responsavel_analise' in data:
            refugo.responsavel_analise = data['responsavel_analise']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Refugo atualizado com sucesso',
            'data': refugo.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao atualizar refugo Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_rafibag_bp.route('/refugos-rafibag/<int:refugo_id>', methods=['DELETE'])
def excluir_refugo_rafibag(refugo_id):
    """Excluir refugo Rafibag (soft delete)"""
    try:
        refugo = RefugoRafibag.query.get_or_404(refugo_id)
        
        # Soft delete - apenas marca como inativo
        refugo.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Refugo excluído com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao excluir refugo Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@refugos_rafibag_bp.route('/refugos-rafibag/estatisticas', methods=['GET'])
def estatisticas_refugos_rafibag():
    """Estatísticas de refugos Rafibag"""
    try:
        periodo = request.args.get('periodo', 'mes')
        
        # Definir range de datas
        data_hoje = agora().date()
        
        if periodo == 'hoje':
            data_inicio = data_hoje
        elif periodo == 'semana':
            data_inicio = data_hoje - timedelta(days=data_hoje.weekday())
        elif periodo == 'mes':
            data_inicio = data_hoje.replace(day=1)
        else:  # todos
            data_inicio = datetime(2000, 1, 1).date()
        
        # Estatísticas gerais
        refugos = RefugoRafibag.query.filter(
            RefugoRafibag.data_refugo >= data_inicio,
            RefugoRafibag.ativo == True
        ).all()
        
        total_refugos = len(refugos)
        total_metros = sum([float(r.quantidade_metros) for r in refugos if r.quantidade_metros])
        total_kg = sum([float(r.peso_kg) for r in refugos if r.peso_kg])
        total_unidades = sum([float(r.quantidade_unidades) for r in refugos if r.quantidade_unidades])
        
        # Estatísticas por gravidade
        por_gravidade = db.session.query(
            RefugoRafibag.gravidade,
            func.count(RefugoRafibag.id).label('total')
        ).filter(
            RefugoRafibag.data_refugo >= data_inicio,
            RefugoRafibag.ativo == True
        ).group_by(RefugoRafibag.gravidade).all()
        
        gravidades = {g: t for g, t in por_gravidade}
        
        # Estatísticas por tipo de defeito
        por_defeito = db.session.query(
            RefugoRafibag.tipo_defeito,
            func.count(RefugoRafibag.id).label('total')
        ).filter(
            RefugoRafibag.data_refugo >= data_inicio,
            RefugoRafibag.ativo == True
        ).group_by(RefugoRafibag.tipo_defeito).order_by(func.count(RefugoRafibag.id).desc()).limit(10).all()
        
        defeitos = [{'tipo': d, 'total': t} for d, t in por_defeito]
        
        # Estatísticas por máquina
        por_maquina = db.session.query(
            MaquinaRafibag.nome,
            func.count(RefugoRafibag.id).label('total')
        ).join(
            RefugoRafibag, RefugoRafibag.maquina_id == MaquinaRafibag.id
        ).filter(
            RefugoRafibag.data_refugo >= data_inicio,
            RefugoRafibag.ativo == True
        ).group_by(MaquinaRafibag.nome).order_by(func.count(RefugoRafibag.id).desc()).limit(10).all()
        
        maquinas = [{'maquina': m, 'total': t} for m, t in por_maquina]
        
        return jsonify({
            'success': True,
            'data': {
                'total_refugos': total_refugos,
                'total_metros': round(total_metros, 2),
                'total_kg': round(total_kg, 2),
                'total_unidades': round(total_unidades, 2),
                'por_gravidade': gravidades,
                'top_defeitos': defeitos,
                'top_maquinas': maquinas,
                'periodo': periodo
            }
        })
        
    except Exception as e:
        print(f"Erro ao calcular estatísticas de refugos Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
