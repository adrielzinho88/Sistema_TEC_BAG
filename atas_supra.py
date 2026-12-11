from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from app.models.ata import AtaSupra
from app.models.user import db
from app.utils.timezone import agora, hoje

atas_supra_bp = Blueprint('atas_supra', __name__)

@atas_supra_bp.route('/api/atas-supra', methods=['GET'])
def listar_atas_supra():
    """Listar atas Supra com filtros"""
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
        query = AtaSupra.query.filter(AtaSupra.data >= data_inicio)
        
        # Filtrar por turno
        if turno:
            query = query.filter(AtaSupra.turno == turno)
        
        # Filtrar por busca
        if busca:
            search_pattern = f'%{busca}%'
            query = query.filter(
                db.or_(
                    AtaSupra.assistente.ilike(search_pattern),
                    AtaSupra.tecelagem.ilike(search_pattern),
                    AtaSupra.extrusao_pe.ilike(search_pattern),
                    AtaSupra.extrusao_pp.ilike(search_pattern),
                    AtaSupra.corte_solda.ilike(search_pattern),
                    AtaSupra.corte_acessorios.ilike(search_pattern),
                    AtaSupra.carimbadeira.ilike(search_pattern),
                    AtaSupra.acabamento.ilike(search_pattern),
                    AtaSupra.responsavel_producao_1.ilike(search_pattern)
                )
            )
        
        # Ordenar por data decrescente
        query = query.order_by(AtaSupra.data.desc(), AtaSupra.turno.desc())
        
        atas = query.all()
        
        return jsonify({
            'success': True,
            'data': [ata.to_dict() for ata in atas]
        })
        
    except Exception as e:
        print(f"Erro ao listar atas Supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_supra_bp.route('/api/atas-supra/<int:id>', methods=['GET'])
def obter_ata_supra(id):
    """Obter uma ata Supra específica"""
    try:
        ata = AtaSupra.query.get(id)
        
        if not ata:
            return jsonify({'success': False, 'error': 'Ata não encontrada'}), 404
        
        return jsonify({
            'success': True,
            'data': ata.to_dict()
        })
        
    except Exception as e:
        print(f"Erro ao obter ata Supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_supra_bp.route('/api/atas-supra', methods=['POST'])
def criar_ata_supra():
    """Criar uma nova ata Supra"""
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
        ata = AtaSupra(
            data=data_ata,
            turno=dados['turno'],
            assistente=dados['assistente'],
            tecelagem=dados.get('tecelagem', ''),
            extrusao_pe=dados.get('extrusao_pe', ''),
            extrusao_pp=dados.get('extrusao_pp', ''),
            corte_solda=dados.get('corte_solda', ''),
            corte_acessorios=dados.get('corte_acessorios', ''),
            carimbadeira=dados.get('carimbadeira', ''),
            acabamento=dados.get('acabamento', ''),
            bpf=dados.get('bpf', ''),
            responsavel_producao_1=dados.get('responsavel_producao_1', ''),
            responsavel_producao_2=dados.get('responsavel_producao_2', ''),
            gerente_producao=dados.get('gerente_producao', ''),
            responsavel_qualidade=dados.get('responsavel_qualidade', ''),
            assinatura_tecelagem=dados.get('assinatura_tecelagem') or None,
            assinatura_extrusao_pe=dados.get('assinatura_extrusao_pe') or None,
            assinatura_extrusao_pp=dados.get('assinatura_extrusao_pp') or None,
            assinatura_corte_solda=dados.get('assinatura_corte_solda') or None,
            assinatura_corte_acessorios=dados.get('assinatura_corte_acessorios') or None,
            assinatura_carimbadeira=dados.get('assinatura_carimbadeira') or None,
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
        print(f"Erro ao criar ata Supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_supra_bp.route('/api/atas-supra/<int:id>', methods=['PUT'])
def atualizar_ata_supra(id):
    """Atualizar uma ata Supra existente"""
    try:
        ata = AtaSupra.query.get(id)
        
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
        if 'extrusao_pe' in dados:
            ata.extrusao_pe = dados['extrusao_pe']
        if 'extrusao_pp' in dados:
            ata.extrusao_pp = dados['extrusao_pp']
        if 'corte_solda' in dados:
            ata.corte_solda = dados['corte_solda']
        if 'corte_acessorios' in dados:
            ata.corte_acessorios = dados['corte_acessorios']
        if 'carimbadeira' in dados:
            ata.carimbadeira = dados['carimbadeira']
        if 'acabamento' in dados:
            ata.acabamento = dados['acabamento']
        if 'bpf' in dados:
            ata.bpf = dados['bpf']
        if 'responsavel_producao_1' in dados:
            ata.responsavel_producao_1 = dados['responsavel_producao_1']
        if 'responsavel_producao_2' in dados:
            ata.responsavel_producao_2 = dados['responsavel_producao_2']
        if 'gerente_producao' in dados:
            ata.gerente_producao = dados['gerente_producao']
        if 'responsavel_qualidade' in dados:
            ata.responsavel_qualidade = dados['responsavel_qualidade']
        if 'assinatura_tecelagem' in dados:
            ata.assinatura_tecelagem = dados['assinatura_tecelagem'] or None
        if 'assinatura_extrusao_pe' in dados:
            ata.assinatura_extrusao_pe = dados['assinatura_extrusao_pe'] or None
        if 'assinatura_extrusao_pp' in dados:
            ata.assinatura_extrusao_pp = dados['assinatura_extrusao_pp'] or None
        if 'assinatura_corte_solda' in dados:
            ata.assinatura_corte_solda = dados['assinatura_corte_solda'] or None
        if 'assinatura_corte_acessorios' in dados:
            ata.assinatura_corte_acessorios = dados['assinatura_corte_acessorios'] or None
        if 'assinatura_carimbadeira' in dados:
            ata.assinatura_carimbadeira = dados['assinatura_carimbadeira'] or None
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
        print(f"Erro ao atualizar ata Supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@atas_supra_bp.route('/api/atas-supra/<int:id>', methods=['DELETE'])
def excluir_ata_supra(id):
    """Excluir uma ata Supra"""
    try:
        ata = AtaSupra.query.get(id)
        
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
        print(f"Erro ao excluir ata Supra: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
