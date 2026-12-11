from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from app.models.ata import AtaRafibag
from app.models.user import db
from app.utils.timezone import agora

atas_rafibag_bp = Blueprint('atas_rafibag', __name__)


@atas_rafibag_bp.route('/api/atas-rafibag', methods=['GET'])
def listar_atas_rafibag():
    """Listar atas Rafibag com filtros"""
    try:
        periodo = request.args.get('periodo', 'semana')
        turno = request.args.get('turno', '')
        busca = request.args.get('busca', '')

        hoje = agora().date()

        if periodo == 'hoje':
            data_inicio = hoje
        elif periodo == 'semana':
            data_inicio = hoje - timedelta(days=hoje.weekday())
        elif periodo == 'mes':
            data_inicio = hoje.replace(day=1)
        else:  # todos
            data_inicio = datetime(2000, 1, 1).date()

        query = AtaRafibag.query.filter(AtaRafibag.data >= data_inicio)

        if turno:
            query = query.filter(AtaRafibag.turno == turno)

        if busca:
            search_pattern = f'%{busca}%'
            query = query.filter(
                db.or_(
                    AtaRafibag.assistente.ilike(search_pattern),
                    AtaRafibag.corte_corpo.ilike(search_pattern),
                    AtaRafibag.corte_acessorios.ilike(search_pattern),
                    AtaRafibag.corte_alca.ilike(search_pattern),
                    AtaRafibag.corte_trava.ilike(search_pattern),
                    AtaRafibag.responsavel.ilike(search_pattern)
                )
            )

        query = query.order_by(AtaRafibag.data.desc(), AtaRafibag.turno.desc())
        atas = query.all()

        return jsonify({
            'success': True,
            'data': [ata.to_dict() for ata in atas]
        })

    except Exception as e:
        print(f"Erro ao listar atas Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_rafibag_bp.route('/api/atas-rafibag/<int:id>', methods=['GET'])
def obter_ata_rafibag(id):
    """Obter uma ata Rafibag específica"""
    try:
        ata = AtaRafibag.query.get(id)

        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404

        return jsonify({
            'success': True,
            'data': ata.to_dict()
        })

    except Exception as e:
        print(f"Erro ao obter ata Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_rafibag_bp.route('/api/atas-rafibag', methods=['POST'])
def criar_ata_rafibag():
    """Criar uma nova ata Rafibag"""
    try:
        dados = request.get_json()

        campos_obrigatorios = ['data', 'turno', 'assistente']
        for campo in campos_obrigatorios:
            if not dados.get(campo):
                return jsonify({'success': False, 'error': f'Campo {campo} é obrigatório'}), 400

        data_ata = datetime.strptime(dados['data'], '%Y-%m-%d').date()

        ata = AtaRafibag(
            data=data_ata,
            turno=dados['turno'],
            assistente=dados['assistente'],
            corte_corpo=dados.get('corte_corpo', ''),
            corte_acessorios=dados.get('corte_acessorios', ''),
            corte_alca=dados.get('corte_alca', ''),
            corte_trava=dados.get('corte_trava', ''),
            bpf=dados.get('bpf', ''),
            responsavel=dados.get('responsavel', ''),
            assinatura_corte_corpo=dados.get('assinatura_corte_corpo') or None,
            assinatura_corte_acessorios=dados.get('assinatura_corte_acessorios') or None,
            assinatura_corte_alca=dados.get('assinatura_corte_alca') or None,
            assinatura_corte_trava=dados.get('assinatura_corte_trava') or None,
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
        print(f"Erro ao criar ata Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_rafibag_bp.route('/api/atas-rafibag/<int:id>', methods=['PUT'])
def atualizar_ata_rafibag(id):
    """Atualizar uma ata Rafibag existente"""
    try:
        ata = AtaRafibag.query.get(id)

        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404

        dados = request.get_json()

        if 'data' in dados:
            ata.data = datetime.strptime(dados['data'], '%Y-%m-%d').date()
        if 'turno' in dados:
            ata.turno = dados['turno']
        if 'assistente' in dados:
            ata.assistente = dados['assistente']
        if 'corte_corpo' in dados:
            ata.corte_corpo = dados['corte_corpo']
        if 'corte_acessorios' in dados:
            ata.corte_acessorios = dados['corte_acessorios']
        if 'corte_alca' in dados:
            ata.corte_alca = dados['corte_alca']
        if 'corte_trava' in dados:
            ata.corte_trava = dados['corte_trava']
        if 'bpf' in dados:
            ata.bpf = dados['bpf']
        if 'responsavel' in dados:
            ata.responsavel = dados['responsavel']
        if 'assinatura_corte_corpo' in dados:
            ata.assinatura_corte_corpo = dados['assinatura_corte_corpo'] or None
        if 'assinatura_corte_acessorios' in dados:
            ata.assinatura_corte_acessorios = dados['assinatura_corte_acessorios'] or None
        if 'assinatura_corte_alca' in dados:
            ata.assinatura_corte_alca = dados['assinatura_corte_alca'] or None
        if 'assinatura_corte_trava' in dados:
            ata.assinatura_corte_trava = dados['assinatura_corte_trava'] or None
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
        print(f"Erro ao atualizar ata Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_rafibag_bp.route('/api/atas-rafibag/<int:id>', methods=['DELETE'])
def excluir_ata_rafibag(id):
    """Excluir uma ata Rafibag"""
    try:
        ata = AtaRafibag.query.get(id)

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
        print(f"Erro ao excluir ata Rafibag: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
