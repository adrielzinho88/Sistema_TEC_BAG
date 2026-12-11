from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from app.models.ata import Ata
from app.models.user import db
from app.utils.timezone import agora, hoje

atas_bp = Blueprint('atas', __name__)

@atas_bp.route('/api/atas', methods=['GET'])
def listar_atas():
    """Listar atas com filtros"""
    try:
        periodo = request.args.get('periodo', 'semana')
        turno = request.args.get('turno', '')
        busca = request.args.get('busca', '')
        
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
        query = Ata.query.filter(Ata.data >= data_inicio)
        
        # Filtrar por turno
        if turno:
            query = query.filter(Ata.turno == turno)
        
        # Filtrar por busca
        if busca:
            search_pattern = f'%{busca}%'
            query = query.filter(
                db.or_(
                    Ata.assistente.ilike(search_pattern),
                    Ata.tecelagem.ilike(search_pattern),
                    Ata.impressao.ilike(search_pattern),
                    Ata.acabamento.ilike(search_pattern),
                    Ata.responsavel.ilike(search_pattern)
                )
            )
        
        # Ordenar por data decrescente
        query = query.order_by(Ata.data.desc(), Ata.turno.desc())
        
        atas = query.all()
        
        return jsonify({
            'success': True,
            'data': [ata.to_dict() for ata in atas]
        })
        
    except Exception as e:
        print(f"Erro ao listar atas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_bp.route('/api/atas/<int:id>', methods=['GET'])
def obter_ata(id):
    """Obter uma ata específica"""
    try:
        ata = Ata.query.get(id)
        
        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404
        
        return jsonify({
            'success': True,
            'data': ata.to_dict()
        })
        
    except Exception as e:
        print(f"Erro ao obter ata: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_bp.route('/api/atas', methods=['POST'])
def criar_ata():
    """Criar uma nova ata"""
    try:
        dados = request.get_json()
        
        # Validar campos obrigatórios
        campos_obrigatorios = ['data', 'turno', 'assistente']
        for campo in campos_obrigatorios:
            if not dados.get(campo):
                return jsonify({'success': False, 'error': f'Campo {campo} é obrigatório'}), 400
        
        # Converter data string para objeto date
        data_ata = datetime.strptime(dados['data'], '%Y-%m-%d').date()
        
        # Criar nova ata
        ata = Ata(
            data=data_ata,
            turno=dados['turno'],
            assistente=dados['assistente'],
            tecelagem=dados.get('tecelagem', ''),
            impressao=dados.get('impressao', ''),
            acabamento=dados.get('acabamento', ''),
            bpf=dados.get('bpf', ''),
            responsavel=dados.get('responsavel', ''),
            assinatura_tecelagem=dados.get('assinatura_tecelagem') or None,
            assinatura_impressao=dados.get('assinatura_impressao') or None,
            assinatura_acabamento=dados.get('assinatura_acabamento') or None,
            assinatura_bpf=dados.get('assinatura_bpf') or None,
            criado_em=agora(),
            atualizado_em=agora()
        )
        
        db.session.add(ata)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': ata.to_dict(),
            'message': 'Ata criada com sucesso'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar ata: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_bp.route('/api/atas/<int:id>', methods=['PUT'])
def atualizar_ata(id):
    """Atualizar uma ata existente"""
    try:
        ata = Ata.query.get(id)
        
        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404
        
        dados = request.get_json()
        
        # Atualizar campos
        if 'data' in dados:
            ata.data = datetime.strptime(dados['data'], '%Y-%m-%d').date()
        if 'turno' in dados:
            ata.turno = dados['turno']
        if 'assistente' in dados:
            ata.assistente = dados['assistente']
        if 'tecelagem' in dados:
            ata.tecelagem = dados['tecelagem']
        if 'impressao' in dados:
            ata.impressao = dados['impressao']
        if 'acabamento' in dados:
            ata.acabamento = dados['acabamento']
        if 'bpf' in dados:
            ata.bpf = dados['bpf']
        if 'responsavel' in dados:
            ata.responsavel = dados['responsavel']
        if 'assinatura_tecelagem' in dados:
            ata.assinatura_tecelagem = dados['assinatura_tecelagem'] or None
        if 'assinatura_impressao' in dados:
            ata.assinatura_impressao = dados['assinatura_impressao'] or None
        if 'assinatura_acabamento' in dados:
            ata.assinatura_acabamento = dados['assinatura_acabamento'] or None
        if 'assinatura_bpf' in dados:
            ata.assinatura_bpf = dados['assinatura_bpf'] or None

        ata.atualizado_em = agora()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': ata.to_dict(),
            'message': 'Ata atualizada com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao atualizar ata: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_bp.route('/api/atas/<int:id>', methods=['DELETE'])
def excluir_ata(id):
    """Excluir uma ata"""
    try:
        ata = Ata.query.get(id)
        
        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404
        
        db.session.delete(ata)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Ata excluída com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao excluir ata: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
