from datetime import datetime
import json
from flask import Blueprint, render_template, request, jsonify
from app.models.user import db
from flask_login import current_user
from app.models.expedicao import ExpedicaoChecklist

expedicao_bp = Blueprint('expedicao', __name__)


@expedicao_bp.route('/expedicao/checklist')
def checklist():
    """Página simples com checklist de expedição"""
    return render_template(
        'checklist_expedicao.html',
        page_title='Checklist de Expedição',
        data_hora_atual=datetime.now().strftime('%d/%m/%Y %H:%M:%S')
    )


def parse_datetime(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        try:
            return datetime.strptime(value, '%d/%m/%Y %H:%M:%S')
        except ValueError:
            try:
                return datetime.strptime(value, '%d/%m/%Y %H:%M')
            except ValueError:
                return None


@expedicao_bp.route('/api/expedicao/checklist', methods=['POST'])
def api_save_checklist():
    try:
        data = request.get_json() or {}
        item = ExpedicaoChecklist(
            usuario_id=(current_user.id if hasattr(current_user, 'id') else None),
            motorista_nome=data.get('nome_motorista'),
            transportadora=data.get('transportadora'),
            inicio_carregamento=parse_datetime(data.get('inicio_carregamento')),
            etapa=(data.get('etapa') or 'primeira'),
            lacres=False,
            peso=False,
            etiqueta=False,
            documentos=False,
            paletizacao=False,
            carga_segura=False,
            itens=json.dumps(data.get('itens') or {}),
            observacoes=data.get('observacoes')
        )

        db.session.add(item)
        db.session.commit()

        return jsonify({'success': True, 'data': item.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@expedicao_bp.route('/api/expedicao/checklist/<int:checklist_id>', methods=['PUT'])
def api_update_checklist(checklist_id):
    try:
        item = ExpedicaoChecklist.query.get(checklist_id)
        if not item:
            return jsonify({'success': False, 'error': 'Checklist não encontrado'}), 404

        data = request.get_json() or {}

        item.usuario_id = (current_user.id if hasattr(current_user, 'id') else item.usuario_id)
        item.motorista_nome = data.get('nome_motorista')
        item.transportadora = data.get('transportadora')
        item.inicio_carregamento = parse_datetime(data.get('inicio_carregamento'))
        if data.get('etapa'):
            item.etapa = data.get('etapa')
        item.itens = json.dumps(data.get('itens') or {})
        item.observacoes = data.get('observacoes')

        db.session.commit()

        return jsonify({'success': True, 'data': item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@expedicao_bp.route('/api/expedicao/checklist', methods=['GET'])
def api_list_checklists():
    try:
        limit = int(request.args.get('limit', 50))
        items = ExpedicaoChecklist.query.order_by(ExpedicaoChecklist.criado_em.desc()).limit(limit).all()
        return jsonify({'success': True, 'data': [it.to_dict() for it in items]})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
