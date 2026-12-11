from flask import Blueprint, request, jsonify
from app.models.user import db
from app.models.acabamento import MaquinaAcabamento, FuncionarioAcabamento, LancamentoAcabamento
from datetime import datetime, date
from sqlalchemy import and_, or_

acabamento_bp = Blueprint('acabamento', __name__)


@acabamento_bp.route('/acabamento/maquinas', methods=['GET'])
def listar_maquinas():
    """Lista todas as máquinas de acabamento ativas"""
    try:
        maquinas = MaquinaAcabamento.query.filter_by(ativo=True).order_by(MaquinaAcabamento.nome).all()
        return jsonify({
            'success': True,
            'data': [maquina.to_dict() for maquina in maquinas]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao listar máquinas: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/funcionarios', methods=['GET'])
def listar_funcionarios():
    """Lista todos os funcionários de acabamento ativos"""
    try:
        funcionarios = FuncionarioAcabamento.query.filter_by(ativo=True).order_by(
            FuncionarioAcabamento.nome_completo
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


@acabamento_bp.route('/acabamento/lancamentos', methods=['GET'])
def listar_lancamentos():
    """Lista lançamentos de acabamento com filtros opcionais"""
    try:
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        maquina_id = request.args.get('maquina_id')
        funcionario_id = request.args.get('funcionario_id')
        
        query = LancamentoAcabamento.query
        
        # Filtros
        if data_inicio:
            query = query.filter(LancamentoAcabamento.data_lancamento >= data_inicio)
        if data_fim:
            query = query.filter(LancamentoAcabamento.data_lancamento <= data_fim)
        if maquina_id:
            query = query.filter(LancamentoAcabamento.maquina_id == maquina_id)
        if funcionario_id:
            query = query.filter(LancamentoAcabamento.funcionario_id == funcionario_id)
        
        lancamentos = query.order_by(
            LancamentoAcabamento.data_lancamento.desc(),
            LancamentoAcabamento.hora_lancamento.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': [lancamento.to_dict() for lancamento in lancamentos]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao listar lançamentos: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/lancamentos', methods=['POST'])
def criar_lancamentos():
    """Cria novos lançamentos de produção em lote"""
    try:
        data = request.get_json()
        lancamentos_data = data.get('lancamentos', [])
        
        if not lancamentos_data:
            return jsonify({
                'success': False,
                'message': 'Nenhum lançamento fornecido'
            }), 400
        
        # Buscar funcionários em massa (evita N+1 query)
        funcionario_ids = [lanc['funcionario_id'] for lanc in lancamentos_data]
        funcionarios = FuncionarioAcabamento.query.filter(
            FuncionarioAcabamento.id.in_(funcionario_ids)
        ).all()
        funcionarios_dict = {f.id: f for f in funcionarios}
        
        lancamentos_criados = []
        
        for lanc_data in lancamentos_data:
            # Buscar funcionário do dicionário
            funcionario = funcionarios_dict.get(lanc_data['funcionario_id'])
            if not funcionario:
                continue
            
            # Criar lançamento
            lancamento = LancamentoAcabamento(
                maquina_id=lanc_data['maquina_id'],
                funcionario_id=lanc_data['funcionario_id'],
                funcionario_nome=funcionario.nome_completo,
                data_lancamento=datetime.strptime(lanc_data['data_lancamento'], '%Y-%m-%d').date(),
                hora_lancamento=datetime.strptime(lanc_data['hora_lancamento'], '%H:%M').time() if lanc_data.get('hora_lancamento') else None,
                turno=lanc_data['turno'],
                quantidade_produzida=lanc_data['quantidade_produzida'],
                unidade_medida=lanc_data['unidade_medida'],
                tipo_produto=lanc_data.get('tipo_tecido', ''),
                em_treinamento=lanc_data.get('em_treinamento', False),
                observacoes=lanc_data.get('observacoes', ''),
                usuario_id=None  # TODO: pegar do session/auth
            )
            
            db.session.add(lancamento)
            lancamentos_criados.append(lancamento)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{len(lancamentos_criados)} lançamento(s) criado(s) com sucesso',
            'data': [lanc.to_dict() for lanc in lancamentos_criados]
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao criar lançamentos: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/lancamentos/<int:id>', methods=['GET'])
def obter_lancamento(id):
    """Obtém um lançamento específico"""
    try:
        lancamento = LancamentoAcabamento.query.get_or_404(id)
        return jsonify({
            'success': True,
            'data': lancamento.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro ao obter lançamento: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/lancamentos/<int:id>', methods=['PUT'])
def atualizar_lancamento(id):
    """Atualiza um lançamento existente"""
    try:
        lancamento = LancamentoAcabamento.query.get_or_404(id)
        data = request.get_json()
        
        # Atualizar campos permitidos
        if 'funcionario_id' in data:
            funcionario = FuncionarioAcabamento.query.get(data['funcionario_id'])
            if funcionario:
                lancamento.funcionario_id = data['funcionario_id']
                lancamento.funcionario_nome = funcionario.nome_completo
        
        if 'quantidade_produzida' in data:
            lancamento.quantidade_produzida = data['quantidade_produzida']
        if 'unidade_medida' in data:
            lancamento.unidade_medida = data['unidade_medida']
        if 'tipo_produto' in data:
            lancamento.tipo_produto = data['tipo_produto']
        if 'em_treinamento' in data:
            lancamento.em_treinamento = data['em_treinamento']
        if 'observacoes' in data:
            lancamento.observacoes = data['observacoes']
        if 'turno' in data:
            lancamento.turno = data['turno']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Lançamento atualizado com sucesso',
            'data': lancamento.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar lançamento: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/lancamentos/<int:id>', methods=['DELETE'])
def excluir_lancamento(id):
    """Inativa um lançamento (soft delete)"""
    try:
        lancamento = LancamentoAcabamento.query.get_or_404(id)
        lancamento.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Lançamento excluído com sucesso'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao excluir lançamento: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/maquinas', methods=['POST'])
def criar_maquina():
    """Cria uma nova máquina de acabamento"""
    try:
        data = request.get_json()
        
        maquina = MaquinaAcabamento(
            codigo=data['codigo'],
            nome=data['nome'],
            tipo=data.get('tipo'),
            capacidade_hora=data.get('capacidade_hora'),
            meta_diaria=data.get('meta_diaria'),
            status=data.get('status', 'Operando'),
            observacoes=data.get('observacoes'),
            ativo=data.get('ativo', True)
        )
        
        db.session.add(maquina)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Máquina criada com sucesso',
            'data': maquina.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao criar máquina: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/funcionarios', methods=['POST'])
def criar_funcionario():
    """Cria um novo funcionário de acabamento"""
    try:
        data = request.get_json()
        
        funcionario = FuncionarioAcabamento(
            nome_completo=data['nome_completo'],
            email=data.get('email'),
            turno=data.get('turno'),
            funcao=data.get('funcao'),
            setor=data.get('setor', 'ACABAMENTO'),
            em_treinamento=data.get('em_treinamento', False),
            ativo=data.get('ativo', True)
        )
        
        db.session.add(funcionario)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Funcionário criado com sucesso',
            'data': funcionario.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao criar funcionário: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/maquinas/<int:id>', methods=['PUT'])
def atualizar_maquina(id):
    """Atualiza uma máquina existente"""
    try:
        maquina = MaquinaAcabamento.query.get_or_404(id)
        data = request.get_json()
        
        if 'codigo' in data:
            maquina.codigo = data['codigo']
        if 'nome' in data:
            maquina.nome = data['nome']
        if 'tipo' in data:
            maquina.tipo = data['tipo']
        if 'capacidade_hora' in data:
            maquina.capacidade_hora = data['capacidade_hora']
        if 'meta_diaria' in data:
            maquina.meta_diaria = data['meta_diaria']
        if 'status' in data:
            maquina.status = data['status']
        if 'observacoes' in data:
            maquina.observacoes = data['observacoes']
        if 'ativo' in data:
            maquina.ativo = data['ativo']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Máquina atualizada com sucesso',
            'data': maquina.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar máquina: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/maquinas/<int:id>', methods=['DELETE'])
def excluir_maquina(id):
    """Inativa uma máquina (soft delete)"""
    try:
        maquina = MaquinaAcabamento.query.get_or_404(id)
        maquina.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Máquina excluída com sucesso'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao excluir máquina: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/funcionarios/<int:id>', methods=['PUT'])
def atualizar_funcionario(id):
    """Atualiza um funcionário existente"""
    try:
        funcionario = FuncionarioAcabamento.query.get_or_404(id)
        data = request.get_json()
        
        if 'nome_completo' in data:
            funcionario.nome_completo = data['nome_completo']
        if 'email' in data:
            funcionario.email = data['email']
        if 'turno' in data:
            funcionario.turno = data['turno']
        if 'funcao' in data:
            funcionario.funcao = data['funcao']
        if 'setor' in data:
            funcionario.setor = data['setor']
        if 'em_treinamento' in data:
            funcionario.em_treinamento = data['em_treinamento']
        if 'ativo' in data:
            funcionario.ativo = data['ativo']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Funcionário atualizado com sucesso',
            'data': funcionario.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao atualizar funcionário: {str(e)}'
        }), 500


@acabamento_bp.route('/acabamento/funcionarios/<int:id>', methods=['DELETE'])
def excluir_funcionario(id):
    """Inativa um funcionário (soft delete)"""
    try:
        funcionario = FuncionarioAcabamento.query.get_or_404(id)
        funcionario.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Funcionário excluído com sucesso'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Erro ao excluir funcionário: {str(e)}'
        }), 500

