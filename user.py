from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required
from app.models.user import User, UserNotificationPreference, db
from app.models.notifications import UserNotification
from app.models.funcionario import Funcionario
from app.access_control import DEFAULT_ACCESS_PAGES
from app.utils.timezone import agora
import random
import time

user_bp = Blueprint('user', __name__)

@user_bp.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

@user_bp.route('/me', methods=['GET'])
def get_me():
    if not current_user.is_authenticated:
        return jsonify({'authenticated': False}), 401

    return jsonify({
        'authenticated': True,
        'id': current_user.id,
        'username': current_user.username,
        'nome_completo': current_user.nome_completo,
        'admin': current_user.admin,
        'access_pages': current_user.get_access_pages()
    })

@user_bp.route('/users', methods=['POST'])
def create_user():
    
    data = request.json
    email_value = (data.get('email') or '').strip()
    email_candidate = email_value or None
    if email_candidate and User.query.filter_by(email=email_candidate).first():
        return jsonify({'error': 'Email já existe'}), 409

    user = User(
        username=data['username'],
        email=email_candidate,
        nome_completo=data.get('nome_completo', ''),
        turno=data.get('turno'),
        funcao=data.get('funcao'),
        ativo=data.get('ativo', True),
        admin=data.get('admin', False)
    )
    user.set_password(data.get('password', 'temp123'))
    user.set_access_pages(data.get('access_pages') or DEFAULT_ACCESS_PAGES)
    user.notification_preference = UserNotificationPreference(
        receive_machine_stop_notifications=bool(data.get('receive_machine_stop_notifications', False))
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.json
    user.username = data.get('username', user.username)
    if 'email' in data:
        email_value = (data.get('email') or '').strip()
        email_candidate = email_value or None
        if email_candidate and email_candidate != user.email:
            if User.query.filter_by(email=email_candidate).first():
                return jsonify({'error': 'Email já existe'}), 409
        user.email = email_candidate
    user.nome_completo = data.get('nome_completo', user.nome_completo)
    user.turno = data.get('turno', user.turno)
    user.funcao = data.get('funcao', user.funcao)
    if 'ativo' in data:
        user.ativo = data.get('ativo', user.ativo)
    if 'admin' in data:
        user.admin = data.get('admin', user.admin)
    if data.get('password'):
        user.set_password(data['password'])
    if 'access_pages' in data:
        user.set_access_pages(data.get('access_pages'))
    if 'receive_machine_stop_notifications' in data:
        if user.notification_preference is None:
            user.notification_preference = UserNotificationPreference()
        user.notification_preference.receive_machine_stop_notifications = bool(
            data['receive_machine_stop_notifications']
        )
    db.session.commit()
    return jsonify(user.to_dict())

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Usuário excluído com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@user_bp.route('/notifications', methods=['GET'])
@login_required
def get_notifications():
    notifications = (
        UserNotification.query
        .filter_by(user_id=current_user.id)
        .order_by(UserNotification.created_at.desc())
        .limit(30)
        .all()
    )
    unread_count = UserNotification.query.filter_by(
        user_id=current_user.id,
        read_at=None
    ).count()
    return jsonify({
        'notifications': [notification.to_dict() for notification in notifications],
        'unread_count': unread_count
    })


@user_bp.route('/notifications/<int:notification_id>/read', methods=['PUT'])
@login_required
def mark_notification_read(notification_id):
    notification = UserNotification.query.filter_by(
        id=notification_id,
        user_id=current_user.id
    ).first_or_404()
    if notification.read_at is None:
        notification.read_at = agora()
        db.session.commit()
    return jsonify({'success': True})


@user_bp.route('/notifications/read-all', methods=['PUT'])
@login_required
def mark_all_notifications_read():
    UserNotification.query.filter_by(
        user_id=current_user.id,
        read_at=None
    ).update({'read_at': agora()}, synchronize_session=False)
    db.session.commit()
    return jsonify({'success': True})

# Rotas para funcionários (separado de users de login)
@user_bp.route('/funcionarios', methods=['GET'])
def get_funcionarios():
    """Lista todos os funcionários (cadastros operacionais)"""
    try:
        setor = (request.args.get('setor') or '').strip().upper()
        query = Funcionario.query
        if setor:
            setor_normalizado = setor.replace('_', ' ')
            setores_equivalentes = {
                'SUPRA': ('SUPRA',),
                'TEC LEVE': ('TEC_LEVE', 'TEC LEVE', 'TECELAGEM LEVE'),
                'TECELAGEM BAG': ('TECELAGEM BAG',)
            }
            valores_setor = setores_equivalentes.get(setor_normalizado, (setor,))
            query = query.filter(db.func.upper(Funcionario.setor).in_(valores_setor))

        funcionarios_list = query.all()
        funcionarios = []
        for func in funcionarios_list:
            funcionario_dict = func.to_dict()
            funcionarios.append(funcionario_dict)
        return jsonify(funcionarios)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/funcionarios', methods=['POST'])
def create_funcionario():
    """Cria um novo funcionário"""
    try:
        data = request.json
        
        # Validação básica
        if not data.get('nome_completo'):
            return jsonify({'error': 'Nome completo é obrigatório'}), 400
        
        # Criar novo funcionário (email opcional)
        email = data.get('email') or None
        if email:
            # Verificar se email já existe
            if Funcionario.query.filter_by(email=email).first():
                return jsonify({'error': 'Email já existe'}), 409

        funcionario = Funcionario(
            nome_completo=data['nome_completo'],
            email=email,
            turno=data.get('turno'),
            funcao=data.get('funcao'),
            setor=(data.get('setor') or 'TECELAGEM BAG').strip().upper(),
            ativo=data.get('ativo', True)
        )
        
        db.session.add(funcionario)
        db.session.commit()
        
        return jsonify(funcionario.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/funcionarios/<int:funcionario_id>', methods=['GET'])
def get_funcionario(funcionario_id):
    """Busca um funcionário específico"""
    try:
        funcionario = Funcionario.query.get_or_404(funcionario_id)
        return jsonify(funcionario.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/funcionarios/<int:funcionario_id>', methods=['PUT'])
def update_funcionario(funcionario_id):
    """Atualiza um funcionário"""
    try:
        funcionario = Funcionario.query.get_or_404(funcionario_id)
        data = request.json
        
        # Verificar se email já existe em outros registros
        if 'email' in data and data['email'] and data['email'] != funcionario.email:
            if Funcionario.query.filter_by(email=data['email']).first():
                return jsonify({'error': 'Email já existe'}), 409
        
        # Atualizar campos
        funcionario.nome_completo = data.get('nome_completo', funcionario.nome_completo)
        funcionario.turno = data.get('turno', funcionario.turno)
        funcionario.funcao = data.get('funcao', funcionario.funcao)
        if data.get('setor'):
            funcionario.setor = data['setor'].strip().upper()
        funcionario.ativo = data.get('ativo', funcionario.ativo)
        funcionario.email = data.get('email', funcionario.email)
        
        db.session.commit()
        
        return jsonify(funcionario.to_dict())
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/funcionarios/<int:funcionario_id>', methods=['DELETE'])
def delete_funcionario(funcionario_id):
    """Remove um funcionário"""
    try:
        funcionario = Funcionario.query.get_or_404(funcionario_id)
        db.session.delete(funcionario)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
