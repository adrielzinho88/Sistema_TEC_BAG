from flask import Blueprint, request, jsonify
from app.models.user import db
from app.models.celula_corte import LancamentoCelulaCorte, FuncionarioRafibag
from app.models.Tecelagem import MaquinaRafibag
from datetime import datetime, date, time
from sqlalchemy import and_, func

celula_corte_bp = Blueprint('celula_corte', __name__)


# Horários fixos para lançamentos hora a hora
HORARIOS_LANCAMENTO = [
    ('08:00', '09:00'),
    ('09:00', '10:00'),
    ('10:00', '11:00'),
    ('11:00', '12:00'),
    ('12:00', '13:00'),
    ('13:00', '14:00'),
    ('14:00', '15:00'),
    ('15:00', '16:00'),
    ('16:00', '17:00'),
    ('17:00', '17:48'),
]

# Máquinas fixas da célula de corte (fallback se não houver cadastradas)
MAQUINAS_CELULA_CORTE = [
    'MAQ FLAP',
    'MAQ 04',
    'MAQ 02',
    'CORPO'
]


def obter_maquinas_ativas():
    """
    Retorna lista de códigos das máquinas ativas cadastradas em Recursos > Máquinas Rafibag
    que pertencem ao setor 'Célula de Corte'.
    Se não houver máquinas cadastradas, retorna lista padrão como fallback.
    """
    try:
        # Busca todas as máquinas ativas da célula de corte, 
        # independente do status (Operando/Parada)
        maquinas_cadastradas = MaquinaRafibag.query.filter_by(
            ativo=True,
            setor='Célula de Corte'
        ).order_by(MaquinaRafibag.codigo).all()
        
        if maquinas_cadastradas:
            return [maq.codigo for maq in maquinas_cadastradas]
        else:
            return MAQUINAS_CELULA_CORTE
    except:
        return MAQUINAS_CELULA_CORTE


@celula_corte_bp.route('/celula-corte/funcionarios', methods=['GET'])
def listar_funcionarios():
    """Lista todos os funcionários ativos da célula de corte"""
    try:
        funcionarios = FuncionarioRafibag.query.filter_by(ativo=True).order_by(
            FuncionarioRafibag.nome_completo
        ).all()
        return jsonify({
            'success': True,
            'data': [funcionario.to_dict() for funcionario in funcionarios]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao listar funcionários: {str(e)}'
        }), 500


@celula_corte_bp.route('/celula-corte/lancamentos', methods=['GET'])
def listar_lancamentos():
    """Lista lançamentos com filtros opcionais"""
    try:
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        funcionario_id = request.args.get('funcionario_id')
        turno = request.args.get('turno')
        
        query = LancamentoCelulaCorte.query.filter_by(ativo=True)
        
        if data_inicio:
            query = query.filter(LancamentoCelulaCorte.data_lancamento >= data_inicio)
        if data_fim:
            query = query.filter(LancamentoCelulaCorte.data_lancamento <= data_fim)
        if funcionario_id:
            query = query.filter(LancamentoCelulaCorte.funcionario_id == funcionario_id)
        if turno:
            query = query.filter(LancamentoCelulaCorte.turno == turno)
        
        lancamentos = query.order_by(
            LancamentoCelulaCorte.data_lancamento.desc(),
            LancamentoCelulaCorte.hora_inicio.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': [lanc.to_dict() for lanc in lancamentos]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao listar lançamentos: {str(e)}'
        }), 500


@celula_corte_bp.route('/celula-corte/lancamentos', methods=['POST'])
def criar_lancamento():
    """Criar novo lançamento de produção"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('data_lancamento'):
            return jsonify({'success': False, 'error': 'Data do lançamento é obrigatória'}), 400
        if not data.get('hora_inicio'):
            return jsonify({'success': False, 'error': 'Hora de início é obrigatória'}), 400
        if not data.get('hora_fim'):
            return jsonify({'success': False, 'error': 'Hora de fim é obrigatória'}), 400
        if not data.get('funcionario_nome'):
            return jsonify({'success': False, 'error': 'Nome do funcionário é obrigatório'}), 400
        
        # Converter strings para objetos datetime
        data_lancamento = datetime.strptime(data['data_lancamento'], '%Y-%m-%d').date()
        hora_inicio = datetime.strptime(data['hora_inicio'], '%H:%M').time()
        hora_fim = datetime.strptime(data['hora_fim'], '%H:%M').time()
        
        # Verificar se já existe lançamento para essa máquina nesse horário
        lancamento_existente = LancamentoCelulaCorte.query.filter(
            and_(
                LancamentoCelulaCorte.data_lancamento == data_lancamento,
                LancamentoCelulaCorte.hora_inicio == hora_inicio,
                LancamentoCelulaCorte.maquina == data.get('maquina', ''),
                LancamentoCelulaCorte.ativo == True
            )
        ).first()
        
        if lancamento_existente:
            return jsonify({
                'success': False,
                'error': 'Já existe um lançamento para esta máquina neste horário'
            }), 400
        
        # Criar novo lançamento
        lancamento = LancamentoCelulaCorte(
            data_lancamento=data_lancamento,
            hora_inicio=hora_inicio,
            hora_fim=hora_fim,
            turno=data.get('turno', 'Turno A'),
            maquina=data.get('maquina', 'MAQ 01'),
            funcionario_id=data.get('funcionario_id'),
            funcionario_nome=data['funcionario_nome'],
            funcionario2_id=data.get('funcionario2_id'),
            funcionario2_nome=data.get('funcionario2_nome'),
            funcionario3_id=data.get('funcionario3_id'),
            funcionario3_nome=data.get('funcionario3_nome'),
            quantidade_produzida=data.get('quantidade_produzida', 0),
            unidade_medida=data.get('unidade_medida', 'unidades'),
            tipo_produto=data.get('tipo_produto'),
            lote=data.get('lote'),
            observacoes=data.get('observacoes'),
            usuario_registro=data.get('usuario_registro', 'Sistema')
        )
        
        db.session.add(lancamento)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Lançamento criado com sucesso',
            'data': lancamento.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@celula_corte_bp.route('/celula-corte/lancamentos/<int:id>', methods=['PUT'])
def atualizar_lancamento(id):
    """Atualizar lançamento existente"""
    try:
        lancamento = LancamentoCelulaCorte.query.get(id)
        if not lancamento:
            return jsonify({'success': False, 'error': 'Lançamento não encontrado'}), 404
        
        data = request.get_json()
        
        # Atualizar campos
        if 'quantidade_produzida' in data:
            lancamento.quantidade_produzida = data['quantidade_produzida']
        if 'tipo_produto' in data:
            lancamento.tipo_produto = data['tipo_produto']
        if 'lote' in data:
            lancamento.lote = data['lote']
        if 'observacoes' in data:
            lancamento.observacoes = data['observacoes']
        if 'turno' in data:
            lancamento.turno = data['turno']
        if 'maquina' in data:
            lancamento.maquina = data['maquina']
        if 'funcionario_nome' in data:
            lancamento.funcionario_nome = data['funcionario_nome']
        if 'funcionario_id' in data:
            lancamento.funcionario_id = data['funcionario_id']
        if 'funcionario2_nome' in data:
            lancamento.funcionario2_nome = data['funcionario2_nome']
        if 'funcionario2_id' in data:
            lancamento.funcionario2_id = data['funcionario2_id']
        if 'funcionario3_nome' in data:
            lancamento.funcionario3_nome = data['funcionario3_nome']
        if 'funcionario3_id' in data:
            lancamento.funcionario3_id = data['funcionario3_id']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Lançamento atualizado com sucesso',
            'data': lancamento.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@celula_corte_bp.route('/celula-corte/lancamentos/<int:id>', methods=['DELETE'])
def deletar_lancamento(id):
    """Inativar lançamento (soft delete)"""
    try:
        lancamento = LancamentoCelulaCorte.query.get(id)
        if not lancamento:
            return jsonify({'success': False, 'error': 'Lançamento não encontrado'}), 404
        
        lancamento.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Lançamento deletado com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@celula_corte_bp.route('/celula-corte/horarios', methods=['GET'])
def listar_horarios():
    """Retorna os horários disponíveis para lançamento"""
    return jsonify({
        'success': True,
        'data': [
            {'hora_inicio': h[0], 'hora_fim': h[1]}
            for h in HORARIOS_LANCAMENTO
        ]
    })


@celula_corte_bp.route('/celula-corte/relatorio', methods=['GET'])
def gerar_relatorio():
    """Gerar relatório de produção"""
    try:
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        if not data_inicio or not data_fim:
            return jsonify({'success': False, 'error': 'Datas de início e fim são obrigatórias'}), 400
        
        query = LancamentoCelulaCorte.query.filter(
            and_(
                LancamentoCelulaCorte.data_lancamento >= data_inicio,
                LancamentoCelulaCorte.data_lancamento <= data_fim
            )
        )
        
        lancamentos = query.all()
        
        # Calcular totais
        total_quantidade = sum(float(l.quantidade_produzida or 0) for l in lancamentos)
        total_horas = len(lancamentos)
        
        # Agrupar por funcionário
        por_funcionario = {}
        for lanc in lancamentos:
            nome = lanc.funcionario_nome
            if nome not in por_funcionario:
                por_funcionario[nome] = {
                    'nome': nome,
                    'quantidade_total': 0,
                    'horas_trabalhadas': 0
                }
            por_funcionario[nome]['quantidade_total'] += float(lanc.quantidade_produzida or 0)
            por_funcionario[nome]['horas_trabalhadas'] += 1
        
        return jsonify({
            'success': True,
            'data': {
                'total_quantidade': total_quantidade,
                'total_horas': total_horas,
                'por_funcionario': list(por_funcionario.values()),
                'lancamentos': [l.to_dict() for l in lancamentos]
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@celula_corte_bp.route('/celula-corte/maquinas', methods=['GET'])
def listar_maquinas():
    """Retorna lista de máquinas cadastradas em Recursos > Máquinas Rafibag"""
    try:
        lista_maquinas = obter_maquinas_ativas()
        
        return jsonify({
            'success': True,
            'data': lista_maquinas
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@celula_corte_bp.route('/celula-corte/grade', methods=['GET'])
def obter_grade():
    """Retorna dados em formato de grade (matriz horário x máquina)"""
    try:
        data_lancamento = request.args.get('data')
        turno = request.args.get('turno')
        
        if not data_lancamento:
            return jsonify({'success': False, 'error': 'Data é obrigatória'}), 400
        
        # Buscar lançamentos do dia (apenas ativos)
        query = LancamentoCelulaCorte.query.filter(
            LancamentoCelulaCorte.data_lancamento == data_lancamento,
            LancamentoCelulaCorte.ativo == True
        )
        
        if turno:
            query = query.filter(LancamentoCelulaCorte.turno == turno)
        
        lancamentos = query.all()
        
        # Organizar em estrutura de grade
        grade = {}
        # Começar com máquinas cadastradas ativas
        maquinas_set = set(obter_maquinas_ativas())
        totais_por_maquina = {}
        
        for lanc in lancamentos:
            horario_key = f"{lanc.hora_inicio.strftime('%H:%M')} - {lanc.hora_fim.strftime('%H:%M')}"
            if horario_key not in grade:
                grade[horario_key] = {}
            
            maquinas_set.add(lanc.maquina)  # Adicionar máquinas extras se houver
            grade[horario_key][lanc.maquina] = {
                'id': lanc.id,
                'quantidade': float(lanc.quantidade_produzida or 0),
                'funcionario_nome': lanc.funcionario_nome,
                'funcionario_id': lanc.funcionario_id,
                'observacoes': lanc.observacoes,
                'tipo_produto': lanc.tipo_produto,
                'lote': lanc.lote
            }
            
            # Calcular totais
            if lanc.maquina not in totais_por_maquina:
                totais_por_maquina[lanc.maquina] = 0
            totais_por_maquina[lanc.maquina] += float(lanc.quantidade_produzida or 0)
        
        # Ordenar máquinas (padrão + extras em ordem alfabética)
        maquinas_ordenadas = sorted(list(maquinas_set))
        
        return jsonify({
            'success': True,
            'data': {
                'horarios': HORARIOS_LANCAMENTO,
                'maquinas': maquinas_ordenadas,
                'grade': grade,
                'totais':totais_por_maquina
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
