import io
import os
import uuid
from pathlib import Path

import qrcode
from flask import Blueprint, current_app, jsonify, request, send_file

from app.models.manuais import ManualManutencao
from app.models.user import db
from app.utils.timezone import agora

manuais_bp = Blueprint('manuais', __name__)


def _pasta_manuais() -> Path:
    pasta = Path(current_app.config['UPLOAD_FOLDER']) / 'manuais'
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def _gerar_qr(conteudo: str) -> bytes:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(conteudo)
    qr.make(fit=True)
    img = qr.make_image(fill_color='black', back_color='white')
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()


# ── POLIJUTA ────────────────────────────────────────────────────────────────

@manuais_bp.route('/api/manuais-polijuta', methods=['GET'])
def listar_manuais_polijuta():
    manuais = (
        ManualManutencao.query
        .filter_by(setor='polijuta')
        .order_by(ManualManutencao.criado_em.desc())
        .all()
    )
    return jsonify({'success': True, 'data': [m.to_dict() for m in manuais]})


@manuais_bp.route('/api/manuais-polijuta', methods=['POST'])
def cadastrar_manual_polijuta():
    nome = (request.form.get('nome') or '').strip()
    descricao = (request.form.get('descricao') or '').strip()
    arquivo = request.files.get('arquivo')

    if not nome:
        return jsonify({'success': False, 'error': 'Nome é obrigatório.'}), 400
    if not arquivo or not arquivo.filename:
        return jsonify({'success': False, 'error': 'Arquivo é obrigatório.'}), 400

    manual_id = str(uuid.uuid4())
    pasta = _pasta_manuais()

    ext = Path(arquivo.filename).suffix
    nome_arquivo_disco = f"{manual_id}{ext}"
    caminho_arquivo = pasta / nome_arquivo_disco
    arquivo.save(str(caminho_arquivo))

    base = request.host_url.rstrip('/')
    url_arquivo = f"{base}/api/manuais-polijuta/{manual_id}/arquivo"

    qr_bytes = _gerar_qr(url_arquivo)
    nome_qr_disco = f"{manual_id}_qr.png"
    caminho_qr = pasta / nome_qr_disco
    caminho_qr.write_bytes(qr_bytes)

    manual = ManualManutencao(
        id=manual_id,
        setor='polijuta',
        nome=nome,
        descricao=descricao or None,
        arquivo_nome=arquivo.filename,
        arquivo_tipo=arquivo.mimetype or 'application/octet-stream',
        arquivo_caminho=str(caminho_arquivo),
        qr_caminho=str(caminho_qr),
        criado_em=agora(),
    )
    db.session.add(manual)
    db.session.commit()

    return jsonify({'success': True, 'id': manual_id}), 201


@manuais_bp.route('/api/manuais-polijuta/<manual_id>/arquivo')
def servir_arquivo_polijuta(manual_id):
    manual = ManualManutencao.query.get(manual_id)
    if not manual or not manual.arquivo_caminho:
        return jsonify({'error': 'Manual não encontrado.'}), 404
    if not os.path.exists(manual.arquivo_caminho):
        return jsonify({'error': 'Arquivo não encontrado no servidor.'}), 404
    return send_file(
        manual.arquivo_caminho,
        mimetype=manual.arquivo_tipo,
        as_attachment=False,
        download_name=manual.arquivo_nome,
    )


@manuais_bp.route('/api/manuais-polijuta/<manual_id>/qr')
def servir_qr_polijuta(manual_id):
    manual = ManualManutencao.query.get(manual_id)
    if not manual or not manual.qr_caminho:
        return jsonify({'error': 'QR não encontrado.'}), 404
    if not os.path.exists(manual.qr_caminho):
        return jsonify({'error': 'QR não encontrado no servidor.'}), 404
    return send_file(manual.qr_caminho, mimetype='image/png')


@manuais_bp.route('/api/manuais-polijuta/<manual_id>/download-qr')
def download_qr_polijuta(manual_id):
    manual = ManualManutencao.query.get(manual_id)
    if not manual:
        return jsonify({'error': 'Manual não encontrado.'}), 404
    if not manual.qr_caminho or not os.path.exists(manual.qr_caminho):
        return jsonify({'error': 'QR não encontrado no servidor.'}), 404
    nome_arquivo = manual.nome.replace(' ', '_') + '.png'
    return send_file(
        manual.qr_caminho,
        mimetype='image/png',
        as_attachment=True,
        download_name=nome_arquivo,
    )


@manuais_bp.route('/api/manuais-polijuta/<manual_id>', methods=['DELETE'])
def excluir_manual_polijuta(manual_id):
    manual = ManualManutencao.query.get(manual_id)
    if not manual:
        return jsonify({'success': False, 'error': 'Manual não encontrado.'}), 404

    for caminho in (manual.arquivo_caminho, manual.qr_caminho):
        if caminho and os.path.exists(caminho):
            try:
                os.remove(caminho)
            except OSError:
                pass

    db.session.delete(manual)
    db.session.commit()
    return jsonify({'success': True})
