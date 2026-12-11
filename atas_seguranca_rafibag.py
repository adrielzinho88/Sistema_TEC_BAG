from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from sqlalchemy import text
from app.models.ata import AtaSegurancaRafibag
from app.models.user import db
from app.utils.timezone import agora

atas_seguranca_rafibag_bp = Blueprint('atas_seguranca_rafibag', __name__)


def _garantir_tabela():
    try:
        db.session.execute(text("""
            CREATE TABLE IF NOT EXISTS atas_seguranca_rafibag (
                id SERIAL PRIMARY KEY,
                data DATE NOT NULL,
                turno VARCHAR(1) NOT NULL,
                responsavel VARCHAR(100) NOT NULL,
                extrusao TEXT,
                tecelagem_leve TEXT,
                tecelagem_bag TEXT,
                impressao TEXT,
                acabamento TEXT,
                expedicao TEXT,
                assinatura_extrusao TEXT,
                assinatura_tecelagem_leve TEXT,
                assinatura_tecelagem_bag TEXT,
                assinatura_impressao TEXT,
                assinatura_acabamento TEXT,
                assinatura_expedicao TEXT,
                criado_em TIMESTAMP,
                atualizado_em TIMESTAMP
            )
        """))
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"[DB] Aviso ao garantir tabela atas_seguranca_rafibag: {e}")


@atas_seguranca_rafibag_bp.route('/api/atas-seguranca-rafibag', methods=['GET'])
def listar_atas_seguranca_rafibag():
    _garantir_tabela()
    try:
        periodo = request.args.get('periodo', 'mes')
        turno = request.args.get('turno', '')
        busca = request.args.get('busca', '')

        hoje = agora().date()

        if periodo == 'hoje':
            data_inicio = hoje
        elif periodo == 'semana':
            data_inicio = hoje - timedelta(days=hoje.weekday())
        elif periodo == 'mes':
            data_inicio = hoje.replace(day=1)
        elif periodo == 'trimestre':
            mes_inicio = ((hoje.month - 1) // 3) * 3 + 1
            data_inicio = hoje.replace(month=mes_inicio, day=1)
        elif periodo == 'semestre':
            mes_inicio = 1 if hoje.month <= 6 else 7
            data_inicio = hoje.replace(month=mes_inicio, day=1)
        elif periodo == 'ano':
            data_inicio = hoje.replace(month=1, day=1)
        else:
            data_inicio = datetime(2000, 1, 1).date()

        query = AtaSegurancaRafibag.query.filter(AtaSegurancaRafibag.data >= data_inicio)

        if turno:
            query = query.filter(AtaSegurancaRafibag.turno == turno)

        if busca:
            p = f'%{busca}%'
            query = query.filter(
                db.or_(
                    AtaSegurancaRafibag.responsavel.ilike(p),
                    AtaSegurancaRafibag.extrusao.ilike(p),
                    AtaSegurancaRafibag.tecelagem_leve.ilike(p),
                    AtaSegurancaRafibag.tecelagem_bag.ilike(p),
                    AtaSegurancaRafibag.impressao.ilike(p),
                    AtaSegurancaRafibag.acabamento.ilike(p),
                    AtaSegurancaRafibag.expedicao.ilike(p),
                )
            )

        query = query.order_by(AtaSegurancaRafibag.data.desc(), AtaSegurancaRafibag.turno.desc())
        atas = query.all()

        return jsonify({'success': True, 'data': [a.to_dict() for a in atas]})

    except Exception as e:
        print(f"Erro ao listar atas de segurança (Rafibag): {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_seguranca_rafibag_bp.route('/api/atas-seguranca-rafibag/<int:id>', methods=['GET'])
def obter_ata_seguranca_rafibag(id):
    try:
        ata = AtaSegurancaRafibag.query.get(id)
        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404
        return jsonify({'success': True, 'data': ata.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_seguranca_rafibag_bp.route('/api/atas-seguranca-rafibag', methods=['POST'])
def criar_ata_seguranca_rafibag():
    try:
        dados = request.get_json()

        for campo in ['data', 'turno', 'responsavel']:
            if not dados.get(campo):
                return jsonify({'success': False, 'error': f'Campo {campo} é obrigatório'}), 400

        ata = AtaSegurancaRafibag(
            data=datetime.strptime(dados['data'], '%Y-%m-%d').date(),
            turno=dados['turno'],
            responsavel=dados['responsavel'],
            extrusao=dados.get('extrusao', ''),
            tecelagem_leve=dados.get('tecelagem_leve', ''),
            tecelagem_bag=dados.get('tecelagem_bag', ''),
            impressao=dados.get('impressao', ''),
            acabamento=dados.get('acabamento', ''),
            expedicao=dados.get('expedicao', ''),
            assinatura_extrusao=dados.get('assinatura_extrusao') or None,
            assinatura_tecelagem_leve=dados.get('assinatura_tecelagem_leve') or None,
            assinatura_tecelagem_bag=dados.get('assinatura_tecelagem_bag') or None,
            assinatura_impressao=dados.get('assinatura_impressao') or None,
            assinatura_acabamento=dados.get('assinatura_acabamento') or None,
            assinatura_expedicao=dados.get('assinatura_expedicao') or None,
            criado_em=agora(),
            atualizado_em=agora(),
        )

        db.session.add(ata)
        db.session.commit()

        return jsonify({'success': True, 'data': ata.to_dict(), 'message': 'Ata criada com sucesso'}), 201

    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar ata de segurança (Rafibag): {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_seguranca_rafibag_bp.route('/api/atas-seguranca-rafibag/<int:id>', methods=['PUT'])
def atualizar_ata_seguranca_rafibag(id):
    try:
        ata = AtaSegurancaRafibag.query.get(id)
        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404

        dados = request.get_json()

        campos = ['data', 'turno', 'responsavel', 'extrusao', 'tecelagem_leve', 'tecelagem_bag',
                  'impressao', 'acabamento', 'expedicao']
        assinaturas = ['assinatura_extrusao', 'assinatura_tecelagem_leve', 'assinatura_tecelagem_bag',
                       'assinatura_impressao', 'assinatura_acabamento', 'assinatura_expedicao']

        for campo in campos:
            if campo in dados:
                if campo == 'data':
                    setattr(ata, campo, datetime.strptime(dados[campo], '%Y-%m-%d').date())
                else:
                    setattr(ata, campo, dados[campo])

        for campo in assinaturas:
            if campo in dados:
                setattr(ata, campo, dados[campo] or None)

        ata.atualizado_em = agora()
        db.session.commit()

        return jsonify({'success': True, 'data': ata.to_dict(), 'message': 'Ata atualizada com sucesso'})

    except Exception as e:
        db.session.rollback()
        print(f"Erro ao atualizar ata de segurança (Rafibag): {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_seguranca_rafibag_bp.route('/api/atas-seguranca-rafibag/<int:id>', methods=['DELETE'])
def excluir_ata_seguranca_rafibag(id):
    try:
        ata = AtaSegurancaRafibag.query.get(id)
        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404

        db.session.delete(ata)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Ata excluída com sucesso'})

    except Exception as e:
        db.session.rollback()
        print(f"Erro ao excluir ata de segurança (Rafibag): {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
