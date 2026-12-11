from flask import Blueprint, jsonify, request
from app.models.funcionario import Funcionario, FuncionarioRafibag
from app.models.user import db
import random

funcionarios_bp = Blueprint('funcionarios', __name__)


@funcionarios_bp.route('/funcionarios', methods=['GET'])
def get_funcionarios():
    try:
        setor = request.args.get('setor', type=str)
        query = Funcionario.query
        if setor:
            setor_normalizado = setor.strip().upper().replace('_', ' ')
            setores_equivalentes = {
                'TEC LEVE': ('TEC_LEVE', 'TEC LEVE', 'TECELAGEM LEVE'),
                'TECELAGEM BAG': ('TECELAGEM BAG',)
            }
            valores_setor = setores_equivalentes.get(setor_normalizado, (setor.strip().upper(),))
            query = query.filter(db.func.upper(Funcionario.setor).in_(valores_setor))

        funcionarios = query.all()
        return jsonify([f.to_dict() for f in funcionarios])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios', methods=['POST'])
def create_funcionario():
    try:
        data = request.json or {}
        if not data.get('nome_completo'):
            return jsonify({'error': 'Nome completo é obrigatório'}), 400

        email_candidate = data.get('email')
        if email_candidate:
            while Funcionario.query.filter_by(email=email_candidate).first():
                email_candidate = f"{email_candidate.split('@')[0]}.{random.randint(1000,9999)}@{email_candidate.split('@')[-1]}"

        funcionario = Funcionario(
            email=email_candidate,
            nome_completo=data.get('nome_completo', ''),
            turno=data.get('turno'),
            funcao=data.get('funcao'),
            setor=(data.get('setor') or 'TECELAGEM BAG').strip().upper(),
            ativo=data.get('ativo', True)
        )

        db.session.add(funcionario)
        db.session.commit()

        func_dict = funcionario.to_dict()
        return jsonify(func_dict), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios/<int:funcionario_id>', methods=['GET'])
def get_funcionario(funcionario_id):
    try:
        f = Funcionario.query.get_or_404(funcionario_id)
        return jsonify(f.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios/<int:funcionario_id>', methods=['PUT'])
def update_funcionario(funcionario_id):
    try:
        print(f"Tentando atualizar funcionário ID: {funcionario_id}")
        funcionario = Funcionario.query.get(funcionario_id)
        
        if not funcionario:
            print(f"Funcionário ID {funcionario_id} não encontrado")
            return jsonify({'success': False, 'error': f'Funcionário com ID {funcionario_id} não encontrado'}), 404
        
        print(f"Funcionário encontrado: {funcionario.nome_completo}")
        
        data = request.json or {}
        print(f"Dados recebidos: {data}")

        funcionario.nome_completo = data.get('nome_completo', funcionario.nome_completo)
        funcionario.turno = data.get('turno', funcionario.turno)
        funcionario.funcao = data.get('funcao', funcionario.funcao)
        if 'setor' in data and data.get('setor'):
            funcionario.setor = str(data.get('setor')).strip().upper()
        funcionario.ativo = data.get('ativo', funcionario.ativo)

        db.session.commit()
        print(f"Funcionário atualizado com sucesso")
        return jsonify({'success': True, 'data': funcionario.to_dict()})
    except Exception as e:
        print(f"Erro ao atualizar funcionário: {str(e)}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios/<int:funcionario_id>', methods=['DELETE'])
def delete_funcionario(funcionario_id):
    """Inativa funcionário (soft delete)"""
    try:
        funcionario = Funcionario.query.get_or_404(funcionario_id)
        funcionario.ativo = False
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios-rafibag', methods=['GET'])
def get_funcionarios_rafibag():
    try:
        funcionarios = FuncionarioRafibag.query.all()
        return jsonify([f.to_dict() for f in funcionarios])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios-rafibag', methods=['POST'])
def create_funcionario_rafibag():
    try:
        data = request.json or {}
        if not data.get('nome_completo'):
            return jsonify({'error': 'Nome completo é obrigatório'}), 400

        funcionario = FuncionarioRafibag(
            nome_completo=data.get('nome_completo', ''),
            turno=data.get('turno'),
            funcao=data.get('funcao'),
            ativo=data.get('ativo', True)
        )

        db.session.add(funcionario)
        db.session.commit()

        return jsonify(funcionario.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios-rafibag/<int:funcionario_id>', methods=['GET'])
def get_funcionario_rafibag(funcionario_id):
    try:
        f = FuncionarioRafibag.query.get_or_404(funcionario_id)
        return jsonify(f.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios-rafibag/<int:funcionario_id>', methods=['PUT'])
def update_funcionario_rafibag(funcionario_id):
    try:
        funcionario = FuncionarioRafibag.query.get(funcionario_id)
        if not funcionario:
            return jsonify({'success': False, 'error': f'Funcionário Rafibag com ID {funcionario_id} não encontrado'}), 404

        data = request.json or {}

        funcionario.nome_completo = data.get('nome_completo', funcionario.nome_completo)
        funcionario.turno = data.get('turno', funcionario.turno)
        funcionario.funcao = data.get('funcao', funcionario.funcao)
        funcionario.ativo = data.get('ativo', funcionario.ativo)

        db.session.commit()
        return jsonify({'success': True, 'data': funcionario.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@funcionarios_bp.route('/funcionarios-rafibag/<int:funcionario_id>', methods=['DELETE'])
def delete_funcionario_rafibag(funcionario_id):
    """Inativa funcionário RAFIBAG (soft delete)"""
    try:
        funcionario = FuncionarioRafibag.query.get_or_404(funcionario_id)
        funcionario.ativo = False
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
