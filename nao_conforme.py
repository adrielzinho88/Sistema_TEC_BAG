"""
Blueprint para gerenciar produtos não conformes e liberações
Módulo de Qualidade - Controle de Não Conformidade
"""

from flask import Blueprint, request, jsonify, render_template
from datetime import datetime, timedelta
from app.models.Tecelagem import NaoConforme, NaoConformeRafibag, NaoConformeSupra, Maquina, MaquinaRafibag, Produto
from app.models.funcionario import Funcionario, FuncionarioRafibag
from app.models.user import db
from app.utils.timezone import agora, hoje

nao_conforme_bp = Blueprint('nao_conforme', __name__)


def _periodo_para_data_inicio(periodo):
    hoje = agora().date()
    if periodo == 'hoje':
        return hoje
    if periodo == 'semana':
        return hoje - timedelta(days=hoje.weekday())
    if periodo == 'mes':
        return hoje.replace(day=1)
    return datetime(2000, 1, 1).date()


def _listar_nao_conforme_generico(modelo_nc, modelo_maquina, modelo_funcionario):
    periodo = request.args.get('periodo', 'mes')
    status = request.args.get('status', '')
    tipo_falha = request.args.get('tipo_falha', '')
    setor = request.args.get('setor', '')

    data_inicio = _periodo_para_data_inicio(periodo)

    query = db.session.query(
        modelo_nc,
        modelo_maquina.nome.label('maquina_nome'),
        Produto.nome.label('produto_nome'),
        modelo_funcionario.nome_completo.label('funcionario_nome')
    ).outerjoin(
        modelo_maquina, modelo_maquina.id == modelo_nc.maquina_id
    ).outerjoin(
        Produto, Produto.id == modelo_nc.produto_id
    ).outerjoin(
        modelo_funcionario, modelo_funcionario.id == modelo_nc.funcionario_id
    ).filter(
        modelo_nc.data_lancamento >= data_inicio
    )

    if status:
        query = query.filter(modelo_nc.status == status)

    if tipo_falha:
        query = query.filter(modelo_nc.tipo_falha == tipo_falha)

    if setor:
        # setor é gravado sempre em maiúsculas — comparação direta usa índice
        query = query.filter(modelo_nc.setor == setor.strip().upper())

    query = query.order_by(modelo_nc.data_lancamento.desc(), modelo_nc.hora_lancamento.desc())
    resultados = query.all()

    dados = []
    for resultado in resultados:
        nc = resultado[0]
        dados.append({
            'id': nc.id,
            'numero_nc': nc.numero_nc,
            'maquina_id': nc.maquina_id,
            'produto_id': nc.produto_id,
            'funcionario_id': nc.funcionario_id,
            'data_lancamento': nc.data_lancamento.strftime('%Y-%m-%d'),
            'hora_lancamento': nc.hora_lancamento,
            'data': nc.data_lancamento.strftime('%d/%m/%Y'),
            'hora': nc.hora_lancamento,
            'maquina': resultado.maquina_nome or 'N/A',
            'produto': resultado.produto_nome or 'N/A',
            'setor': nc.setor,
            'tipo_falha': nc.tipo_falha,
            'status': nc.status,
            'funcionario': resultado.funcionario_nome or 'N/A',
            'observacoes': nc.observacoes or '',
            'descricao_produto': nc.descricao_produto or '',
            'assinatura': nc.assinatura if nc.assinatura else False,
            'data_liberacao': nc.data_liberacao.strftime('%d/%m/%Y') if nc.data_liberacao else None,
            'hora_liberacao': nc.hora_liberacao if nc.hora_liberacao else None,
            'observacoes_liberacao': nc.observacoes_liberacao or ''
        })

    return jsonify({
        'success': True,
        'data': dados,
        'total': len(dados)
    })


def _criar_nao_conforme_generico(modelo_nc):
    dados = request.get_json() or {}

    ultima_nc = db.session.query(modelo_nc).order_by(modelo_nc.numero_nc.desc()).first()
    numero_nc = 1 if not ultima_nc else int(ultima_nc.numero_nc) + 1

    nova_nc = modelo_nc(
        numero_nc=numero_nc,
        data_lancamento=datetime.strptime(dados['data'], '%Y-%m-%d').date(),
        hora_lancamento=dados.get('hora', ''),
        maquina_id=dados.get('maquina_id'),
        produto_id=dados.get('produto_id'),
        setor=(dados.get('setor') or '').strip().upper(),
        tipo_falha=dados.get('tipo_falha', ''),
        status='aberta',
        funcionario_id=dados.get('funcionario_id'),
        observacoes=dados.get('observacoes', ''),
        descricao_produto=dados.get('descricao_produto', ''),
        assinatura=dados.get('assinatura', False)
    )

    db.session.add(nova_nc)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'NC #{numero_nc} criada com sucesso',
        'numero_nc': numero_nc,
        'id': nova_nc.id
    }), 201


def _atualizar_nao_conforme_generico(modelo_nc, nc_id):
    nc = db.session.query(modelo_nc).get(nc_id)

    if not nc:
        return jsonify({'success': False, 'error': 'NC não encontrada'}), 404

    dados = request.get_json() or {}

    if not dados.get('data') or not dados.get('setor') or not dados.get('tipo_falha'):
        return jsonify({'success': False, 'error': 'Data, setor e tipo de falha são obrigatórios'}), 400

    nc.data_lancamento = datetime.strptime(dados['data'], '%Y-%m-%d').date()
    nc.hora_lancamento = dados.get('hora', '')
    nc.maquina_id = dados.get('maquina_id')
    nc.produto_id = dados.get('produto_id')
    nc.funcionario_id = dados.get('funcionario_id')
    nc.setor = (dados.get('setor') or '').strip().upper()
    nc.tipo_falha = dados.get('tipo_falha', '')
    nc.observacoes = dados.get('observacoes', '')
    nc.descricao_produto = dados.get('descricao_produto', '')

    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'NC #{nc.numero_nc} atualizada com sucesso',
        'numero_nc': nc.numero_nc,
        'id': nc.id
    })


def _liberar_nao_conforme_generico(modelo_nc, nc_id):
    nc = db.session.query(modelo_nc).get(nc_id)

    if not nc:
        return jsonify({'success': False, 'error': 'NC não encontrada'}), 404

    dados = request.get_json() or {}

    nc.status = 'liberada'
    nc.data_liberacao = agora().date()
    nc.hora_liberacao = agora().strftime('%H:%M')
    nc.observacoes_liberacao = dados.get('observacoes_liberacao', '')

    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'NC #{nc.numero_nc} liberada com sucesso'
    })


def _deletar_nao_conforme_generico(modelo_nc, nc_id):
    nc = db.session.query(modelo_nc).get(nc_id)

    if not nc:
        return jsonify({'success': False, 'error': 'NC não encontrada'}), 404

    db.session.delete(nc)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'NC #{nc.numero_nc} deletada com sucesso'
    })

@nao_conforme_bp.route('/nao-conforme', methods=['GET'])
def listar_nao_conforme():
    """Listar produtos não conformes com filtros"""
    try:
        return _listar_nao_conforme_generico(NaoConforme, Maquina, Funcionario)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@nao_conforme_bp.route('/nao-conforme', methods=['POST'])
def criar_nao_conforme():
    """Criar novo registro de não conformidade"""
    try:
        return _criar_nao_conforme_generico(NaoConforme)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@nao_conforme_bp.route('/nao-conforme/<int:nc_id>', methods=['PUT'])
def atualizar_nao_conforme(nc_id):
    """Atualizar um registro de não conformidade"""
    try:
        return _atualizar_nao_conforme_generico(NaoConforme, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@nao_conforme_bp.route('/nao-conforme/<int:nc_id>/liberar', methods=['PUT'])
def liberar_nao_conforme(nc_id):
    """Liberar/aprovar um produto não conforme"""
    try:
        return _liberar_nao_conforme_generico(NaoConforme, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@nao_conforme_bp.route('/nao-conforme/<int:nc_id>', methods=['DELETE'])
def deletar_nao_conforme(nc_id):
    """Deletar um registro de não conformidade"""
    try:
        return _deletar_nao_conforme_generico(NaoConforme, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-rafibag', methods=['GET'])
def listar_nao_conforme_rafibag():
    """Listar produtos não conformes Rafibag com filtros"""
    try:
        return _listar_nao_conforme_generico(NaoConformeRafibag, MaquinaRafibag, FuncionarioRafibag)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-rafibag', methods=['POST'])
def criar_nao_conforme_rafibag():
    """Criar novo registro de não conformidade Rafibag"""
    try:
        return _criar_nao_conforme_generico(NaoConformeRafibag)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-rafibag/<int:nc_id>', methods=['PUT'])
def atualizar_nao_conforme_rafibag(nc_id):
    """Atualizar um registro de não conformidade Rafibag"""
    try:
        return _atualizar_nao_conforme_generico(NaoConformeRafibag, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-rafibag/<int:nc_id>/liberar', methods=['PUT'])
def liberar_nao_conforme_rafibag(nc_id):
    """Liberar/aprovar um produto não conforme Rafibag"""
    try:
        return _liberar_nao_conforme_generico(NaoConformeRafibag, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-rafibag/<int:nc_id>', methods=['DELETE'])
def deletar_nao_conforme_rafibag(nc_id):
    """Deletar um registro de não conformidade Rafibag"""
    try:
        return _deletar_nao_conforme_generico(NaoConformeRafibag, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-supra', methods=['GET'])
def listar_nao_conforme_supra():
    """Listar produtos não conformes Supra com filtros"""
    try:
        return _listar_nao_conforme_generico(NaoConformeSupra, Maquina, Funcionario)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-supra', methods=['POST'])
def criar_nao_conforme_supra():
    """Criar novo registro de não conformidade Supra"""
    try:
        return _criar_nao_conforme_generico(NaoConformeSupra)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-supra/<int:nc_id>', methods=['PUT'])
def atualizar_nao_conforme_supra(nc_id):
    """Atualizar um registro de não conformidade Supra"""
    try:
        return _atualizar_nao_conforme_generico(NaoConformeSupra, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-supra/<int:nc_id>/liberar', methods=['PUT'])
def liberar_nao_conforme_supra(nc_id):
    """Liberar/aprovar um produto não conforme Supra"""
    try:
        return _liberar_nao_conforme_generico(NaoConformeSupra, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-supra/<int:nc_id>', methods=['DELETE'])
def deletar_nao_conforme_supra(nc_id):
    """Deletar um registro de não conformidade Supra"""
    try:
        return _deletar_nao_conforme_generico(NaoConformeSupra, nc_id)
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@nao_conforme_bp.route('/nao-conforme/tipos-falha', methods=['GET'])
def get_tipos_falha():
    """Obter lista de tipos de falha mais comuns"""
    try:
        tipos = [
            'Defeito de Tecelagem',
            'Defeito de Costura',
            'Defeito de Acabamento',
            'Defeito de Cor',
            'Defeito de Dimensional',
            'Contaminação',
            'Perda de Matéria-Prima',
            'Outro'
        ]
        
        return jsonify({
            'success': True,
            'tipos': tipos
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-rafibag/tipos-falha', methods=['GET'])
def get_tipos_falha_rafibag():
    return get_tipos_falha()

@nao_conforme_bp.route('/nao-conforme-supra/tipos-falha', methods=['GET'])
def get_tipos_falha_supra():
    return get_tipos_falha()

@nao_conforme_bp.route('/nao-conforme/setores', methods=['GET'])
def get_setores():
    """Obter lista de setores"""
    try:
        setores = [
            'Tecelagem',
            'Acabamento',
            'Costura',
            'Controle de Qualidade',
            'Embalagem',
            'Outro'
        ]
        
        return jsonify({
            'success': True,
            'setores': setores
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@nao_conforme_bp.route('/nao-conforme-rafibag/setores', methods=['GET'])
def get_setores_rafibag():
    return get_setores()

@nao_conforme_bp.route('/nao-conforme-supra/setores', methods=['GET'])
def get_setores_supra():
    return get_setores()
