from flask import Blueprint, jsonify, request
from flask_login import current_user

from app.models.epi import SolicitacaoEPI, CadastroEPI
from app.models.user import db
from app.utils.timezone import agora, hoje

epi_bp = Blueprint('epi', __name__)


@epi_bp.route('/epi', methods=['GET'])
def listar_epi():
    try:
        status = request.args.get('status', '')
        query = SolicitacaoEPI.query
        if status:
            query = query.filter(SolicitacaoEPI.status == status)
        registros = query.order_by(
            SolicitacaoEPI.data_solicitacao.desc(),
            SolicitacaoEPI.hora_solicitacao.desc()
        ).all()
        return jsonify({'success': True, 'data': [r.to_dict() for r in registros], 'total': len(registros)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@epi_bp.route('/epi', methods=['POST'])
def criar_epi():
    try:
        dados = request.get_json() or {}

        epi_descricao = (dados.get('epi_descricao') or '').strip()
        solicitante = (dados.get('solicitante') or '').strip()

        if not epi_descricao:
            return jsonify({'success': False, 'error': 'EPI a solicitar é obrigatório'}), 400
        if not solicitante:
            return jsonify({'success': False, 'error': 'Solicitante é obrigatório'}), 400

        ultima = SolicitacaoEPI.query.order_by(SolicitacaoEPI.numero.desc()).first()
        numero = 1 if not ultima else ultima.numero + 1

        nova = SolicitacaoEPI(
            numero=numero,
            solicitante=solicitante,
            user_id=current_user.id if current_user.is_authenticated else None,
            colaborador=(dados.get('colaborador') or '').strip(),
            epi_descricao=epi_descricao,
            quantidade=max(1, int(dados.get('quantidade') or 1)),
            setor=(dados.get('setor') or '').strip(),
            status='Pendente',
            data_solicitacao=hoje(),
            hora_solicitacao=agora().strftime('%H:%M'),
            observacoes=(dados.get('observacoes') or '').strip(),
            criado_em=agora(),
        )
        db.session.add(nova)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'Solicitação #{numero} criada com sucesso',
            'id': nova.id,
            'numero': numero,
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@epi_bp.route('/epi/<int:epi_id>/liberar', methods=['PUT'])
def liberar_epi(epi_id):
    try:
        registro = SolicitacaoEPI.query.get(epi_id)
        if not registro:
            return jsonify({'success': False, 'error': 'Solicitação não encontrada'}), 404

        dados = request.get_json() or {}
        assinatura = (dados.get('assinatura') or '').strip()
        if not assinatura:
            return jsonify({'success': False, 'error': 'Assinatura é obrigatória para liberar'}), 400

        foto = (dados.get('foto') or '').strip()
        if not foto:
            return jsonify({'success': False, 'error': 'Foto é obrigatória para liberar'}), 400

        nome_usuario = ''
        if current_user.is_authenticated:
            nome_usuario = current_user.nome_completo or current_user.username

        registro.status = 'Liberado'
        registro.assinatura = assinatura
        registro.foto_liberacao = foto
        registro.data_liberacao = agora().date()
        registro.hora_liberacao = agora().strftime('%H:%M')
        registro.liberado_por = nome_usuario
        registro.observacoes_liberacao = (dados.get('observacoes_liberacao') or '').strip()
        db.session.commit()

        return jsonify({'success': True, 'message': f'Solicitação #{registro.numero} liberada com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@epi_bp.route('/epi/<int:epi_id>/recusar', methods=['PUT'])
def recusar_epi(epi_id):
    try:
        registro = SolicitacaoEPI.query.get(epi_id)
        if not registro:
            return jsonify({'success': False, 'error': 'Solicitação não encontrada'}), 404

        dados = request.get_json() or {}
        nome_usuario = ''
        if current_user.is_authenticated:
            nome_usuario = current_user.nome_completo or current_user.username

        registro.status = 'Recusado'
        registro.assinatura = None
        registro.data_liberacao = agora().date()
        registro.hora_liberacao = agora().strftime('%H:%M')
        registro.liberado_por = nome_usuario
        registro.observacoes_liberacao = (dados.get('observacoes_liberacao') or '').strip()
        db.session.commit()

        return jsonify({'success': True, 'message': f'Solicitação #{registro.numero} recusada'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@epi_bp.route('/epi/<int:epi_id>', methods=['DELETE'])
def deletar_epi(epi_id):
    try:
        registro = SolicitacaoEPI.query.get(epi_id)
        if not registro:
            return jsonify({'success': False, 'error': 'Solicitação não encontrada'}), 404

        db.session.delete(registro)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Solicitação excluída com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== CADASTRO DE EPI ====================

@epi_bp.route('/cadastro-epi', methods=['GET'])
def listar_cadastro_epi():
    try:
        apenas_ativos = request.args.get('ativos', '').lower() == '1'
        query = CadastroEPI.query
        if apenas_ativos:
            query = query.filter(CadastroEPI.ativo == True)
        registros = query.order_by(CadastroEPI.nome.asc()).all()
        return jsonify({'success': True, 'data': [r.to_dict() for r in registros]})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@epi_bp.route('/cadastro-epi', methods=['POST'])
def criar_cadastro_epi():
    try:
        dados = request.get_json() or {}
        nome = (dados.get('nome') or '').strip()
        if not nome:
            return jsonify({'success': False, 'error': 'Nome do EPI é obrigatório'}), 400

        from datetime import date as _date

        def _parse_date(val):
            try:
                return _date.fromisoformat(val) if val else None
            except Exception:
                return None

        novo = CadastroEPI(
            nome=nome,
            marca=(dados.get('marca') or '').strip() or None,
            modelo=(dados.get('modelo') or '').strip() or None,
            tamanho=(dados.get('tamanho') or '').strip() or None,
            numero_ca=(dados.get('numero_ca') or '').strip() or None,
            ca_validade=_parse_date(dados.get('ca_validade')),
            codigo_interno=(dados.get('codigo_interno') or '').strip() or None,
            data_aquisicao=_parse_date(dados.get('data_aquisicao')),
            vida_util=int(dados['vida_util']) if dados.get('vida_util') else None,
            descricao=(dados.get('descricao') or '').strip() or None,
            ativo=True,
            criado_em=agora(),
        )
        db.session.add(novo)
        db.session.commit()
        return jsonify({'success': True, 'message': 'EPI cadastrado com sucesso', 'data': novo.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@epi_bp.route('/cadastro-epi/<int:epi_id>', methods=['PUT'])
def atualizar_cadastro_epi(epi_id):
    try:
        registro = CadastroEPI.query.get(epi_id)
        if not registro:
            return jsonify({'success': False, 'error': 'EPI não encontrado'}), 404

        dados = request.get_json() or {}
        nome = (dados.get('nome') or '').strip()
        if not nome:
            return jsonify({'success': False, 'error': 'Nome do EPI é obrigatório'}), 400

        from datetime import date as _date

        def _parse_date(val):
            try:
                return _date.fromisoformat(val) if val else None
            except Exception:
                return None

        registro.nome = nome
        registro.marca = (dados.get('marca') or '').strip() or None
        registro.modelo = (dados.get('modelo') or '').strip() or None
        registro.tamanho = (dados.get('tamanho') or '').strip() or None
        registro.numero_ca = (dados.get('numero_ca') or '').strip() or None
        registro.ca_validade = _parse_date(dados.get('ca_validade'))
        registro.codigo_interno = (dados.get('codigo_interno') or '').strip() or None
        registro.data_aquisicao = _parse_date(dados.get('data_aquisicao'))
        registro.vida_util = int(dados['vida_util']) if dados.get('vida_util') else None
        registro.descricao = (dados.get('descricao') or '').strip() or None
        if 'ativo' in dados:
            registro.ativo = bool(dados['ativo'])
        db.session.commit()
        return jsonify({'success': True, 'message': 'EPI atualizado com sucesso', 'data': registro.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@epi_bp.route('/cadastro-epi/<int:epi_id>', methods=['DELETE'])
def deletar_cadastro_epi(epi_id):
    try:
        registro = CadastroEPI.query.get(epi_id)
        if not registro:
            return jsonify({'success': False, 'error': 'EPI não encontrado'}), 404
        db.session.delete(registro)
        db.session.commit()
        return jsonify({'success': True, 'message': 'EPI excluído com sucesso'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
