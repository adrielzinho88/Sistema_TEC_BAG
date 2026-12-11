from flask import Blueprint, request, jsonify, render_template
from datetime import datetime, timedelta
from app.models.extrusao import MaterialExtrusao, MaquinaExtrusao, ControleConsumoExtrusao, ResiduoExtrusao, ManutencaoBobinadeira, BloqueioFaltaPecas
from app.models.user import db
from app.utils.timezone import agora, hoje
from sqlalchemy import func, desc, and_

extrusao_bp = Blueprint('extrusao', __name__)


# ====================== PÁGINA PRINCIPAL ======================
@extrusao_bp.route('/producao-extrusao', methods=['GET'])
def producao_extrusao():
    """Página de controle de consumo por máquina"""
    return render_template('controle_consumo_extrusao.html', page_title='Controle de Consumo')


@extrusao_bp.route('/conversor-extrusao', methods=['GET'])
def conversor_extrusao():
    """Página de conversor de consumo de materiais"""
    return render_template('conversor_extrusao.html', page_title='Conversor de Consumo')


@extrusao_bp.route('/graficos-extrusao', methods=['GET'])
def graficos_extrusao():
    """Página de gráficos e indicadores de extrusão"""
    return render_template('graficos_extrusao.html', page_title='Gráficos Extrusão')

@extrusao_bp.route('/api/extrusao/residuo', methods=['GET'])
def residuo_extrusao():
    """Pagina para lançamento de residuos de extrusão"""
    return render_template('residuo_extrusao.html', page_title='Lançamento de Resíduo')


@extrusao_bp.route('/manutencao-extrusao', methods=['GET'])
def manutencao_extrusao():
    """Página de manutenção / chamados bobinadeiras extrusão"""
    return render_template('manutencao_extrusao.html', page_title='Manutenção Extrusão')


@extrusao_bp.route('/historico-bobinadeiras-extrusao', methods=['GET'])
def historico_bobinadeiras_extrusao():
    """Histórico de paradas das bobinadeiras de extrusão"""
    return render_template(
        'historico_bobinadeiras_extrusao.html',
        page_title='Histórico de Paradas — Bobinadeiras Extrusão'
    )


# ====================== API MANUTENÇÃO BOBINADEIRAS ======================

@extrusao_bp.route('/api/manutencao-extrusao/registrar', methods=['POST'])
def manutencao_registrar():
    """Cria um novo registro de parada ou problema de bobinadeira.
    - 'parada'  : enviado pelo frontend após 10 segundos contínuos parada.
    - 'problema': enviado pelo frontend após 10 segundos contínuos com problema.
    """
    try:
        data = request.get_json(force=True)
        numero_maquina  = data.get('numero_maquina')
        lado            = data.get('lado')
        posicao         = data.get('posicao')
        codigo          = data.get('codigo')
        tipo_ocorrencia = data.get('tipo_ocorrencia')
        inicio_str      = data.get('inicio')

        if not all([numero_maquina, lado, posicao, codigo, tipo_ocorrencia, inicio_str]):
            return jsonify({'success': False, 'error': 'Campos obrigatórios ausentes'}), 400

        if tipo_ocorrencia not in ('parada', 'problema'):
            return jsonify({'success': False, 'error': 'tipo_ocorrencia inválido'}), 400

        inicio = datetime.fromisoformat(inicio_str.replace('Z', '').split('.')[0])

        # Impede duplicata: se já existe registro em aberto para essa bobinadeira, retorna o existente
        existente = ManutencaoBobinadeira.query.filter_by(
            numero_maquina=int(numero_maquina),
            lado=lado,
            posicao=int(posicao),
            fim=None,
        ).first()
        if existente:
            return jsonify({'success': True, 'id': existente.id}), 200

        reg = ManutencaoBobinadeira(
            numero_maquina  = int(numero_maquina),
            lado            = lado,
            posicao         = int(posicao),
            codigo          = codigo,
            tipo_ocorrencia = tipo_ocorrencia,
            inicio          = inicio,
        )
        db.session.add(reg)
        db.session.commit()
        return jsonify({'success': True, 'id': reg.id}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/manutencao-extrusao/finalizar/<int:registro_id>', methods=['POST'])
def manutencao_finalizar(registro_id):
    """Registra o fim de uma ocorrência e calcula a duração."""
    try:
        data    = request.get_json(force=True)
        fim_str = data.get('fim')

        reg = ManutencaoBobinadeira.query.get(registro_id)
        if not reg:
            return jsonify({'success': False, 'error': 'Registro não encontrado'}), 404

        responsavel = data.get('responsavel', '').strip()
        if not responsavel:
            return jsonify({'success': False, 'error': 'Responsável é obrigatório'}), 400

        fim = datetime.fromisoformat(fim_str.replace('Z', '').split('.')[0]) if fim_str else agora()

        reg.fim         = fim
        reg.responsavel = responsavel
        reg.duracao_minutos = round((fim - reg.inicio).total_seconds() / 60, 2)
        db.session.commit()
        return jsonify({'success': True, 'duracao_minutos': float(reg.duracao_minutos)})

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/manutencao-extrusao/excluir/<int:registro_id>', methods=['DELETE'])
def manutencao_excluir(registro_id):
    """Exclui um registro de bobinadeira (apenas registros ainda em aberto)."""
    try:
        reg = ManutencaoBobinadeira.query.get(registro_id)
        if not reg:
            return jsonify({'success': False, 'error': 'Registro não encontrado'}), 404
        if reg.fim is not None:
            return jsonify({'success': False, 'error': 'Não é possível excluir um registro já finalizado'}), 400
        db.session.delete(reg)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/manutencao-extrusao/historico', methods=['GET'])
def manutencao_historico():
    """Lista ocorrências com filtros opcionais."""
    try:
        numero_maquina  = request.args.get('numero_maquina', type=int)
        lado            = request.args.get('lado')
        tipo_ocorrencia = request.args.get('tipo_ocorrencia')
        data_inicio     = request.args.get('data_inicio')
        data_fim        = request.args.get('data_fim')
        em_curso        = request.args.get('em_curso')   # 'true' → fim IS NULL
        limit           = request.args.get('limit', 200, type=int)

        q = ManutencaoBobinadeira.query
        if numero_maquina:
            q = q.filter_by(numero_maquina=numero_maquina)
        if lado:
            q = q.filter_by(lado=lado)
        if tipo_ocorrencia:
            q = q.filter_by(tipo_ocorrencia=tipo_ocorrencia)
        if em_curso == 'true':
            q = q.filter(ManutencaoBobinadeira.fim == None)
        if data_inicio:
            q = q.filter(ManutencaoBobinadeira.inicio >= datetime.fromisoformat(data_inicio))
        if data_fim:
            fim_dia = datetime.fromisoformat(data_fim).replace(hour=23, minute=59, second=59)
            q = q.filter(ManutencaoBobinadeira.inicio <= fim_dia)

        registros = q.order_by(desc(ManutencaoBobinadeira.inicio)).limit(limit).all()
        return jsonify({'success': True, 'data': [r.to_dict() for r in registros], 'total': len(registros)})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ====================== API RESÍDUO EXTRUSÃO ======================

@extrusao_bp.route('/api/extrusao/residuos', methods=['GET'])
def listar_residuos():
    """Listar lançamentos de resíduo com filtros opcionais"""
    try:
        maquina_id = request.args.get('maquina_id', type=int)
        turno = request.args.get('turno')
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        tipo_residuo = request.args.get('tipo_residuo')
        limit = request.args.get('limit', 100, type=int)

        query = ResiduoExtrusao.query.filter_by(ativo=True)

        if maquina_id:
            query = query.filter(ResiduoExtrusao.maquina_id == maquina_id)
        if turno:
            query = query.filter(ResiduoExtrusao.turno == turno)
        if tipo_residuo:
            query = query.filter(ResiduoExtrusao.tipo_residuo == tipo_residuo)
        if data_inicio:
            query = query.filter(ResiduoExtrusao.data >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        if data_fim:
            query = query.filter(ResiduoExtrusao.data <= datetime.strptime(data_fim, '%Y-%m-%d').date())

        registros = query.order_by(ResiduoExtrusao.data.desc(), ResiduoExtrusao.criado_em.desc()).limit(limit).all()

        return jsonify({'success': True, 'data': [r.to_dict() for r in registros], 'total': len(registros)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/residuos', methods=['POST'])
def criar_residuo():
    """Criar novo lançamento de resíduo"""
    try:
        data = request.get_json()

        if not data.get('maquina_id'):
            return jsonify({'success': False, 'error': 'Máquina é obrigatória'}), 400
        if not data.get('data'):
            return jsonify({'success': False, 'error': 'Data é obrigatória'}), 400
        if not data.get('turno'):
            return jsonify({'success': False, 'error': 'Turno é obrigatório'}), 400
        if not data.get('tipo_residuo'):
            return jsonify({'success': False, 'error': 'Tipo de resíduo é obrigatório'}), 400
        if not data.get('peso') or float(data['peso']) <= 0:
            return jsonify({'success': False, 'error': 'Peso deve ser maior que zero'}), 400

        maquina = MaquinaExtrusao.query.get(data['maquina_id'])
        if not maquina:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404

        residuo = ResiduoExtrusao(
            maquina_id=int(data['maquina_id']),
            data=datetime.strptime(data['data'], '%Y-%m-%d').date(),
            turno=data['turno'],
            tipo_residuo=data['tipo_residuo'],
            peso=float(data['peso']),
            observacoes=data.get('observacoes', '')
        )

        db.session.add(residuo)
        db.session.commit()

        return jsonify({'success': True, 'data': residuo.to_dict(), 'message': 'Resíduo lançado com sucesso!'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/residuos/batch', methods=['POST'])
def criar_residuos_batch():
    """Criar múltiplos lançamentos de resíduo em uma única requisição"""
    try:
        data = request.get_json()

        if not data.get('data'):
            return jsonify({'success': False, 'error': 'Data é obrigatória'}), 400
        if not data.get('turno'):
            return jsonify({'success': False, 'error': 'Turno é obrigatório'}), 400

        itens = data.get('itens', [])
        if not itens:
            return jsonify({'success': False, 'error': 'Informe ao menos um tipo de resíduo'}), 400

        # Validar itens antes de criar registros
        itens_validados = []
        for item in itens:
            if not item.get('tipo_residuo'):
                return jsonify({'success': False, 'error': 'Tipo de resíduo é obrigatório em todos os itens'}), 400
            try:
                peso_val = float(item.get('peso', 0))
            except (TypeError, ValueError):
                return jsonify({'success': False, 'error': 'Peso inválido em um dos itens'}), 400
            if peso_val <= 0:
                return jsonify({'success': False, 'error': 'Peso deve ser maior que zero em todos os itens'}), 400
            itens_validados.append({'tipo_residuo': item['tipo_residuo'], 'peso': peso_val})

        data_lancamento = datetime.strptime(data['data'], '%Y-%m-%d').date()
        criados = []
        for item in itens_validados:
            residuo = ResiduoExtrusao(
                maquina_id=None,
                data=data_lancamento,
                turno=data['turno'],
                tipo_residuo=item['tipo_residuo'],
                peso=item['peso'],
                observacoes=data.get('observacoes', '')
            )
            db.session.add(residuo)
            criados.append(residuo)

        db.session.commit()

        return jsonify({
            'success': True,
            'data': [r.to_dict() for r in criados],
            'message': f'{len(criados)} lançamento(s) salvo(s) com sucesso!'
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/residuos/<int:residuo_id>', methods=['DELETE'])
def excluir_residuo(residuo_id):
    """Excluir (desativar) lançamento de resíduo"""
    try:
        residuo = ResiduoExtrusao.query.get_or_404(residuo_id)
        residuo.ativo = False
        db.session.commit()
        return jsonify({'success': True, 'message': 'Lançamento excluído com sucesso!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/residuos/stats', methods=['GET'])
def stats_residuos():
    """Estatísticas de resíduo: total por turno e peso total no período"""
    try:
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        maquina_id = request.args.get('maquina_id', type=int)

        query = ResiduoExtrusao.query.filter_by(ativo=True)

        if data_inicio:
            query = query.filter(ResiduoExtrusao.data >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        if data_fim:
            query = query.filter(ResiduoExtrusao.data <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        if maquina_id:
            query = query.filter(ResiduoExtrusao.maquina_id == maquina_id)

        por_turno = (
            db.session.query(ResiduoExtrusao.turno, func.sum(ResiduoExtrusao.peso).label('total'))
            .filter(ResiduoExtrusao.ativo == True)
        )
        if data_inicio:
            por_turno = por_turno.filter(ResiduoExtrusao.data >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        if data_fim:
            por_turno = por_turno.filter(ResiduoExtrusao.data <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        if maquina_id:
            por_turno = por_turno.filter(ResiduoExtrusao.maquina_id == maquina_id)
        por_turno = por_turno.group_by(ResiduoExtrusao.turno).all()

        turno_map = {row.turno: float(row.total) for row in por_turno}
        peso_total = sum(turno_map.values())

        return jsonify({
            'success': True,
            'data': {
                'turno_a': turno_map.get('A', 0),
                'turno_b': turno_map.get('B', 0),
                'turno_c': turno_map.get('C', 0),
                'peso_total': peso_total,
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ====================== API BLOQUEIOS FALTA DE PEÇAS ======================

@extrusao_bp.route('/api/extrusao/bloqueios-falta-pecas', methods=['GET'])
def listar_bloqueios():
    """Lista bloqueios ativos (padrão) ou todo o histórico."""
    apenas_ativos = request.args.get('ativo', 'true').lower() == 'true'
    query = BloqueioFaltaPecas.query
    if apenas_ativos:
        query = query.filter_by(ativo=True)
    bloqueios = query.order_by(BloqueioFaltaPecas.criado_em.desc()).all()
    return jsonify({'success': True, 'data': [b.to_dict() for b in bloqueios]})


@extrusao_bp.route('/api/extrusao/bloqueios-falta-pecas', methods=['POST'])
def criar_bloqueio():
    """Cria novo bloqueio por falta de peças."""
    try:
        data = request.get_json() or {}
        numero_maquina = data.get('numero_maquina')
        motivo         = (data.get('motivo') or '').strip()
        responsavel    = (data.get('responsavel') or '').strip()

        if not numero_maquina:
            return jsonify({'success': False, 'error': 'Número da máquina é obrigatório'}), 400
        if not motivo:
            return jsonify({'success': False, 'error': 'Informe as peças que estão faltando'}), 400
        if not responsavel:
            return jsonify({'success': False, 'error': 'Nome do responsável é obrigatório'}), 400

        lado    = (data.get('lado') or '').strip()
        posicao = data.get('posicao')
        codigo  = (data.get('codigo') or '').strip()

        if not lado or not posicao or not codigo:
            return jsonify({'success': False, 'error': 'lado, posicao e codigo são obrigatórios'}), 400

        existente = BloqueioFaltaPecas.query.filter_by(
            numero_maquina=numero_maquina, lado=lado, posicao=posicao, ativo=True
        ).first()
        if existente:
            return jsonify({'success': False, 'error': f'Bobinadeira {codigo} (Máq {numero_maquina} {lado}) já está bloqueada'}), 409

        # Fecha o chamado aberto desta bobinadeira para não contabilizar horas
        chamado_aberto = ManutencaoBobinadeira.query.filter_by(
            numero_maquina=numero_maquina,
            lado=lado,
            posicao=posicao,
        ).filter(ManutencaoBobinadeira.fim.is_(None)).first()

        if chamado_aberto:
            agora_ts = agora()
            chamado_aberto.fim = agora_ts
            chamado_aberto.responsavel = f'Falta de peças — {responsavel}'
            chamado_aberto.duracao_minutos = round(
                (agora_ts - chamado_aberto.inicio).total_seconds() / 60, 2
            )

        bloqueio = BloqueioFaltaPecas(
            numero_maquina=numero_maquina,
            lado=lado,
            posicao=posicao,
            codigo=codigo,
            motivo=motivo,
            responsavel=responsavel,
        )
        db.session.add(bloqueio)
        db.session.commit()
        return jsonify({'success': True, 'data': bloqueio.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/bloqueios-falta-pecas/<int:bloqueio_id>/resolver', methods=['POST'])
def resolver_bloqueio(bloqueio_id):
    """Resolve bloqueio após chegada da peça."""
    try:
        bloqueio    = BloqueioFaltaPecas.query.get_or_404(bloqueio_id)
        data        = request.get_json() or {}
        responsavel = (data.get('responsavel') or '').strip()

        if not responsavel:
            return jsonify({'success': False, 'error': 'Nome do responsável é obrigatório'}), 400

        bloqueio.ativo        = False
        bloqueio.resolvido_em = agora()
        bloqueio.resolvido_por = responsavel
        db.session.commit()
        return jsonify({'success': True, 'data': bloqueio.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


# ====================== MATERIAIS ======================
@extrusao_bp.route('/api/extrusao/materiais', methods=['GET'])
def listar_materiais():
    """Listar todos os materiais ativos"""
    try:
        materiais = MaterialExtrusao.query.filter_by(ativo=True).order_by(MaterialExtrusao.id).all()
        
        return jsonify({
            'success': True,
            'data': [material.to_dict() for material in materiais]
        })
        
    except Exception as e:
        print(f"Erro ao listar materiais: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/materiais', methods=['POST'])
def criar_material():
    """Criar novo material"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        if not data.get('unidade_medida'):
            return jsonify({'success': False, 'error': 'Unidade de medida é obrigatória'}), 400
        if not data.get('peso_por_unidade'):
            return jsonify({'success': False, 'error': 'Peso por unidade é obrigatório'}), 400
        
        # Verificar duplicidade por nome
        if MaterialExtrusao.query.filter_by(nome=data['nome']).first():
            return jsonify({'success': False, 'error': 'Material com este nome já existe'}), 400
        
        # Criar material
        material = MaterialExtrusao(
            nome=data['nome'],
            unidade_medida=data['unidade_medida'],
            peso_por_unidade=data['peso_por_unidade'],
            tipo=data.get('tipo', ''),
            observacoes=data.get('observacoes', '')
        )
        
        db.session.add(material)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Material criado com sucesso',
            'data': material.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar material: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/materiais/<int:id>', methods=['PUT'])
def atualizar_material(id):
    """Atualizar material existente"""
    try:
        material = MaterialExtrusao.query.get(id)
        if not material:
            return jsonify({'success': False, 'error': 'Material não encontrado'}), 404
        
        data = request.get_json()
        
        # Atualizar campos
        if 'nome' in data:
            # Verificar duplicidade por nome
            existing = MaterialExtrusao.query.filter_by(nome=data['nome']).first()
            if existing and existing.id != id:
                return jsonify({'success': False, 'error': 'Material com este nome já existe'}), 400
            material.nome = data['nome']
        if 'unidade_medida' in data:
            material.unidade_medida = data['unidade_medida']
        if 'peso_por_unidade' in data:
            material.peso_por_unidade = data['peso_por_unidade']
        if 'tipo' in data:
            material.tipo = data['tipo']
        if 'observacoes' in data:
            material.observacoes = data['observacoes']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Material atualizado com sucesso',
            'data': material.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao atualizar material: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/materiais/<int:id>', methods=['DELETE'])
def excluir_material(id):
    """Excluir material (soft delete)"""
    try:
        material = MaterialExtrusao.query.get(id)
        if not material:
            return jsonify({'success': False, 'error': 'Material não encontrado'}), 404
        
        material.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Material excluído com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao excluir material: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ====================== MÁQUINAS ======================
@extrusao_bp.route('/api/extrusao/maquinas', methods=['GET'])
def listar_maquinas():
    """Listar todas as máquinas ativas"""
    try:
        maquinas = MaquinaExtrusao.query.filter_by(ativo=True).order_by(MaquinaExtrusao.codigo).all()
        
        return jsonify({
            'success': True,
            'data': [maquina.to_dict() for maquina in maquinas]
        })
        
    except Exception as e:
        print(f"Erro ao listar máquinas: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/maquinas', methods=['POST'])
def criar_maquina():
    """Criar nova máquina"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('codigo'):
            return jsonify({'success': False, 'error': 'Código é obrigatório'}), 400
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        
        # Verificar duplicidade
        if MaquinaExtrusao.query.filter_by(codigo=data['codigo']).first():
            return jsonify({'success': False, 'error': 'Máquina com este código já existe'}), 400
        
        # Criar máquina
        maquina = MaquinaExtrusao(
            codigo=data['codigo'],
            nome=data['nome'],
            tipo=data.get('tipo', ''),
            capacidade_hora=data.get('capacidade_hora'),
            observacoes=data.get('observacoes', '')
        )
        
        db.session.add(maquina)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Máquina criada com sucesso',
            'data': maquina.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar máquina: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ====================== CONTROLE DE CONSUMO POR MÁQUINA ======================

@extrusao_bp.route('/api/extrusao/controle-consumo', methods=['GET'])
def listar_controle_consumo():
    """Listar controles de consumo com filtros"""
    try:
        # Filtros
        maquina_id = request.args.get('maquina_id')
        data = request.args.get('data')
        turno = request.args.get('turno')
        
        # Query base
        query = ControleConsumoExtrusao.query.filter_by(ativo=True)
        
        # Aplicar filtros — registros de setor têm maquina_id NULL
        if maquina_id:
            query = query.filter(ControleConsumoExtrusao.maquina_id == int(maquina_id))
        else:
            query = query.filter(ControleConsumoExtrusao.maquina_id == None)
        if data:
            query = query.filter(ControleConsumoExtrusao.data == datetime.strptime(data, '%Y-%m-%d').date())
        if turno:
            query = query.filter(ControleConsumoExtrusao.turno == turno)
        
        # Ordenar
        controles = query.order_by(
            desc(ControleConsumoExtrusao.data), 
            ControleConsumoExtrusao.turno,
            ControleConsumoExtrusao.material_id
        ).all()
        
        return jsonify({
            'success': True,
            'data': [controle.to_dict() for controle in controles]
        })
        
    except Exception as e:
        print(f"Erro ao listar controles de consumo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/controle-consumo/saldo-anterior', methods=['GET'])
def obter_saldo_anterior():
    """Obter saldo do turno anterior para um material (setor, maquina_id NULL)"""
    try:
        material_id = request.args.get('material_id')
        data_atual  = request.args.get('data')
        turno_atual = request.args.get('turno')

        if not all([material_id, data_atual, turno_atual]):
            return jsonify({'success': False, 'error': 'Parâmetros incompletos'}), 400

        data_obj     = datetime.strptime(data_atual, '%Y-%m-%d').date()
        turnos_ordem = {'TURNO A': 1, 'TURNO B': 2, 'TURNO C': 3}
        ordem_atual  = turnos_ordem.get(turno_atual, 1)

        registro = None

        # 1. Turno anterior do mesmo dia (setor)
        if ordem_atual > 1:
            for nome, ordem in turnos_ordem.items():
                if ordem == ordem_atual - 1:
                    registro = ControleConsumoExtrusao.query.filter(
                        ControleConsumoExtrusao.maquina_id == None,
                        ControleConsumoExtrusao.material_id == int(material_id),
                        ControleConsumoExtrusao.data == data_obj,
                        ControleConsumoExtrusao.turno == nome,
                        ControleConsumoExtrusao.ativo == True
                    ).first()
                    break

        # 2. Registro mais recente do setor antes desta data/turno
        if not registro:
            from sqlalchemy import case as sa_case
            turno_expr = sa_case(
                (ControleConsumoExtrusao.turno == 'TURNO A', 1),
                (ControleConsumoExtrusao.turno == 'TURNO B', 2),
                (ControleConsumoExtrusao.turno == 'TURNO C', 3),
                else_=0
            )
            registro = (
                ControleConsumoExtrusao.query
                .filter(
                    ControleConsumoExtrusao.maquina_id == None,
                    ControleConsumoExtrusao.material_id == int(material_id),
                    ControleConsumoExtrusao.ativo == True,
                    db.or_(
                        ControleConsumoExtrusao.data < data_obj,
                        db.and_(
                            ControleConsumoExtrusao.data == data_obj,
                            turno_expr < ordem_atual
                        )
                    )
                )
                .order_by(desc(ControleConsumoExtrusao.data), desc(turno_expr), desc(ControleConsumoExtrusao.id))
                .first()
            )

        saldo = float(registro.saldo) if registro and registro.saldo else 0

        return jsonify({
            'success': True,
            'data': {
                'saldo_anterior': saldo,
                'encontrado': registro is not None
            }
        })

    except Exception as e:
        print(f"Erro ao obter saldo anterior: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/controle-consumo', methods=['POST'])
def criar_controle_consumo():
    """Criar ou atualizar controle de consumo"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('material_id'):
            return jsonify({'success': False, 'error': 'Material é obrigatório'}), 400
        if not data.get('data'):
            return jsonify({'success': False, 'error': 'Data é obrigatória'}), 400
        if not data.get('turno'):
            return jsonify({'success': False, 'error': 'Turno é obrigatório'}), 400

        material = MaterialExtrusao.query.get(data['material_id'])
        if not material:
            return jsonify({'success': False, 'error': 'Material não encontrado'}), 404

        data_controle  = datetime.strptime(data['data'], '%Y-%m-%d').date()
        turno_anterior = float(data.get('turno_anterior', 0))
        entrada_turno  = float(data.get('entrada_turno', 0))
        total          = turno_anterior + entrada_turno
        consumo        = float(data.get('consumo', 0))
        limpeza        = float(data.get('limpeza', 0))
        saldo          = total - consumo - limpeza

        if consumo == 0 and entrada_turno == 0:
            return jsonify({'success': False, 'error': 'Consumo e entrada não podem ser zero.'}), 400

        calculo_material = consumo * float(material.peso_por_unidade)

        # Upsert: setor (maquina_id IS NULL) + material + data + turno
        controle_existente = ControleConsumoExtrusao.query.filter(
            ControleConsumoExtrusao.maquina_id == None,
            ControleConsumoExtrusao.material_id == data['material_id'],
            ControleConsumoExtrusao.data == data_controle,
            ControleConsumoExtrusao.turno == data['turno']
        ).first()

        if controle_existente:
            controle_existente.responsavel    = data.get('responsavel', '')
            controle_existente.turno_anterior = turno_anterior
            controle_existente.entrada_turno  = entrada_turno
            controle_existente.total          = total
            controle_existente.consumo        = consumo
            controle_existente.limpeza        = limpeza
            controle_existente.calculo_material = calculo_material
            controle_existente.saldo          = saldo
            controle_existente.observacoes    = data.get('observacoes', '')
            mensagem = 'Controle de consumo atualizado com sucesso'
            controle = controle_existente
        else:
            ids_usados = set(r[0] for r in db.session.query(ControleConsumoExtrusao.id).all())
            proximo_id = next((i for i in range(1, max(ids_usados, default=0) + 2) if i not in ids_usados), 1)

            controle = ControleConsumoExtrusao(
                id=proximo_id,
                maquina_id=None,
                material_id=data['material_id'],
                data=data_controle,
                turno=data['turno'],
                responsavel=data.get('responsavel', ''),
                turno_anterior=turno_anterior,
                entrada_turno=entrada_turno,
                total=total,
                consumo=consumo,
                limpeza=limpeza,
                calculo_material=calculo_material,
                saldo=saldo,
                observacoes=data.get('observacoes', '')
            )
            db.session.add(controle)
            mensagem = 'Controle de consumo criado com sucesso'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': mensagem,
            'data': controle.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao criar controle de consumo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/controle-consumo/<int:id>', methods=['PUT'])
def atualizar_controle_consumo(id):
    """Atualizar controle de consumo existente"""
    try:
        controle = ControleConsumoExtrusao.query.get(id)
        if not controle:
            return jsonify({'success': False, 'error': 'Controle não encontrado'}), 404
        
        data = request.get_json()
        
        # Atualizar campos
        if 'responsavel' in data:
            controle.responsavel = data['responsavel']
        if 'turno_anterior' in data:
            controle.turno_anterior = float(data['turno_anterior'])
        if 'entrada_turno' in data:
            controle.entrada_turno = float(data['entrada_turno'])
        if 'consumo' in data:
            controle.consumo = float(data['consumo'])
        if 'observacoes' in data:
            controle.observacoes = data['observacoes']
        
        # Recalcular valores
        controle.total = float(controle.turno_anterior) + float(controle.entrada_turno)
        controle.saldo = float(controle.total) - float(controle.consumo)
        
        # Recalcular material em KG
        material = MaterialExtrusao.query.get(controle.material_id)
        if material:
            controle.calculo_material = float(controle.consumo) * float(material.peso_por_unidade)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Controle de consumo atualizado com sucesso',
            'data': controle.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao atualizar controle de consumo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/controle-consumo/<int:id>', methods=['DELETE'])
def excluir_controle_consumo(id):
    """Excluir controle de consumo (soft delete)"""
    try:
        controle = ControleConsumoExtrusao.query.get(id)
        if not controle:
            return jsonify({'success': False, 'error': 'Controle não encontrado'}), 404
        
        controle.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Controle de consumo excluído com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Erro ao excluir controle de consumo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/controle-consumo/resumo-turnos', methods=['GET'])
def resumo_turnos_consumo():
    """Totais de consumo por turno (A, B, C) para uma data — maquina_id IS NULL."""
    try:
        data_param = request.args.get('data')
        if not data_param:
            return jsonify({'success': False, 'error': 'data é obrigatória'}), 400

        from datetime import datetime as _dt
        data_filtro = _dt.strptime(data_param, '%Y-%m-%d').date()

        rows = (
            db.session.query(
                ControleConsumoExtrusao.turno,
                func.sum(ControleConsumoExtrusao.consumo).label('total_consumo'),
                func.sum(ControleConsumoExtrusao.calculo_material).label('total_kg'),
                func.sum(ControleConsumoExtrusao.saldo).label('total_saldo'),
                func.count(ControleConsumoExtrusao.id).label('qtd_materiais')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.maquina_id == None,
                ControleConsumoExtrusao.data == data_filtro
            )
            .group_by(ControleConsumoExtrusao.turno)
            .all()
        )

        por_turno = {r.turno: {
            'consumo':   float(r.total_consumo or 0),
            'kg':        float(r.total_kg      or 0),
            'saldo':     float(r.total_saldo   or 0),
            'materiais': int(r.qtd_materiais   or 0)
        } for r in rows}

        return jsonify({'success': True, 'data': por_turno})

    except Exception as e:
        print(f"Erro em resumo_turnos_consumo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/controle-consumo/historico', methods=['GET'])
def historico_controle_consumo():
    """Histórico por material: registros individuais do setor (maquina_id IS NULL)"""
    try:
        limite = int(request.args.get('limite', 100))

        registros = (
            ControleConsumoExtrusao.query
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.maquina_id == None
            )
            .order_by(
                desc(ControleConsumoExtrusao.data),
                ControleConsumoExtrusao.turno,
                ControleConsumoExtrusao.material_id
            )
            .limit(limite)
            .all()
        )

        return jsonify({'success': True, 'data': [r.to_dict() for r in registros]})

    except Exception as e:
        print(f"Erro ao buscar histórico: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/controle-consumo/ultimo-lancamento', methods=['GET'])
def ultimo_lancamento():
    """Retorna os materiais do último lançamento de uma máquina num determinado turno"""
    try:
        maquina_id = request.args.get('maquina_id')
        turno = request.args.get('turno')

        if not maquina_id or not turno:
            return jsonify({'success': False, 'error': 'maquina_id e turno são obrigatórios'}), 400

        # Encontrar a data mais recente com registros para esta máquina+turno
        ultima_data = (
            db.session.query(func.max(ControleConsumoExtrusao.data))
            .filter(
                ControleConsumoExtrusao.maquina_id == int(maquina_id),
                ControleConsumoExtrusao.turno == turno,
                ControleConsumoExtrusao.ativo == True
            )
            .scalar()
        )

        if not ultima_data:
            return jsonify({'success': True, 'data': [], 'data_referencia': None})

        # Buscar todos os materiais desse último lançamento
        registros = ControleConsumoExtrusao.query.filter_by(
            maquina_id=int(maquina_id),
            turno=turno,
            data=ultima_data,
            ativo=True
        ).all()

        return jsonify({
            'success': True,
            'data_referencia': ultima_data.isoformat(),
            'data': [{'material_id': r.material_id, 'material_nome': r.material.nome if r.material else ''} for r in registros]
        })

    except Exception as e:
        print(f"Erro ao buscar último lançamento: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ====================== GRÁFICOS / INDICADORES ======================

def _parse_filtros_graficos():
    """Retorna (data_inicio, data_fim, maquina_id, material_id) a partir dos query params."""
    from datetime import date
    data_inicio_str = request.args.get('data_inicio')
    data_fim_str = request.args.get('data_fim')
    maquina_id = request.args.get('maquina_id')
    material_id = request.args.get('material_id')

    hoje_d = date.today()
    if data_inicio_str:
        data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d').date()
    else:
        data_inicio = hoje_d.replace(day=1)  # primeiro dia do mês

    if data_fim_str:
        data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d').date()
    else:
        data_fim = hoje_d

    maquina_id = int(maquina_id) if maquina_id else None
    material_id = int(material_id) if material_id else None
    return data_inicio, data_fim, maquina_id, material_id


@extrusao_bp.route('/api/extrusao/graficos/resumo', methods=['GET'])
def graficos_resumo():
    """KPIs: total KG consumido, total lançamentos, material mais consumido, máquina mais ativa"""
    try:
        data_inicio, data_fim, maquina_id, material_id = _parse_filtros_graficos()

        query = (
            db.session.query(
                func.sum(ControleConsumoExtrusao.calculo_material).label('total_kg'),
                func.sum(ControleConsumoExtrusao.consumo).label('total_consumo'),
                func.count(ControleConsumoExtrusao.id).label('total_registros')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
        )
        if maquina_id:
            query = query.filter(ControleConsumoExtrusao.maquina_id == maquina_id)
        if material_id:
            query = query.filter(ControleConsumoExtrusao.material_id == material_id)

        row = query.one()

        # Material mais consumido (KG)
        mat_query = (
            db.session.query(
                ControleConsumoExtrusao.material_id,
                func.sum(ControleConsumoExtrusao.calculo_material).label('total_kg')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
        )
        if maquina_id:
            mat_query = mat_query.filter(ControleConsumoExtrusao.maquina_id == maquina_id)
        if material_id:
            mat_query = mat_query.filter(ControleConsumoExtrusao.material_id == material_id)
        top_mat = mat_query.group_by(ControleConsumoExtrusao.material_id).order_by(desc('total_kg')).first()

        top_material_nome = ''
        top_material_kg = 0
        if top_mat:
            mat = MaterialExtrusao.query.get(top_mat.material_id)
            top_material_nome = mat.nome if mat else 'Desconhecido'
            top_material_kg = float(top_mat.total_kg) if top_mat.total_kg else 0

        # Máquina mais ativa (mais lançamentos)
        maq_query = (
            db.session.query(
                ControleConsumoExtrusao.maquina_id,
                func.count(ControleConsumoExtrusao.id).label('qtd')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
        )
        if maquina_id:
            maq_query = maq_query.filter(ControleConsumoExtrusao.maquina_id == maquina_id)
        if material_id:
            maq_query = maq_query.filter(ControleConsumoExtrusao.material_id == material_id)
        top_maq = maq_query.group_by(ControleConsumoExtrusao.maquina_id).order_by(desc('qtd')).first()

        top_maquina_nome = ''
        if top_maq:
            maq = MaquinaExtrusao.query.get(top_maq.maquina_id)
            top_maquina_nome = maq.nome if maq else 'Desconhecida'

        return jsonify({
            'success': True,
            'data': {
                'total_kg': round(float(row.total_kg), 2) if row.total_kg else 0,
                'total_consumo': round(float(row.total_consumo), 2) if row.total_consumo else 0,
                'total_registros': int(row.total_registros) if row.total_registros else 0,
                'top_material_nome': top_material_nome,
                'top_material_kg': round(top_material_kg, 2),
                'top_maquina_nome': top_maquina_nome,
            }
        })
    except Exception as e:
        print(f"Erro em graficos_resumo: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/graficos/dias-trabalhados', methods=['GET'])
def graficos_dias_trabalhados():
    """Dias com lançamentos no período, detalhados por turno"""
    try:
        data_inicio, data_fim, maquina_id, material_id = _parse_filtros_graficos()

        query = (
            db.session.query(
                ControleConsumoExtrusao.data,
                ControleConsumoExtrusao.turno
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
            .distinct()
        )
        if maquina_id:
            query = query.filter(ControleConsumoExtrusao.maquina_id == maquina_id)
        if material_id:
            query = query.filter(ControleConsumoExtrusao.material_id == material_id)

        rows = query.order_by(ControleConsumoExtrusao.data, ControleConsumoExtrusao.turno).all()

        # Agrupar por turno: {turno: [datas]}
        por_turno = {}
        dias_unicos = set()
        for r in rows:
            data_str = r.data.strftime('%d/%m/%Y')
            dias_unicos.add(r.data)
            por_turno.setdefault(r.turno, []).append(data_str)

        turnos = []
        for turno, datas in sorted(por_turno.items()):
            turnos.append({'turno': turno, 'dias': datas, 'total': len(datas)})

        return jsonify({
            'success': True,
            'data': {
                'total_dias': len(dias_unicos),
                'turnos': turnos
            }
        })
    except Exception as e:
        print(f"Erro em graficos_dias_trabalhados: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/graficos/consumo-por-material', methods=['GET'])
def graficos_consumo_por_material():
    """Consumo total (KG) agrupado por material no período"""
    try:
        data_inicio, data_fim, maquina_id, material_id = _parse_filtros_graficos()

        query = (
            db.session.query(
                ControleConsumoExtrusao.material_id,
                func.sum(ControleConsumoExtrusao.calculo_material).label('total_kg'),
                func.sum(ControleConsumoExtrusao.consumo).label('total_consumo')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
        )
        if maquina_id:
            query = query.filter(ControleConsumoExtrusao.maquina_id == maquina_id)
        if material_id:
            query = query.filter(ControleConsumoExtrusao.material_id == material_id)

        rows = query.group_by(ControleConsumoExtrusao.material_id).order_by(desc('total_kg')).all()

        labels = []
        valores_kg = []
        valores_consumo = []
        for r in rows:
            mat = MaterialExtrusao.query.get(r.material_id)
            labels.append(mat.nome if mat else f'Material {r.material_id}')
            valores_kg.append(round(float(r.total_kg), 2) if r.total_kg else 0)
            valores_consumo.append(round(float(r.total_consumo), 2) if r.total_consumo else 0)

        return jsonify({'success': True, 'data': {'labels': labels, 'valores_kg': valores_kg, 'valores_consumo': valores_consumo}})
    except Exception as e:
        print(f"Erro em graficos_consumo_por_material: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/graficos/consumo-por-maquina', methods=['GET'])
def graficos_consumo_por_maquina():
    """Consumo total (KG) agrupado por máquina no período"""
    try:
        data_inicio, data_fim, _, material_id = _parse_filtros_graficos()

        query = (
            db.session.query(
                ControleConsumoExtrusao.maquina_id,
                func.sum(ControleConsumoExtrusao.calculo_material).label('total_kg'),
                func.sum(ControleConsumoExtrusao.consumo).label('total_consumo')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
        )
        if material_id:
            query = query.filter(ControleConsumoExtrusao.material_id == material_id)

        rows = query.group_by(ControleConsumoExtrusao.maquina_id).order_by(desc('total_kg')).all()

        labels = []
        valores_kg = []
        valores_consumo = []
        for r in rows:
            maq = MaquinaExtrusao.query.get(r.maquina_id)
            labels.append(maq.nome if maq else f'Máquina {r.maquina_id}')
            valores_kg.append(round(float(r.total_kg), 2) if r.total_kg else 0)
            valores_consumo.append(round(float(r.total_consumo), 2) if r.total_consumo else 0)

        return jsonify({'success': True, 'data': {'labels': labels, 'valores_kg': valores_kg, 'valores_consumo': valores_consumo}})
    except Exception as e:
        print(f"Erro em graficos_consumo_por_maquina: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/graficos/consumo-diario', methods=['GET'])
def graficos_consumo_diario():
    """Consumo diário (KG) ao longo do período, opcionalmente por máquina"""
    try:
        data_inicio, data_fim, maquina_id, material_id = _parse_filtros_graficos()

        query = (
            db.session.query(
                ControleConsumoExtrusao.data,
                func.sum(ControleConsumoExtrusao.calculo_material).label('total_kg'),
                func.sum(ControleConsumoExtrusao.consumo).label('total_consumo')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
        )
        if maquina_id:
            query = query.filter(ControleConsumoExtrusao.maquina_id == maquina_id)
        if material_id:
            query = query.filter(ControleConsumoExtrusao.material_id == material_id)

        rows = query.group_by(ControleConsumoExtrusao.data).order_by(ControleConsumoExtrusao.data).all()

        labels = [r.data.strftime('%d/%m') for r in rows]
        valores_kg = [round(float(r.total_kg), 2) if r.total_kg else 0 for r in rows]
        valores_consumo = [round(float(r.total_consumo), 2) if r.total_consumo else 0 for r in rows]

        return jsonify({'success': True, 'data': {'labels': labels, 'valores_kg': valores_kg, 'valores_consumo': valores_consumo}})
    except Exception as e:
        print(f"Erro em graficos_consumo_diario: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@extrusao_bp.route('/api/extrusao/graficos/consumo-por-turno', methods=['GET'])
def graficos_consumo_por_turno():
    """Consumo total (KG) agrupado por turno no período"""
    try:
        data_inicio, data_fim, maquina_id, material_id = _parse_filtros_graficos()

        query = (
            db.session.query(
                ControleConsumoExtrusao.turno,
                func.sum(ControleConsumoExtrusao.calculo_material).label('total_kg'),
                func.sum(ControleConsumoExtrusao.consumo).label('total_consumo')
            )
            .filter(
                ControleConsumoExtrusao.ativo == True,
                ControleConsumoExtrusao.data >= data_inicio,
                ControleConsumoExtrusao.data <= data_fim
            )
        )
        if maquina_id:
            query = query.filter(ControleConsumoExtrusao.maquina_id == maquina_id)
        if material_id:
            query = query.filter(ControleConsumoExtrusao.material_id == material_id)

        rows = query.group_by(ControleConsumoExtrusao.turno).order_by(ControleConsumoExtrusao.turno).all()

        labels = [r.turno for r in rows]
        valores_kg = [round(float(r.total_kg), 2) if r.total_kg else 0 for r in rows]
        valores_consumo = [round(float(r.total_consumo), 2) if r.total_consumo else 0 for r in rows]

        return jsonify({'success': True, 'data': {'labels': labels, 'valores_kg': valores_kg, 'valores_consumo': valores_consumo}})
    except Exception as e:
        print(f"Erro em graficos_consumo_por_turno: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500