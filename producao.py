from flask import Blueprint, request, jsonify
from app.models.user import db
from app.models.Tecelagem import (
    Maquina, MaquinaRafibag, LeituraContador, ParadaMaquina, ParadaMaquinaPolijuta,
    ConfiguracaoPreventiva, PreventivaPolijuta,
    MaquinaTecLeve, LeituraContadorTecLeve, MaquinaSupra, LeituraContadorSupra
)
from app.models.funcionario import Funcionario, FuncionarioRafibag
from app.models.notifications import create_machine_stop_notifications
from datetime import datetime, date, time, timedelta
from sqlalchemy import func, or_, and_, case
from app.utils.timezone import agora, hoje
import json

producao_bp = Blueprint('producao', __name__)

@producao_bp.route('/debug/maquinas-rafibag-raw', methods=['GET'])
def debug_maquinas_rafibag_raw():
    """DEBUG: Consultar tabela maquinas_rafibag diretamente com SQL raw"""
    try:
        from sqlalchemy import text
        
        # Contar registros
        result = db.session.execute(text("SELECT COUNT(*) FROM maquinas_rafibag"))
        total = result.scalar()
        
        # Listar todos os registros
        result = db.session.execute(text("""
            SELECT id, codigo, nome, setor, status, ativo, criado_em::text
            FROM maquinas_rafibag
            ORDER BY id
        """))
        
        registros = []
        for row in result:
            registros.append({
                'id': row[0],
                'codigo': row[1],
                'nome': row[2],
                'setor': row[3],
                'status': row[4],
                'ativo': row[5],
                'criado_em': row[6]
            })
        
        return jsonify({
            'success': True,
            'total': total,
            'registros': registros
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/debug/maquinas', methods=['GET'])
def debug_maquinas():
    """DEBUG: Listar todas as máquinas cadastradas"""
    try:
        todas = db.session.query(Maquina.id, Maquina.nome, Maquina.tipo_maquina).order_by(Maquina.id).all()
        maquinas = [{'id': m.id, 'nome': m.nome, 'tipo': m.tipo_maquina} for m in todas]
        return jsonify({'success': True, 'total': len(maquinas), 'maquinas': maquinas})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/admin/fix-celula-corte', methods=['GET', 'POST'])
def fix_celula_corte():
    """Rota administrativa para corrigir máquinas da Célula de Corte"""
    try:
        if request.method == 'GET':
            # Verificar status atual
            todas = MaquinaRafibag.query.all()
            celula_corte = MaquinaRafibag.query.filter(
                MaquinaRafibag.setor.ilike('%celula%corte%'),
                MaquinaRafibag.ativo == True
            ).all()
            
            maquinas_esperadas = ['MAQ FLAP', 'MAQ 04', 'MAQ 02', 'CORPO']
            status_maquinas = []
            
            for codigo in maquinas_esperadas:
                maq = MaquinaRafibag.query.filter_by(codigo=codigo).first()
                if maq:
                    status_maquinas.append({
                        'codigo': codigo,
                        'existe': True,
                        'setor_atual': maq.setor,
                        'precisa_corrigir': not (maq.setor and 'celula' in maq.setor.lower() and 'corte' in maq.setor.lower())
                    })
                else:
                    status_maquinas.append({
                        'codigo': codigo,
                        'existe': False,
                        'setor_atual': None,
                        'precisa_corrigir': True
                    })
            
            return jsonify({
                'success': True,
                'total_maquinas': len(todas),
                'maquinas_celula_corte': len(celula_corte),
                'status': status_maquinas
            })
        
        elif request.method == 'POST':
            # Executar correção
            maquinas_esperadas = ['MAQ FLAP', 'MAQ 04', 'MAQ 02', 'CORPO']
            atualizadas = []
            criadas = []
            
            for codigo in maquinas_esperadas:
                maq = MaquinaRafibag.query.filter_by(codigo=codigo).first()
                if maq:
                    maq.setor = 'Célula de Corte'
                    maq.status = 'Operando'
                    maq.ativo = True
                    atualizadas.append(codigo)
                else:
                    nova_maq = MaquinaRafibag(
                        codigo=codigo,
                        nome=codigo,
                        setor='Célula de Corte',
                        status='Operando',
                        ativo=True
                    )
                    db.session.add(nova_maq)
                    criadas.append(codigo)
            
            db.session.commit()
            
            # Verificar resultado
            maquinas_celula_after = MaquinaRafibag.query.filter(
                MaquinaRafibag.setor.ilike('%celula%corte%'),
                MaquinaRafibag.ativo == True
            ).all()
            
            return jsonify({
                'success': True,
                'message': 'Máquinas da Célula de Corte corrigidas com sucesso!',
                'atualizadas': atualizadas,
                'criadas': criadas,
                'total_celula_corte': len(maquinas_celula_after)
            })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/producao/diaria', methods=['GET'])
def producao_diaria():
    """Retorna produção diária total (metros e kg) agrupada por data."""
    try:
        resultados = (
            LeituraContador.query
            .with_entities(
                LeituraContador.data_leitura.label('data'),
                func.sum(LeituraContador.producao_metros).label('metros'),
                func.sum(LeituraContador.producao_kg).label('kg')
            )
            .group_by(LeituraContador.data_leitura)
            .order_by(LeituraContador.data_leitura.desc())
            .all()
        )
        dados = [
            {
                'data': r.data.strftime('%Y-%m-%d'),
                'metros': float(r.metros) if r.metros else 0,
                'kg': float(r.kg) if r.kg else 0
            }
            for r in resultados
        ]
        return jsonify({'success': True, 'data': dados})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/relatorios/producao-maquina', methods=['GET'])
def producao_maquina():
    """Retorna produção diária (metros e kg) de uma máquina específica em um período."""
    maquina_nome = request.args.get('maquina')
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    if not maquina_nome or not data_inicio or not data_fim:
        return jsonify({'success': False, 'error': 'Parâmetros obrigatórios ausentes.'}), 400

    try:
        # Buscar máquina pelo nome
        maquina = Maquina.query.filter_by(nome=maquina_nome).first()
        if not maquina:
            return jsonify({'success': False, 'error': 'Máquina não encontrada.'}), 404

        # Converter datas
        dt_inicio = datetime.strptime(data_inicio, '%Y-%m-%d')
        dt_fim = datetime.strptime(data_fim, '%Y-%m-%d')

        # Buscar leituras da máquina no período
        leituras = (
            LeituraContador.query
            .filter(
                LeituraContador.maquina_id == maquina.id,
                LeituraContador.data_leitura >= dt_inicio,
                LeituraContador.data_leitura <= dt_fim
            )
            .order_by(LeituraContador.data_leitura)
            .all()
        )

        dados = [
            {
                'data': l.data_leitura.strftime('%Y-%m-%d'),
                'metros': float(l.producao_metros) if l.producao_metros else 0,
                'kg': float(l.producao_kg) if l.producao_kg else 0
            }
            for l in leituras
        ]
        return jsonify({'success': True, 'data': dados})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def _parse_decimal_input(value):
    """Converte entrada numérica com suporte a formatos BR e EN."""
    if value is None or value == '':
        return None

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip().replace(' ', '')
    if not text:
        return None

    has_dot = '.' in text
    has_comma = ',' in text

    if has_dot and has_comma:
        text = text.replace('.', '').replace(',', '.')
    elif has_comma:
        text = text.replace(',', '.')
    elif has_dot:
        if len(text.split('.')) > 1 and all(len(group) == 3 for group in text.split('.')[1:]):
            text = text.replace('.', '')

    return float(text)


def _gramatura_equivalente(a, b, tolerance=0.001):
    if a is None or b is None:
        return False

    a = float(a)
    b = float(b)

    candidatos_a = [a, a * 1000 if a < 10 else a / 1000]
    candidatos_b = [b, b * 1000 if b < 10 else b / 1000]

    return any(abs(x - y) <= tolerance for x in candidatos_a for y in candidatos_b)


def _existe_leitura_mesma_data_turno_operacional(maquina_id, turno, data_leitura, hora_leitura, modelo_leitura=LeituraContador):
    """Verifica duplicidade por máquina/turno/data operacional.

    Para Turno C considera a janela 21:40-05:59, que cruza a meia-noite.
    """
    query_base = modelo_leitura.query.filter(
        modelo_leitura.maquina_id == maquina_id,
        modelo_leitura.turno == turno
    )

    if turno != 'Turno C' or not hora_leitura:
        return query_base.filter(modelo_leitura.data_leitura == data_leitura).first() is not None

    inicio_turno_c = time(21, 40)
    fim_turno_c = time(6, 0)

    if hora_leitura >= inicio_turno_c:
        return query_base.filter(
            or_(
                and_(
                    modelo_leitura.data_leitura == data_leitura,
                    or_(
                        modelo_leitura.hora_leitura >= inicio_turno_c,
                        modelo_leitura.hora_leitura.is_(None)
                    )
                ),
                and_(
                    modelo_leitura.data_leitura == data_leitura + timedelta(days=1),
                    modelo_leitura.hora_leitura < fim_turno_c
                )
            )
        ).first() is not None

    if hora_leitura < fim_turno_c:
        return query_base.filter(
            or_(
                and_(
                    modelo_leitura.data_leitura == data_leitura,
                    or_(
                        modelo_leitura.hora_leitura < fim_turno_c,
                        modelo_leitura.hora_leitura.is_(None)
                    )
                ),
                and_(
                    modelo_leitura.data_leitura == data_leitura - timedelta(days=1),
                    modelo_leitura.hora_leitura >= inicio_turno_c
                )
            )
        ).first() is not None

    return query_base.filter(modelo_leitura.data_leitura == data_leitura).first() is not None

# Rotas para Ordens de ProduÃ§Ã£o
# @producao_bp.route('/ordens', methods=['GET'])
#def get_ordens():
   # """Listar todas as ordens de produÃ§Ã£o"""
    #try:
    #    page = request.args.get('page', 1, type=int)
    #    per_page = request.args.get('per_page', 10, type=int)
    #    status = request.args.get('status', '', type=str)
    #    query = OrdemProducao.query
    #    
    #    if status:
    #        query = query.filter(OrdemProducao.status == status)
    #
    #    ordens = query.order_by(OrdemProducao.data_criacao.desc()).paginate(
    #        page=page,
    #        per_page=per_page,
    #        error_out=False
    #    )
    #
    #    return jsonify({
    #        'success': True,
    #        'data': [ordem.to_dict() for ordem in ordens.items],
    #        'pagination': {
    #            'page': page,
    #            'pages': ordens.pages,
    #            'per_page': per_page,
    #            'total': ordens.total
    #        }
    #    })
    #except Exception as e:
    #    return jsonify({'success': False, 'error': str(e)}), 500

#@producao_bp.route('/ordens', methods=['POST'])
#def create_ordem():
#    """Criar nova ordem de produÃ§Ã£o"""
#    try:
#        data = request.get_json()
#        
        # ValidaÃ§Ãµes bÃ¡sicas
#        if not data.get('numero_ordem'):
#            return jsonify({'success': False, 'error': 'NÃºmero da ordem Ã© obrigatÃ³rio'}), 400
#        if not data.get('produto_id'):
#            return jsonify({'success': False, 'error': 'Produto Ã© obrigatÃ³rio'}), 400
#        if not data.get('quantidade_meta'):
#            return jsonify({'success': False, 'error': 'Meta de quantidade Ã© obrigatÃ³ria'}), 400
#        
        # Verificar se nÃºmero da ordem jÃ¡ existe
#        if OrdemProducao.query.filter_by(numero_ordem=data['numero_ordem']).first():
#            return jsonify({'success': False, 'error': 'NÃºmero da ordem jÃ¡ existe'}), 400
#        
#        ordem = OrdemProducao(
#            numero_ordem=data['numero_ordem'],
#            produto_id=data['produto_id'],
#           quantidade_meta=data['quantidade_meta'],
#            data_prevista=datetime.strptime(data['data_prevista'], '%Y-%m-%d') if data.get('data_prevista') else None,
#            observacoes=data.get('observacoes')
#        )
#        
#        db.session.add(ordem)
#        db.session.commit()
#
#        return jsonify({
#            'success': True,
#            'data': ordem.to_dict(),
#            'message': 'Ordem de produÃ§Ã£o criada com sucesso'
#        }), 201
        
#    except Exception as e:
#        db.session.rollback()
#        return jsonify({'success': False, 'error': str(e)}), 500

#@producao_bp.route('/ordens/<int:ordem_id>', methods=['PUT'])
#def update_ordem(ordem_id):
#    """Atualizar ordem de produÃ§Ã£o"""
#    try:
#        ordem = OrdemProducao.query.get_or_404(ordem_id)
#        data = request.get_json()
#
#        # Atualizar campos
#        if 'status' in data:
#            ordem.status = data['status']
#            if data['status'] == 'Em ProduÃ§Ã£o' and not ordem.data_inicio:
#                ordem.data_inicio = agora()
#            elif data['status'] == 'ConcluÃ­da' and not ordem.data_conclusao:
#                ordem.data_conclusao = agora()
#
#        if 'quantidade_meta' in data:
#            ordem.quantidade_meta = data['quantidade_meta']
#        if 'data_prevista' in data:
#            ordem.data_prevista = datetime.strptime(data['data_prevista'], '%Y-%m-%d') if data['data_prevista'] else None
#        if 'observacoes' in data:
#            ordem.observacoes = data['observacoes']
        
#        db.session.commit()
        
#        return jsonify({
#            'success': True,
#            'data': ordem.to_dict(),
#            'message': 'Ordem atualizada com sucesso'
#        })
        
#    except Exception as e:
#        db.session.rollback()
#        return jsonify({'success': False, 'error': str(e)}), 500

# Rotas para Apontamentos de Produção
@producao_bp.route('/apontamentos', methods=['GET'])
def get_apontamentos():
    """Listar apontamentos de produção"""
    return jsonify({
        'success': False,
        'error': 'Módulo de apontamentos de produção está indisponível nesta versão.'
    }), 501

@producao_bp.route('/apontamentos', methods=['POST'])
def create_apontamento():
    """Criar novo apontamento de produÃ§Ã£o"""
    return jsonify({
        'success': False,
        'error': 'Módulo de apontamentos de produção está indisponível nesta versão.'
    }), 501

@producao_bp.route('/apontamentos/<int:apontamento_id>/finalizar', methods=['PUT'])
def finalizar_apontamento(apontamento_id):
    """Finalizar apontamento de produÃ§Ã£o"""
    return jsonify({
        'success': False,
        'error': 'Módulo de apontamentos de produção está indisponível nesta versão.'
    }), 501

# Rotas para máquinas
@producao_bp.route('/maquinas/tipos-tecido', methods=['GET'])
def get_tipos_tecido():
    """Listar tipos de tecido únicos das máquinas"""
    try:
        # Buscar tipos de máquina únicos que não são nulos
        tipos_tecido = db.session.query(Maquina.tipo_maquina).distinct().filter(
            Maquina.tipo_maquina.isnot(None),
            Maquina.tipo_maquina != ''
        ).order_by(Maquina.tipo_maquina).all()
        
        # Extrair os valores da tupla
        tipos_lista = [tipo[0] for tipo in tipos_tecido if tipo[0]]
        
        return jsonify({
            'success': True,
            'data': tipos_lista
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/setores', methods=['GET'])
def get_setores():
    """Listar setores disponíveis (valores únicos do banco + opções padrão)"""
    try:
        # Buscar setores únicos do banco de dados
        setores_db = db.session.query(Maquina.setor).distinct().filter(
            Maquina.setor.isnot(None),
            Maquina.setor != ''
        ).all()
        
        # Extrair valores da tupla e criar lista
        setores_list = []
        setores_unicos = set()
        
        for setor_tupla in setores_db:
            setor_valor = setor_tupla[0]
            if setor_valor and setor_valor not in setores_unicos:
                setores_unicos.add(setor_valor)
                setores_list.append({
                    'id': setor_valor,
                    'nome': setor_valor
                })
        
        # Se não houver setores no banco, usar lista padrão
        if not setores_list:
            setores_list = [
                {'id': 'Tecelagem', 'nome': 'Tecelagem'},
                {'id': 'Acabamento', 'nome': 'Acabamento'},
                {'id': 'Costura', 'nome': 'Costura'},
                {'id': 'Controle de Qualidade', 'nome': 'Controle de Qualidade'},
                {'id': 'Embalagem', 'nome': 'Embalagem'},
                {'id': 'Outro', 'nome': 'Outro'}
            ]
        else:
            # Se há setores no banco, adicionar "Outro" se não existir
            if 'Outro' not in setores_unicos and 'OUTRO' not in setores_unicos:
                setores_list.append({'id': 'Outro', 'nome': 'Outro'})
        
        # Ordenar alfabeticamente
        setores_list.sort(key=lambda x: x['nome'])
        
        return jsonify({
            'success': True,
            'data': setores_list
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/maquinas', methods=['GET'])
def get_maquinas():
    """Listar máquinas ativas, com filtro opcional por setor"""
    try:
        setor = request.args.get('setor')

        # TEC_LEVE e SUPRA usam tabelas exclusivas
        if setor and setor.upper() == 'TEC_LEVE':
            maquinas = MaquinaTecLeve.query.filter_by(ativo=True).all()
        elif setor and setor.upper() == 'SUPRA':
            maquinas = MaquinaSupra.query.filter_by(ativo=True).all()
        elif setor:
            # Filtrar máquinas por setor (case-insensitive e parcial)
            maquinas = Maquina.query.filter(
                Maquina.setor.ilike(f'%{setor}%'),
                Maquina.ativo == True
            ).all()
        else:
            # Retornar todas as máquinas ativas
            maquinas = Maquina.query.filter_by(ativo=True).all()

        return jsonify({
            'success': True,
            'data': [maquina.to_dict() for maquina in maquinas]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/maquinas', methods=['POST'])
def create_maquina():
    """Criar nova máquina"""
    try:
        data = request.get_json()

        # Validações básicas obrigatórias
        if not data.get('codigo'):
            return jsonify({'success': False, 'error': 'Código é obrigatório'}), 400
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        if not data.get('tipo_maquina'):
            return jsonify({'success': False, 'error': 'Tipo de tecido é obrigatório'}), 400
        if data.get('tipo_maquina') not in ['CORPO', 'CORPO 90', 'CORPO 100', 'FUNDO', 'FUNDO 90', 'FUNDO 100', 'PAINEL', 'AMBOS']:
            return jsonify({'success': False, 'error': 'Tipo deve ser CORPO 90, CORPO 100, FUNDO, FUNDO 90, FUNDO 100, PAINEL ou AMBOS'}), 400

        # Validar e converter contador_inicial para inteiro
        contador_inicial = data.get('contador_inicial', 0)
        if contador_inicial:
            try:
                contador_inicial = int(float(contador_inicial))
            except (ValueError, TypeError):
                return jsonify({'success': False, 'error': 'Contador inicial deve ser um número inteiro'}), 400

        # O setor do módulo (TEC_LEVE/SUPRA) vem da query string da página, não do
        # campo "setor" do formulário (que é o departamento físico da máquina).
        setor_param = str(request.args.get('setor') or '').strip().upper()

        if setor_param == 'TEC_LEVE':
            # Criar na tabela exclusiva TEC_LEVE
            if MaquinaTecLeve.query.filter_by(codigo=data['codigo']).first():
                return jsonify({'success': False, 'error': 'Código já existe'}), 400

            maquina = MaquinaTecLeve(
                codigo=data['codigo'],
                nome=data['nome'],
                tipo_maquina=data['tipo_maquina'],
                tipos_suportados=data.get('tipos_suportados'),
                status=data.get('status', 'Operando'),
                contador_inicial=contador_inicial,
                gramaturas_suportadas=data.get('gramaturas_suportadas'),
                meta_diaria=data.get('meta_diaria'),
                largura_util=1.0,
                velocidade_operacional=1.0,
                eficiencia_padrao=85.0
            )
        elif setor_param == 'SUPRA':
            # Criar na tabela exclusiva SUPRA
            if MaquinaSupra.query.filter_by(codigo=data['codigo']).first():
                return jsonify({'success': False, 'error': 'Código já existe'}), 400

            maquina = MaquinaSupra(
                codigo=data['codigo'],
                nome=data['nome'],
                setor=data.get('setor'),
                tipo_maquina=data['tipo_maquina'],
                tipos_suportados=data.get('tipos_suportados'),
                status=data.get('status', 'Operando'),
                contador_inicial=contador_inicial,
                gramaturas_suportadas=data.get('gramaturas_suportadas'),
                meta_diaria=data.get('meta_diaria'),
                largura_util=1.0,
                velocidade_operacional=1.0,
                eficiencia_padrao=85.0
            )
        else:
            # Criar na tabela padrão TEC_BAG
            if Maquina.query.filter_by(codigo=data['codigo']).first():
                return jsonify({'success': False, 'error': 'Código já existe'}), 400

            maquina = Maquina(
                codigo=data['codigo'],
                nome=data['nome'],
                setor=data.get('setor'),
                tipo_maquina=data['tipo_maquina'],
                tipos_suportados=data.get('tipos_suportados'),
                status=data.get('status', 'Operando'),
                contador_inicial=contador_inicial,
                gramaturas_suportadas=data.get('gramaturas_suportadas'),
                meta_diaria=data.get('meta_diaria'),
                largura_util=1.0,
                velocidade_operacional=1.0,
                eficiencia_padrao=85.0
            )

        db.session.add(maquina)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': maquina.to_dict(),
            'message': 'Máquina criada com sucesso'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/maquinas/<int:maquina_id>', methods=['PUT'])
def update_maquina(maquina_id):
    """Atualizar máquina completa (TEC_LEVE, SUPRA ou TEC_BAG)"""
    try:
        data = request.get_json()
        setor_param = str(request.args.get('setor') or data.get('setor') or '').strip().upper()

        # Descobrir em qual tabela a máquina está
        if setor_param == 'TEC_LEVE':
            maquina = MaquinaTecLeve.query.get(maquina_id)
        elif setor_param == 'SUPRA':
            maquina = MaquinaSupra.query.get(maquina_id)
        else:
            maquina = None
        if maquina is None:
            maquina = Maquina.query.get(maquina_id)
        if maquina is None:
            # Fallback: tenta nas outras tabelas
            maquina = MaquinaTecLeve.query.get(maquina_id) or MaquinaSupra.query.get(maquina_id)
        if maquina is None:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404

        is_tec_leve = isinstance(maquina, MaquinaTecLeve)
        is_supra = isinstance(maquina, MaquinaSupra)

        # Validações básicas
        if 'codigo' in data and data['codigo'] != maquina.codigo:
            modelo = MaquinaTecLeve if is_tec_leve else (MaquinaSupra if is_supra else Maquina)
            if modelo.query.filter_by(codigo=data['codigo']).first():
                return jsonify({'success': False, 'error': 'Código já existe'}), 400
            maquina.codigo = data['codigo']

        if 'nome' in data:
            if not data['nome']:
                return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
            maquina.nome = data['nome']

        if 'tipo_maquina' in data:
            if not data['tipo_maquina']:
                return jsonify({'success': False, 'error': 'Tipo de tecido é obrigatório'}), 400
            if data['tipo_maquina'] not in ['CORPO', 'CORPO 90', 'CORPO 100', 'FUNDO', 'FUNDO 90', 'FUNDO 100', 'PAINEL', 'AMBOS']:
                return jsonify({'success': False, 'error': 'Tipo deve ser CORPO 90, CORPO 100, FUNDO, FUNDO 90, FUNDO 100, PAINEL ou AMBOS'}), 400
            maquina.tipo_maquina = data['tipo_maquina']

        if 'tipos_suportados' in data:
            maquina.tipos_suportados = data['tipos_suportados']

        if 'setor' in data and not is_tec_leve:
            maquina.setor = data['setor']  # aplica-se a Maquina e MaquinaSupra (ambas têm coluna setor)

        if 'status' in data:
            maquina.status = data['status']

        if 'contador_inicial' in data:
            try:
                maquina.contador_inicial = int(float(data['contador_inicial']))
            except (ValueError, TypeError):
                return jsonify({'success': False, 'error': 'Contador inicial deve ser um número inteiro'}), 400

        if 'gramaturas_suportadas' in data:
            maquina.gramaturas_suportadas = data['gramaturas_suportadas']

        if 'meta_diaria' in data:
            maquina.meta_diaria = data['meta_diaria']

        db.session.commit()

        return jsonify({
            'success': True,
            'data': maquina.to_dict(),
            'message': 'Máquina atualizada com sucesso'
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/maquinas/<int:maquina_id>', methods=['DELETE'])
def delete_maquina(maquina_id):
    """Inativa máquina (soft delete) — TEC_LEVE, SUPRA ou TEC_BAG"""
    try:
        setor_param = str(request.args.get('setor') or '').strip().upper()
        if setor_param == 'TEC_LEVE':
            maquina = MaquinaTecLeve.query.get(maquina_id)
        elif setor_param == 'SUPRA':
            maquina = MaquinaSupra.query.get(maquina_id)
        else:
            maquina = None
        if maquina is None:
            maquina = Maquina.query.get(maquina_id)
        if maquina is None:
            maquina = MaquinaTecLeve.query.get(maquina_id) or MaquinaSupra.query.get(maquina_id)
        if maquina is None:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404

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
            'error': str(e)
        }), 500

@producao_bp.route('/maquinas/<int:maquina_id>', methods=['GET'])
def get_maquina(maquina_id):
    """Obter dados de uma máquina específica (TEC_LEVE, SUPRA ou TEC_BAG)"""
    try:
        setor_param = str(request.args.get('setor') or '').strip().upper()
        if setor_param == 'TEC_LEVE':
            maquina = MaquinaTecLeve.query.get(maquina_id)
        elif setor_param == 'SUPRA':
            maquina = MaquinaSupra.query.get(maquina_id)
        else:
            maquina = None
        if maquina is None:
            maquina = Maquina.query.get(maquina_id)
        if maquina is None:
            maquina = MaquinaTecLeve.query.get(maquina_id) or MaquinaSupra.query.get(maquina_id)
        if maquina is None:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
        return jsonify({
            'success': True,
            'data': maquina.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Rotas para Leituras do Contador da Máquina
@producao_bp.route('/leituras-contador', methods=['GET'])
def get_leituras_contador():
    """Listar leituras do contador por máquina"""
    try:
        maquina_id = request.args.get('maquina_id', type=int)
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        query = LeituraContador.query
        
        if maquina_id:
            query = query.filter(LeituraContador.maquina_id == maquina_id)
        
        if data_inicio:
            data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
            query = query.filter(LeituraContador.data_leitura >= data_inicio)
        
        if data_fim:
            data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
            query = query.filter(LeituraContador.data_leitura <= data_fim)
        
        leituras = query.order_by(LeituraContador.data_leitura.desc(), 
                                 LeituraContador.hora_leitura.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [leitura.to_dict() for leitura in leituras]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/leituras-contador', methods=['POST'])
def registrar_leitura_contador():
    """Registrar nova leitura do contador da máquina"""
    try:
        data = request.get_json()
        
        if not data.get('maquina_id'):
            return jsonify({'success': False, 'error': 'Máquina é obrigatória'}), 400
        if not data.get('leitura_atual'):
            return jsonify({'success': False, 'error': 'Leitura atual é obrigatória'}), 400
        if not data.get('turno'):
            return jsonify({'success': False, 'error': 'Turno é obrigatório'}), 400
        if not data.get('turno') in ['Turno A', 'Turno B', 'Turno C']:
            return jsonify({'success': False, 'error': 'Turno invalido. Deve ser "Turno A", "Turno B" ou "Turno C"'}), 400
        maquina_id = data['maquina_id']
        leitura_atual = float(data['leitura_atual'])
        data_leitura = datetime.strptime(data.get('data_leitura', hoje().isoformat()), '%Y-%m-%d').date()

        hora_leitura = None
        if data.get('hora_leitura'):
            try:
                hora_leitura = datetime.strptime(data['hora_leitura'], '%H:%M').time()
            except ValueError:
                hora_leitura = agora().time().replace(second=0, microsecond=0)
        else:
            hora_leitura = agora().time().replace(second=0, microsecond=0)

        if _existe_leitura_mesma_data_turno_operacional(maquina_id, data['turno'], data_leitura, hora_leitura):
            return jsonify({
                'success': False,
                'error': f'Já existe leitura lançada para esta máquina no {data["turno"]} na data operacional desta referência ({data_leitura.strftime("%d/%m/%Y")}).'
            }), 400
        
        ultima_leitura = LeituraContador.obter_ultima_leitura(maquina_id)
        
        # Buscar a máquina para obter o contador_inicial
        maquina = Maquina.query.get(maquina_id)
        
        # Criar nova leitura
        nova_leitura = LeituraContador(
            maquina_id=maquina_id,
            leitura_atual=leitura_atual,
            turno=data['turno'],
            data_leitura=data_leitura,
            hora_leitura=hora_leitura,
            observacoes=data.get('observacoes'),
            usuario_id=data.get('usuario_id'),
            gramatura=data.get('gramatura'),
            largura=data.get('largura'),
            tipo_tecido=data.get('tipo_tecido') 
        )
        
        # Calcular produção
        if ultima_leitura:
            nova_leitura.leitura_anterior = ultima_leitura.leitura_atual
            nova_leitura.calcular_producao()
            
            # Validação: leitura atual deve ser maior que a anterior
            if leitura_atual <= float(ultima_leitura.leitura_atual):
                return jsonify({
                    'success': False, 
                    'error': f'Leitura atual ({leitura_atual}) deve ser maior que a leitura anterior ({ultima_leitura.leitura_atual})'
                }), 400
        else:
            # Primeira leitura: usar o contador_inicial da máquina
            contador_inicial = float(maquina.contador_inicial) if maquina and maquina.contador_inicial else 0.0
            nova_leitura.leitura_anterior = contador_inicial
            nova_leitura.producao_metros = leitura_atual - contador_inicial
            # Calcular kg para primeira leitura também
            nova_leitura.calcular_producao_kg()
            
            # Validação: leitura atual deve ser maior que o contador inicial
            if leitura_atual < contador_inicial:
                return jsonify({
                    'success': False, 
                    'error': f'Leitura atual ({leitura_atual}) deve ser maior ou igual ao contador inicial ({contador_inicial})'
                }), 400
        
        db.session.add(nova_leitura)
        db.session.commit()
        
        # Mensagem personalizada baseada no tipo de leitura
        if hasattr(nova_leitura, 'producao_metros') and nova_leitura.producao_metros:
            if hasattr(nova_leitura, 'leitura_anterior') and nova_leitura.leitura_anterior == 0:
                mensagem = f'Primeira leitura registrada com produção: {nova_leitura.producao_metros} metros'
            else:
                mensagem = f'Leitura registrada com sucesso. Produção: {nova_leitura.producao_metros} metros'
        else:
            mensagem = 'Primeira leitura registrada (contador zerado)'
        
        return jsonify({
            'success': True,
            'data': nova_leitura.to_dict(),
            'message': mensagem
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/relatorio-producao', methods=['GET'])
def relatorio_producao_diario():
    """RelatÃ³rio de produÃ§Ã£o diÃ¡ria por mÃ¡quina"""
    try:
        data_inicio = request.args.get('data_inicio', hoje().isoformat())
        data_fim = request.args.get('data_fim', hoje().isoformat())
        maquina_id = request.args.get('maquina_id', type=int)
        query = db.session.query(
            LeituraContador.maquina_id,
            Maquina.nome.label('maquina_nome'),
            LeituraContador.data_leitura,
            func.sum(LeituraContador.producao_metros).label('total_producao'),
            func.count(LeituraContador.id).label('total_leituras')
        ).join(Maquina).filter(
            LeituraContador.data_leitura >= datetime.strptime(data_inicio, '%Y-%m-%d').date(),
            LeituraContador.data_leitura <= datetime.strptime(data_fim, '%Y-%m-%d').date(),
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        )
        
        if maquina_id:
            query = query.filter(LeituraContador.maquina_id == maquina_id)
        
        resultados = query.group_by(
            LeituraContador.maquina_id, 
            Maquina.nome, 
            LeituraContador.data_leitura
        ).order_by(
            LeituraContador.data_leitura.desc(),
            Maquina.nome
        ).all()
        
        relatorio = []
        for resultado in resultados:
            relatorio.append({
                'maquina_id': resultado.maquina_id,
                'maquina_nome': resultado.maquina_nome,
                'data': resultado.data_leitura.isoformat(),
                'total_producao_metros': float(resultado.total_producao) if resultado.total_producao else 0,
                'total_leituras': resultado.total_leituras
            })
        
        return jsonify({
            'success': True,
            'data': relatorio,
            'periodo': {
                'data_inicio': data_inicio,
                'data_fim': data_fim
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/maquinas/<int:id>/status', methods=['PUT'])
def update_maquina_status(id):
    """Atualiza o status de uma máquina (TEC_LEVE, SUPRA ou TEC_BAG)"""
    try:
        setor_param = str(request.args.get('setor') or '').strip().upper()
        if setor_param == 'TEC_LEVE':
            maquina = MaquinaTecLeve.query.get(id)
        elif setor_param == 'SUPRA':
            maquina = MaquinaSupra.query.get(id)
        else:
            maquina = None
        if maquina is None:
            maquina = Maquina.query.get(id)
        if maquina is None:
            maquina = MaquinaTecLeve.query.get(id) or MaquinaSupra.query.get(id)
        if maquina is None:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
        
        data = request.get_json()
        
        if not data or 'status' not in data:
            return jsonify({
                'success': False,
                'error': 'Status é obrigatório'
            }), 400
        
        # Validar status
        status_validos = ['Operando', 'Parada', 'Manutenção']
        if data['status'] not in status_validos:
            return jsonify({
                'success': False,
                'error': f'Status deve ser: {", ".join(status_validos)}'
            }), 400
        
        maquina.status = data['status']
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Status atualizado com sucesso',
            'data': {
                'id': maquina.id,
                'nome': maquina.nome,
                'status': maquina.status
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/maquinas-rafibag', methods=['GET'])
def get_maquinas_rafibag():
    """Listar máquinas RAFIBAG ativas, com filtro opcional por setor"""
    try:
        setor = request.args.get('setor')
        incluir_inativas = request.args.get('incluir_inativas', 'false').lower() == 'true'
        
        query = MaquinaRafibag.query
        
        if setor:
            # Filtrar máquinas por setor (case-insensitive e parcial)
            # Usa ILIKE para case-insensitive e % para partial match
            query = query.filter(MaquinaRafibag.setor.ilike(f'%{setor}%'))
        
        if not incluir_inativas:
            query = query.filter(MaquinaRafibag.ativo == True)
        
        maquinas = query.all()
        
        return jsonify({'success': True, 'data': [maquina.to_dict() for maquina in maquinas]})
    except Exception as e:
        print(f"[ERRO] get_maquinas_rafibag: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/maquinas-rafibag', methods=['POST'])
def create_maquina_rafibag():
    try:
        data = request.get_json() or {}

        if not data.get('codigo'):
            return jsonify({'success': False, 'error': 'Código é obrigatório'}), 400
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400

        if MaquinaRafibag.query.filter_by(codigo=data['codigo']).first():
            return jsonify({'success': False, 'error': 'Código já existe'}), 400

        maquina = MaquinaRafibag(
            codigo=data['codigo'],
            nome=data['nome'],
            status=data.get('status', 'Operando'),
            setor=data.get('setor'),
            ativo=data.get('ativo', True)  # Default True se não especificado
        )

        db.session.add(maquina)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': maquina.to_dict(),
            'message': 'Máquina Rafibag criada com sucesso'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/maquinas-rafibag/<int:maquina_id>', methods=['GET'])
def get_maquina_rafibag(maquina_id):
    try:
        maquina = MaquinaRafibag.query.get_or_404(maquina_id)
        return jsonify({'success': True, 'data': maquina.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/maquinas-rafibag/<int:maquina_id>', methods=['PUT'])
def update_maquina_rafibag(maquina_id):
    try:
        maquina = MaquinaRafibag.query.get_or_404(maquina_id)
        data = request.get_json() or {}

        if 'codigo' in data and data['codigo'] != maquina.codigo:
            if MaquinaRafibag.query.filter_by(codigo=data['codigo']).first():
                return jsonify({'success': False, 'error': 'Código já existe'}), 400
            maquina.codigo = data['codigo']

        if 'nome' in data:
            if not data['nome']:
                return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
            maquina.nome = data['nome']

        if 'status' in data:
            maquina.status = data['status']
        
        if 'setor' in data:
            maquina.setor = data['setor'] if data['setor'] else None

        db.session.commit()

        return jsonify({
            'success': True,
            'data': maquina.to_dict(),
            'message': 'Máquina Rafibag atualizada com sucesso'
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/maquinas-rafibag/<int:maquina_id>', methods=['DELETE'])
def delete_maquina_rafibag(maquina_id):
    """Inativa máquina Rafibag (soft delete)"""
    try:
        maquina = MaquinaRafibag.query.get_or_404(maquina_id)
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
            'error': str(e)
        }), 500


@producao_bp.route('/maquinas-rafibag/<int:id>/status', methods=['PUT'])
def update_maquina_rafibag_status(id):
    try:
        maquina = MaquinaRafibag.query.get_or_404(id)
        data = request.get_json() or {}

        if 'status' not in data:
            return jsonify({'success': False, 'error': 'Status é obrigatório'}), 400

        status_validos = ['Operando', 'Parada', 'Manutenção']
        if data['status'] not in status_validos:
            return jsonify({'success': False, 'error': f'Status deve ser: {", ".join(status_validos)}'}), 400

        maquina.status = data['status']
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Status atualizado com sucesso',
            'data': {'id': maquina.id, 'nome': maquina.nome, 'status': maquina.status}
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Rotas compatÃ­veis com o frontend
@producao_bp.route('/leituras', methods=['GET'])
def get_leituras():
    """Listar leituras do contador (compatível com frontend)"""
    try:
        limit = request.args.get('limit', 10, type=int)
        maquina_id = request.args.get('maquina_id', type=int)
        funcionario_id = request.args.get('funcionario_id', type=str)
        setor = request.args.get('setor', type=str)

        # TEC_LEVE e SUPRA usam tabelas exclusivas.
        if setor and setor.upper() == 'TEC_LEVE':
            query = LeituraContadorTecLeve.query
            if maquina_id:
                query = query.filter(LeituraContadorTecLeve.maquina_id == maquina_id)
            if funcionario_id:
                query = query.filter(LeituraContadorTecLeve.funcionario == funcionario_id)
            leituras = query.order_by(
                LeituraContadorTecLeve.data_leitura.desc(),
                LeituraContadorTecLeve.data_hora_registro.desc()
            ).limit(limit).all()
        elif setor and setor.upper() == 'SUPRA':
            query = LeituraContadorSupra.query
            if maquina_id:
                query = query.filter(LeituraContadorSupra.maquina_id == maquina_id)
            if funcionario_id:
                query = query.filter(LeituraContadorSupra.funcionario == funcionario_id)
            leituras = query.order_by(
                LeituraContadorSupra.data_leitura.desc(),
                LeituraContadorSupra.data_hora_registro.desc()
            ).limit(limit).all()
        else:
            query = LeituraContador.query
            if maquina_id:
                query = query.filter(LeituraContador.maquina_id == maquina_id)
            if funcionario_id:
                query = query.filter(LeituraContador.funcionario == funcionario_id)
            if setor:
                query = query.join(Maquina, LeituraContador.maquina_id == Maquina.id).filter(
                    Maquina.setor.ilike(f'%{setor}%')
                )
            leituras = query.order_by(
                LeituraContador.data_leitura.desc(),
                LeituraContador.data_hora_registro.desc()
            ).limit(limit).all()

        return jsonify({
            'success': True,
            'data': [leitura.to_dict() for leitura in leituras]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/leituras/ultima/<int:maquina_id>', methods=['GET'])
def get_ultima_leitura(maquina_id):
    """Obter última leitura de uma máquina específica ou contador_inicial se não houver leitura"""
    try:
        turno = request.args.get('turno', type=str)
        setor = request.args.get('setor', type=str)

        is_tec_leve = setor and setor.upper() == 'TEC_LEVE'
        is_supra = setor and setor.upper() == 'SUPRA'

        if is_tec_leve:
            # Verificar se a máquina existe em TEC_LEVE; se não, checar pela outra tabela
            maquina_tl = MaquinaTecLeve.query.get(maquina_id)
            if maquina_tl:
                query = LeituraContadorTecLeve.query.filter_by(maquina_id=maquina_id)
                if turno:
                    query = query.filter(LeituraContadorTecLeve.turno == turno)
                ultima_leitura = query.order_by(
                    LeituraContadorTecLeve.data_hora_registro.desc(),
                    LeituraContadorTecLeve.data_leitura.desc(),
                    LeituraContadorTecLeve.hora_leitura.desc(),
                    LeituraContadorTecLeve.id.desc()
                ).first()
                if ultima_leitura:
                    return jsonify({'success': True, 'data': ultima_leitura.to_dict()})
                elif maquina_tl.contador_inicial:
                    return jsonify({
                        'success': True,
                        'data': {
                            'leitura_atual': float(maquina_tl.contador_inicial),
                            'maquina_id': maquina_id,
                            'maquina_nome': maquina_tl.nome,
                            'is_contador_inicial': True,
                            'data_leitura': None,
                            'turno': None
                        },
                        'message': 'Usando contador inicial da máquina'
                    })
                else:
                    return jsonify({'success': True, 'data': None, 'message': 'Nenhuma leitura encontrada'})

        if is_supra:
            maquina_supra = MaquinaSupra.query.get(maquina_id)
            if not maquina_supra:
                return jsonify({'success': False, 'error': 'Máquina SUPRA não encontrada'}), 404
            query = LeituraContadorSupra.query.filter_by(maquina_id=maquina_id)
            if turno:
                query = query.filter(LeituraContadorSupra.turno == turno)
            ultima_leitura = query.order_by(
                LeituraContadorSupra.data_hora_registro.desc(),
                LeituraContadorSupra.data_leitura.desc(),
                LeituraContadorSupra.hora_leitura.desc(),
                LeituraContadorSupra.id.desc()
            ).first()
            if ultima_leitura:
                return jsonify({'success': True, 'data': ultima_leitura.to_dict()})
            if maquina_supra.contador_inicial:
                return jsonify({'success': True, 'data': {'leitura_atual': float(maquina_supra.contador_inicial), 'maquina_id': maquina_id, 'maquina_nome': maquina_supra.nome, 'is_contador_inicial': True, 'data_leitura': None, 'turno': None}})
            return jsonify({'success': True, 'data': None, 'message': 'Nenhuma leitura encontrada'})

        # Tabela padrão TEC_BAG
        query = LeituraContador.query.filter_by(maquina_id=maquina_id)
        if turno:
            query = query.filter(LeituraContador.turno == turno)
        ultima_leitura = query.order_by(
            LeituraContador.data_hora_registro.desc(),
            LeituraContador.data_leitura.desc(),
            LeituraContador.hora_leitura.desc(),
            LeituraContador.id.desc()
        ).first()

        if ultima_leitura:
            return jsonify({'success': True, 'data': ultima_leitura.to_dict()})
        else:
            maquina = Maquina.query.get(maquina_id)
            if maquina and maquina.contador_inicial:
                return jsonify({
                    'success': True,
                    'data': {
                        'leitura_atual': float(maquina.contador_inicial),
                        'maquina_id': maquina_id,
                        'maquina_nome': maquina.nome,
                        'is_contador_inicial': True,
                        'data_leitura': None,
                        'turno': None
                    },
                    'message': 'Usando contador inicial da máquina'
                })
            else:
                return jsonify({'success': True, 'data': None, 'message': 'Nenhuma leitura encontrada para esta máquina'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/leituras/ultima-turno/<turno>', methods=['GET'])
def get_ultima_leitura_turno(turno):
    """Obter última leitura de qualquer máquina de um turno específico"""
    try:
        # Buscar última leitura do turno
        ultima_leitura = LeituraContador.query.filter_by(turno=turno)\
            .order_by(
                LeituraContador.data_hora_registro.desc(),
                LeituraContador.data_leitura.desc(),
                LeituraContador.hora_leitura.desc(),
                LeituraContador.id.desc()
            ).first()
        
        if ultima_leitura:
            return jsonify({
                'success': True,
                'data': ultima_leitura.to_dict()
            })
        else:
            return jsonify({
                'success': True,
                'data': None,
                'message': 'Nenhuma leitura encontrada para este turno'
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/leituras', methods=['POST'])
def registrar_leitura():
    """Registrar nova leitura (compatível com frontend)"""
    try:
        data = request.get_json()

        # Validações básicas
        if not data.get('maquina'):
            return jsonify({'success': False, 'error': 'Máquina é obrigatória'}), 400

        if not data.get('leitura_atual'):
            return jsonify({'success': False, 'error': 'Leitura atual é obrigatória'}), 400

        # Descobrir em qual tabela a máquina está (TEC_LEVE tem prioridade se setor informado)
        setor_param = str(data.get('setor') or request.args.get('setor') or '').strip().upper()
        is_tec_leve = setor_param == 'TEC_LEVE'
        is_supra = setor_param == 'SUPRA'

        if is_tec_leve:
            maquina = MaquinaTecLeve.query.get(data['maquina'])
            if not maquina:
                return jsonify({'success': False, 'error': 'Máquina TEC_LEVE não encontrada'}), 404
        elif is_supra:
            maquina = MaquinaSupra.query.get(data['maquina'])
            if not maquina:
                return jsonify({'success': False, 'error': 'Máquina SUPRA não encontrada'}), 404
        else:
            maquina = Maquina.query.get(data['maquina'])
            if not maquina:
                # Fallback: tentar em TEC_LEVE
                maquina = MaquinaTecLeve.query.get(data['maquina'])
                if maquina:
                    is_tec_leve = True
                else:
                    return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404

        data_leitura_valor = datetime.strptime(data['data_leitura'], '%Y-%m-%d').date()
        turno_valor = data.get('turno')
        hora_leitura_raw = data.get('hora_leitura')
        if hora_leitura_raw:
            try:
                hora_leitura_valor = datetime.strptime(hora_leitura_raw, '%H:%M').time()
            except ValueError:
                return jsonify({'success': False, 'error': 'Hora da leitura inválida'}), 400
        else:
            hora_leitura_valor = agora().time().replace(second=0, microsecond=0)

        ModelLeitura = LeituraContadorTecLeve if is_tec_leve else (LeituraContadorSupra if is_supra else LeituraContador)
        if _existe_leitura_mesma_data_turno_operacional(data['maquina'], turno_valor, data_leitura_valor, hora_leitura_valor, ModelLeitura):
            return jsonify({
                'success': False,
                'error': f'Já existe leitura lançada para esta máquina no {turno_valor} na data operacional desta referência ({data_leitura_valor.strftime("%d/%m/%Y")}).'
            }), 400

        # Preparar dados da leitura
        leitura_atual_valor = _parse_decimal_input(data['leitura_atual'])
        if leitura_atual_valor is None:
            return jsonify({'success': False, 'error': 'Leitura atual inválida'}), 400

        # Buscar última leitura na tabela correta
        if is_tec_leve or is_supra:
            ultima_leitura = ModelLeitura.query.filter_by(maquina_id=data['maquina'])\
                .order_by(
                    ModelLeitura.data_hora_registro.desc(),
                    ModelLeitura.data_leitura.desc(),
                    ModelLeitura.hora_leitura.desc(),
                    ModelLeitura.id.desc()
                ).first()
        else:
            ultima_leitura = LeituraContador.query.filter_by(maquina_id=data['maquina'])\
                .order_by(
                    LeituraContador.data_hora_registro.desc(),
                    LeituraContador.data_leitura.desc(),
                    LeituraContador.hora_leitura.desc(),
                    LeituraContador.id.desc()
                ).first()

        # Validação: não permitir leitura menor que a anterior
        if ultima_leitura:
            leitura_anterior_valor = float(ultima_leitura.leitura_atual)

            if leitura_atual_valor <= leitura_anterior_valor:
                return jsonify({
                    'success': False,
                    'error': f'A leitura atual ({leitura_atual_valor:.0f} metros) deve ser maior que a leitura anterior ({leitura_anterior_valor:.0f} metros). Metragem zerada ou negativa não é permitida.'
                }), 400
        else:
            # Primeira leitura - usar contador inicial da máquina
            contador_inicial = float(maquina.contador_inicial) if maquina.contador_inicial else 0

            if leitura_atual_valor <= contador_inicial:
                return jsonify({
                    'success': False,
                    'error': f'A leitura atual ({leitura_atual_valor:.0f} metros) deve ser maior que o contador inicial da máquina ({contador_inicial:.0f} metros). Metragem zerada ou negativa não é permitida.'
                }), 400

        # Processar gramatura e largura
        gramatura_raw = data.get('gramatura')
        gramatura_valor = _parse_decimal_input(gramatura_raw) if gramatura_raw not in [None, ''] else None

        if gramatura_valor is not None and maquina.gramaturas_suportadas:
            suportadas = []
            for item in str(maquina.gramaturas_suportadas).split(','):
                item = item.strip()
                if not item:
                    continue
                try:
                    suportadas.append(float(item.replace(',', '.')))
                except ValueError:
                    continue

            if suportadas and not any(_gramatura_equivalente(gramatura_valor, s) for s in suportadas):
                lista_suportada = ', '.join(str(s).replace('.', ',') for s in suportadas)
                gramatura_informada = str(gramatura_valor).replace('.', ',')
                return jsonify({
                    'success': False,
                    'error': f'Gramatura {gramatura_informada} não é suportada para esta máquina. Suportadas: {lista_suportada}.'
                }), 400

        largura_raw = data.get('largura')
        largura_valor = _parse_decimal_input(largura_raw) if largura_raw not in [None, ''] else None

        em_treinamento_raw = data.get('em_treinamento', False)
        if isinstance(em_treinamento_raw, bool):
            em_treinamento_valor = em_treinamento_raw
        else:
            em_treinamento_valor = str(em_treinamento_raw).strip().lower() in ['1', 'true', 't', 'sim', 'yes', 'on']
        
        # Garantir que tipo_tecido seja preenchido - usar tipo da máquina se não fornecido
        tipo_tecido = data.get('tipo_tecido')
        if not tipo_tecido and maquina and maquina.tipo_maquina:
            tipo_tecido = maquina.tipo_maquina
        
        # Criar dados da leitura
        leitura_data = {
            'maquina_id': data['maquina'],
            'data_leitura': data_leitura_valor,
            'hora_leitura': hora_leitura_valor,
            'leitura_atual': leitura_atual_valor,
            'turno': turno_valor,
            'funcionario': data.get('funcionario'),
            'urdumeiro': data.get('urdumeiro'),
            'coringa': data.get('coringa'),
            'observacoes': data.get('observacoes'),
            'gramatura': gramatura_valor,
            'largura': largura_valor,
            'tipo_tecido': tipo_tecido,
            'em_treinamento': em_treinamento_valor
        }

        # Calcular produção
        if ultima_leitura:
            leitura_data['leitura_anterior'] = float(ultima_leitura.leitura_atual)
            leitura_data['producao_metros'] = leitura_atual_valor - leitura_data['leitura_anterior']
        else:
            # Primeira leitura - calcular produção desde o contador inicial
            contador_inicial = float(maquina.contador_inicial) if maquina.contador_inicial else 0
            leitura_data['leitura_anterior'] = contador_inicial
            leitura_data['producao_metros'] = leitura_atual_valor - contador_inicial

        # Regras de negócio: produção por lançamento deve ser > 0 e <= 800 metros
        producao_metros = float(leitura_data.get('producao_metros') or 0)
        if producao_metros <= 0:
            return jsonify({
                'success': False,
                'error': 'Não é permitido lançar metragem zerada ou negativa.'
            }), 400

        if producao_metros > 800:
            return jsonify({
                'success': False,
                'error': f'Não é permitido lançar mais de 800 metros por turno. Valor informado: {producao_metros:.0f} metros.'
            }), 400

        # Criar nova leitura (tabela correta)
        nova_leitura = ModelLeitura(**leitura_data)

        # Calcular produção em kg
        nova_leitura.calcular_producao_kg()
        
        # Calcular meta de produção
        nova_leitura.calcular_meta_producao(maquina)
        
        db.session.add(nova_leitura)
        db.session.commit()

        mensagem = 'Leitura registrada com sucesso'
        if nova_leitura.producao_metros:
            mensagem += f' - Produção: {nova_leitura.producao_metros:.0f} metros'
        if nova_leitura.meta_producao_metros:
            percentual = (nova_leitura.producao_metros / nova_leitura.meta_producao_metros * 100) if nova_leitura.meta_producao_metros > 0 else 0
            mensagem += f' ({percentual:.1f}% da meta)'
        
        return jsonify({
            'success': True,
            'data': nova_leitura.to_dict(),
            'message': mensagem
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/leituras/historico', methods=['GET'])
def get_historico_leituras():
    """Buscar histórico completo de leituras com filtros"""
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        maquina_id = request.args.get('maquina_id', type=int)
        funcionario_id = request.args.get('funcionario_id', type=int)
        turno = request.args.get('turno')
        tipo_tecido = request.args.get('tipo_tecido')
        ordenacao = request.args.get('ordenacao', 'data_desc')
        setor = request.args.get('setor')
        funcoes_permitidas = ['coringa', 'tecelao', 'tecelão']

        is_tec_leve = setor and setor.upper() == 'TEC_LEVE'

        if is_tec_leve:
            # Query sobre a tabela exclusiva TEC_LEVE
            query = db.session.query(
                LeituraContadorTecLeve,
                MaquinaTecLeve.nome.label('maquina_nome'),
                MaquinaTecLeve.codigo.label('maquina_codigo')
            ).join(
                MaquinaTecLeve, MaquinaTecLeve.id == LeituraContadorTecLeve.maquina_id
            ).join(
                Funcionario, Funcionario.id == func.cast(LeituraContadorTecLeve.funcionario, db.Integer)
            ).filter(
                func.lower(Funcionario.funcao).in_(funcoes_permitidas)
            )

            if data_inicio:
                query = query.filter(LeituraContadorTecLeve.data_leitura >= data_inicio)
            if data_fim:
                query = query.filter(LeituraContadorTecLeve.data_leitura <= data_fim)
            if maquina_id:
                query = query.filter(LeituraContadorTecLeve.maquina_id == maquina_id)
            if funcionario_id:
                query = query.filter(LeituraContadorTecLeve.funcionario == str(funcionario_id))
            if turno:
                query = query.filter(LeituraContadorTecLeve.turno == turno)
            if tipo_tecido:
                query = query.filter(LeituraContadorTecLeve.tipo_tecido == tipo_tecido)

            if ordenacao == 'data_desc':
                query = query.order_by(LeituraContadorTecLeve.data_leitura.desc(), LeituraContadorTecLeve.hora_leitura.desc(), LeituraContadorTecLeve.id.desc())
            elif ordenacao == 'data_asc':
                query = query.order_by(LeituraContadorTecLeve.data_leitura.asc(), LeituraContadorTecLeve.hora_leitura.asc(), LeituraContadorTecLeve.id.asc())
            elif ordenacao == 'producao_desc':
                query = query.order_by(LeituraContadorTecLeve.producao_metros.desc())
            elif ordenacao == 'producao_asc':
                query = query.order_by(LeituraContadorTecLeve.producao_metros.asc())

        else:
            # Query padrão TEC_BAG
            query = db.session.query(
                LeituraContador,
                Maquina.nome.label('maquina_nome'),
                Maquina.codigo.label('maquina_codigo')
            ).join(
                Maquina, Maquina.id == LeituraContador.maquina_id
            ).join(
                Funcionario, Funcionario.id == func.cast(LeituraContador.funcionario, db.Integer)
            ).filter(
                func.lower(Funcionario.funcao).in_(funcoes_permitidas)
            )

            if data_inicio:
                query = query.filter(LeituraContador.data_leitura >= data_inicio)
            if data_fim:
                query = query.filter(LeituraContador.data_leitura <= data_fim)
            if maquina_id:
                query = query.filter(LeituraContador.maquina_id == maquina_id)
            if funcionario_id:
                query = query.filter(LeituraContador.funcionario == str(funcionario_id))
            if turno:
                query = query.filter(LeituraContador.turno == turno)
            if tipo_tecido:
                query = query.filter(LeituraContador.tipo_tecido == tipo_tecido)
            if setor:
                query = query.filter(Maquina.setor.ilike(f'%{setor}%'))

            if ordenacao == 'data_desc':
                query = query.order_by(LeituraContador.data_leitura.desc(), LeituraContador.hora_leitura.desc(), LeituraContador.id.desc())
            elif ordenacao == 'data_asc':
                query = query.order_by(LeituraContador.data_leitura.asc(), LeituraContador.hora_leitura.asc(), LeituraContador.id.asc())
            elif ordenacao == 'producao_desc':
                query = query.order_by(LeituraContador.producao_metros.desc())
            elif ordenacao == 'producao_asc':
                query = query.order_by(LeituraContador.producao_metros.asc())

        resultados = query.all()

        # Buscar nomes dos funcionários
        funcionarios_dict = {}
        funcionario_ids = []
        for leitura, _, _ in resultados:
            if leitura.funcionario:
                try:
                    funcionario_ids.append(int(leitura.funcionario))
                except (ValueError, AttributeError):
                    pass
        if funcionario_ids:
            funcionarios = Funcionario.query.filter(Funcionario.id.in_(funcionario_ids)).all()
            funcionarios_dict = {str(f.id): f.nome_completo for f in funcionarios}

        leituras_formatadas = []
        for leitura, maquina_nome, maquina_codigo in resultados:
            leitura_dict = leitura.to_dict()
            leitura_dict['maquina_nome'] = f"{maquina_codigo} - {maquina_nome}" if maquina_codigo and maquina_nome else maquina_nome
            leitura_dict['operador_nome'] = funcionarios_dict.get(leitura.funcionario, f"ID: {leitura.funcionario}")
            leituras_formatadas.append(leitura_dict)

        return jsonify({
            'success': True,
            'data': leituras_formatadas,
            'total': len(leituras_formatadas)
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Rotas para cÃ¡lculo de capacidade
@producao_bp.route('/maquinas/<int:maquina_id>/capacidade/calcular', methods=['POST'])
def calcular_capacidade_customizada(maquina_id):
    """Calcula capacidade da mÃ¡quina com parÃ¢metros customizados"""
    try:
        data = request.get_json()
        maquina = Maquina.query.get_or_404(maquina_id)
        
        # ParÃ¢metros do request ou da mÃ¡quina
        velocidade = data.get('velocidade_operacional', maquina.velocidade_operacional)
        largura = data.get('largura_util', maquina.largura_util)
        eficiencia = data.get('eficiencia', maquina.eficiencia_padrao)
        gramatura = data.get('gramatura')  # ObrigatÃ³rio
        
        if not all([velocidade, largura, eficiencia, gramatura]):
            return jsonify({
                'success': False,
                'error': 'ParÃ¢metros insuficientes: velocidade_operacional, largura_util, eficiencia, gramatura'
            }), 400
            
        # Calculo da capacidade em kg/h
        capacidade = (
            float(velocidade) * 
            float(largura) * 
            float(gramatura) * 
            (float(eficiencia) / 100) * 
            60 / 1000
        )
        
        return jsonify({
            'success': True,
            'data': {
                'maquina_id': maquina_id,
                'capacidade_kg_h': round(capacidade, 2),
                'parametros_utilizados': {
                    'velocidade_operacional': float(velocidade),
                    'largura_util': float(largura),
                    'eficiencia_padrao': float(eficiencia),
                    'gramatura': float(gramatura)
                },
                'formula_aplicada': 'velocidade Ã— largura Ã— gramatura Ã— (eficiencia/100) Ã— 60 Ã· 1000'
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/producao/converter-metros-kg', methods=['POST'])
def converter_metros_para_kg():
    """Converte metros lineares de produção para kg baseado na gramatura e largura"""
    try:
        data = request.get_json()
        
        metros = data.get('metros')
        gramatura = data.get('gramatura')  # g/m²
        largura = data.get('largura')  # metros
        
        if not all([metros, gramatura, largura]):
            return jsonify({
                'success': False,
                'error': 'Parâmetros obrigatórios: metros, gramatura, largura'
            }), 400
        
        # Fórmula: metros × gramatura (g/m²) × largura (m) ÷ 1000 = kg
        peso_por_metro = (float(gramatura) * float(largura)) / 1000
        peso_total = peso_por_metro * float(metros)
        
        return jsonify({
            'success': True,
            'data': {
                'metros_lineares': float(metros),
                'gramatura_g_m2': float(gramatura),
                'largura_metros': float(largura),
                'peso_por_metro_kg': round(peso_por_metro, 4),
                'peso_total_kg': round(peso_total, 3),
                'formula_aplicada': f'{metros}m × {gramatura}g/m² × {largura}m ÷ 1000 = {peso_total:.3f}kg'
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def _get_dashboard_tec_leve(data_inicio, data_fim, turno_filter, tipo_tecido, periodo_texto, leitura_model=None, maquina_model=None):
    """Dashboard para setores com tabelas dedicadas de tecelagem."""
    try:
        L = leitura_model or LeituraContadorTecLeve
        M = maquina_model or MaquinaTecLeve

        base_filter = [
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim,
            L.producao_metros.isnot(None),
            L.producao_metros > 0,
            L.producao_metros < 10000
        ]
        if turno_filter:
            base_filter.append(L.turno.ilike(f'%{turno_filter}%'))
        if tipo_tecido:
            base_filter.append(
                L.maquina_id.in_(
                    db.session.query(M.id).filter(M.tipo_maquina.ilike(f'%{tipo_tecido}%'))
                )
            )

        producao_total = db.session.query(func.sum(L.producao_metros)).filter(*base_filter).scalar() or 0

        producao_total_kg_filter = [L.data_leitura >= data_inicio, L.data_leitura <= data_fim, L.producao_kg.isnot(None)]
        if turno_filter:
            producao_total_kg_filter.append(L.turno.ilike(f'%{turno_filter}%'))
        producao_total_kg = db.session.query(func.sum(L.producao_kg)).filter(*producao_total_kg_filter).scalar() or 0

        total_maquinas = M.query.count()
        maquinas_operando = M.query.filter_by(status='Operando').count()

        producao_por_dia = db.session.query(
            L.data_leitura,
            func.sum(L.producao_metros).label('total'),
            func.sum(case((M.tipo_maquina.ilike('%corpo%'), L.producao_metros), else_=0)).label('corpo'),
            func.sum(case((M.tipo_maquina.ilike('%fundo%'), L.producao_metros), else_=0)).label('fundo'),
            func.sum(L.producao_kg).label('kg')
        ).join(M, M.id == L.maquina_id).filter(*base_filter).group_by(L.data_leitura).order_by(L.data_leitura).all()

        producao_por_maquina = db.session.query(
            M.nome, M.tipo_maquina,
            func.sum(L.producao_metros).label('total')
        ).join(L, M.id == L.maquina_id).filter(*base_filter).group_by(M.nome, M.tipo_maquina).order_by(
            func.sum(L.producao_metros).desc()
        ).limit(10).all()

        turno_filter_por_turno = list(base_filter) + ([] if turno_filter else [L.turno.in_(['Turno A', 'Turno B', 'Turno C', 'Comercial', 'Horário Comercial'])])
        if turno_filter:
            turno_filter_por_turno = base_filter
        producao_por_turno = db.session.query(
            L.turno, func.sum(L.producao_metros).label('total')
        ).filter(*turno_filter_por_turno).group_by(L.turno).all()

        meta_total_geral = db.session.query(func.sum(L.meta_producao_metros)).filter(*base_filter).scalar() or 0
        eficiencia_media = (float(producao_total) / float(meta_total_geral) * 100) if meta_total_geral > 0 else 0

        total_leituras = L.query.filter(*[
            L.data_leitura >= data_inicio,
            L.data_leitura <= data_fim
        ] + ([L.turno.ilike(f'%{turno_filter}%')] if turno_filter else [])).count()

        por_maquina_detalhe = db.session.query(
            M.nome, func.sum(L.producao_metros).label('total'),
            func.sum(L.meta_producao_metros).label('meta_total'),
            func.count(L.id).label('leituras'), M.tipo_maquina
        ).join(L, M.id == L.maquina_id).filter(*base_filter).group_by(M.nome, M.tipo_maquina).order_by(
            func.sum(L.producao_metros).desc()
        ).all()

        por_turno_detalhe = db.session.query(
            L.turno, func.sum(L.producao_metros).label('total'),
            func.sum(L.meta_producao_metros).label('meta_total'), func.count(L.id).label('leituras')
        ).filter(*turno_filter_por_turno).group_by(L.turno).all()

        operador_nome_expr = func.coalesce(Funcionario.nome_completo, L.funcionario)
        por_operador_detalhe = db.session.query(
            operador_nome_expr, func.sum(L.producao_metros).label('total'),
            func.sum(L.meta_producao_metros).label('meta_total'), func.count(L.id).label('leituras')
        ).outerjoin(Funcionario, Funcionario.id == func.cast(L.funcionario, db.Integer)
        ).filter(*base_filter).group_by(operador_nome_expr).order_by(func.sum(L.producao_metros).desc()).all()

        por_operador_turno = db.session.query(
            L.turno, operador_nome_expr, func.sum(L.producao_metros).label('total'),
            func.sum(L.meta_producao_metros).label('meta_total'), func.count(L.id).label('leituras')
        ).outerjoin(Funcionario, Funcionario.id == func.cast(L.funcionario, db.Integer)
        ).filter(*base_filter + [L.turno.isnot(None)]).group_by(L.turno, operador_nome_expr).order_by(
            L.turno, func.sum(L.producao_metros).desc()
        ).all()

        por_dia_detalhe = db.session.query(
            L.data_leitura, func.sum(L.producao_metros).label('total'),
            func.sum(L.meta_producao_metros).label('meta_total')
        ).filter(*base_filter).group_by(L.data_leitura).order_by(L.data_leitura).all()

        por_operador_por_data = db.session.query(
            operador_nome_expr, L.data_leitura,
            func.sum(L.producao_metros).label('total'),
            func.sum(L.meta_producao_metros).label('meta_total')
        ).outerjoin(Funcionario, Funcionario.id == func.cast(L.funcionario, db.Integer)
        ).filter(*base_filter + [L.funcionario.isnot(None)]).group_by(operador_nome_expr, L.data_leitura).order_by(
            operador_nome_expr, L.data_leitura
        ).all()

        total_maquinas_periodo = db.session.query(func.count(func.distinct(L.maquina_id))).filter(*base_filter).scalar() or 0
        total_operadores_periodo = db.session.query(func.count(func.distinct(L.funcionario))).filter(
            L.data_leitura >= data_inicio, L.data_leitura <= data_fim,
            L.funcionario.isnot(None)
        ).scalar() or 0

        return jsonify({
            'success': True,
            'data': {
                'producao_total': round(float(producao_total), 2),
                'producao_total_kg': round(float(producao_total_kg), 2),
                'meta_total': round(float(meta_total_geral), 2),
                'eficiencia': round(eficiencia_media, 1),
                'tempo_medio': 8.5,
                'total_maquinas': total_maquinas_periodo,
                'total_operadores': total_operadores_periodo,
                'total_leituras': total_leituras,
                'maquinas': {
                    'total': total_maquinas,
                    'operando': maquinas_operando,
                    'paradas': total_maquinas - maquinas_operando
                },
                'producao_por_dia': [
                    {'data': p[0].isoformat(), 'total': round(float(p[1] or 0), 2),
                     'corpo': round(float(p[2] or 0), 2), 'fundo': round(float(p[3] or 0), 2),
                     'kg': round(float(p[4] or 0), 2)} for p in producao_por_dia
                ],
                'producao_por_maquina': [
                    {'maquina': p[0], 'tipo_maquina': p[1], 'total': round(float(p[2]), 2)} for p in producao_por_maquina
                ],
                'producao_por_turno': [
                    {'turno': p[0] or 'Não definido', 'total': round(float(p[1]), 2)} for p in producao_por_turno
                ],
                'por_maquina': [
                    {'maquina': m[0], 'total': round(float(m[1]), 2), 'meta_total': round(float(m[2] or 0), 2),
                     'leituras': m[3], 'tipo_maquina': m[4]} for m in por_maquina_detalhe
                ],
                'por_turno': [
                    {'turno': t[0], 'total': round(float(t[1]), 2), 'meta_total': round(float(t[2] or 0), 2),
                     'leituras': t[3]} for t in por_turno_detalhe
                ],
                'por_operador': [
                    {'operador': o[0], 'total': round(float(o[1]), 2), 'meta_total': round(float(o[2] or 0), 2),
                     'leituras': o[3]} for o in por_operador_detalhe
                ],
                'por_operador_turno': [
                    {'turno': opt[0], 'operador': opt[1], 'total': round(float(opt[2]), 2),
                     'meta_total': round(float(opt[3] or 0), 2), 'leituras': opt[4]} for opt in por_operador_turno
                ],
                'por_dia': [
                    {'data': d[0].isoformat(), 'total': round(float(d[1]), 2),
                     'meta_total': round(float(d[2] or 0), 2)} for d in por_dia_detalhe
                ],
                'por_operador_por_data': [
                    {'operador': opd[0], 'data': opd[1].isoformat(), 'total': round(float(opd[2]), 2),
                     'meta_total': round(float(opd[3] or 0), 2)} for opd in por_operador_por_data
                ],
                'producao_corpo': 0,
                'producao_fundo': 0,
                'producao_corpo_kg': 0,
                'producao_fundo_kg': 0,
                'periodo': periodo_texto,
                'data_inicio': data_inicio.isoformat(),
                'data_fim': data_fim.isoformat()
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Rotas para Dashboard e Relatórios
@producao_bp.route('/relatorios/dashboard', methods=['GET'])
def get_dashboard_data():
    """Obter dados agregados para o dashboard"""
    try:
        # Log de acesso
        print(f"REQUISIÇÃO DASHBOARD - {agora().strftime('%d/%m/%Y %H:%M:%S')}")
        
        # Parâmetros de período
        data_inicio_param = request.args.get('data_inicio')
        data_fim_param = request.args.get('data_fim')
        dias = request.args.get('dias', type=int)
        tipo_tecido = request.args.get('tipo_tecido', '')  # Filtro por tipo de tecido
        turno_filter = request.args.get('turno', '')  # Filtro por turno
        setor_filter = request.args.get('setor', '')  # Filtro por setor (ex: SUPRA)
        
        print(f"Parâmetros: data_inicio={data_inicio_param}, data_fim={data_fim_param}, dias={dias}, tipo_tecido={tipo_tecido}, turno={turno_filter}")
        
        # Definir período baseado nos parâmetros
        if data_inicio_param and data_fim_param:
            # Período personalizado com datas específicas
            data_inicio = datetime.strptime(data_inicio_param, '%Y-%m-%d').date()
            data_fim = datetime.strptime(data_fim_param, '%Y-%m-%d').date()
            data_limite = datetime.combine(data_inicio, datetime.min.time())
            data_limite_fim = datetime.combine(data_fim, datetime.max.time())
            periodo_texto = f"{data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')}"
            if turno_filter:
                periodo_texto += f" - {turno_filter}"
        else:
            # Período em dias (padrão: 30 dias)
            dias = dias or 30
            data_limite = agora() - timedelta(days=dias)
            data_limite_fim = agora()
            data_inicio = data_limite.date()
            data_fim = agora().date()
            periodo_texto = f"Últimos {dias} dias"
            if turno_filter:
                periodo_texto += f" - {turno_filter}"
        
        # Base query com filtro de período
        # TEC_LEVE e SUPRA usam tabelas exclusivas → delegar para helper
        if setor_filter and setor_filter.upper() == 'TEC_LEVE':
            return _get_dashboard_tec_leve(data_inicio, data_fim, turno_filter, tipo_tecido, periodo_texto)
        if setor_filter and setor_filter.upper() == 'SUPRA':
            return _get_dashboard_tec_leve(
                data_inicio, data_fim, turno_filter, tipo_tecido, periodo_texto,
                leitura_model=LeituraContadorSupra,
                maquina_model=MaquinaSupra
            )

        # Condição reutilizável para filtrar por setor em todos os filtros
        setor_cond = None
        if setor_filter:
            setor_cond = LeituraContador.maquina_id.in_(
                db.session.query(Maquina.id).filter(Maquina.setor.ilike(f'%{setor_filter}%'))
            )

        base_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        
        # Adicionar filtro de turno se fornecido
        if turno_filter:
            base_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        
        # Adicionar filtro de tipo de tecido se fornecido
        if tipo_tecido:
            # Filtrar por tipo de máquina correspondente
            base_filter.append(
                LeituraContador.maquina_id.in_(
                    db.session.query(Maquina.id).filter(Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%'))
                )
            )
        
        # Adicionar filtro de setor se fornecido
        if setor_cond is not None:
            base_filter.append(setor_cond)
        
        # 1. Produção total do período
        producao_total = db.session.query(
            func.sum(LeituraContador.producao_metros)
        ).filter(
            *base_filter,
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).scalar() or 0
        
        print(f"\n Dados carregados do banco de dados:")
        print(f"  - Período: {periodo_texto}")
        print(f"  - Produção total: {float(producao_total):.2f} metros")
        print(f"  - Filtro tipo tecido: {tipo_tecido or 'Nenhum'}")
        print(f"  - Filtro turno: {turno_filter or 'Todos os turnos'}")
        
        # 1b. Produção por tipo (Corpo e Fundo)
        producao_corpo_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000,
            Maquina.tipo_maquina.ilike('%corpo%')
        ]
        if turno_filter:
            producao_corpo_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_corpo_filter.append(setor_cond)
        
        producao_corpo = db.session.query(
            func.sum(LeituraContador.producao_metros)
        ).join(Maquina).filter(*producao_corpo_filter).scalar() or 0
        
        producao_fundo_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000,
            Maquina.tipo_maquina.ilike('%fundo%')
        ]
        if turno_filter:
            producao_fundo_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_fundo_filter.append(setor_cond)
        
        producao_fundo = db.session.query(
            func.sum(LeituraContador.producao_metros)
        ).join(Maquina).filter(*producao_fundo_filter).scalar() or 0
        
        # 1c. Calcular produção em KG (usando o campo producao_kg do banco)
        # Total
        producao_total_kg_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_kg.isnot(None)
        ]
        if turno_filter:
            producao_total_kg_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_total_kg_filter.append(setor_cond)
        
        producao_total_kg = db.session.query(
            func.sum(LeituraContador.producao_kg)
        ).filter(*producao_total_kg_filter).scalar() or 0
        
        # Para Corpo
        producao_corpo_kg_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_kg.isnot(None),
            Maquina.tipo_maquina.ilike('%corpo%')
        ]
        if turno_filter:
            producao_corpo_kg_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_corpo_kg_filter.append(setor_cond)
        
        producao_corpo_kg = db.session.query(
            func.sum(LeituraContador.producao_kg)
        ).join(Maquina).filter(*producao_corpo_kg_filter).scalar() or 0
        
        # Para Fundo
        producao_fundo_kg_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_kg.isnot(None),
            Maquina.tipo_maquina.ilike('%fundo%')
        ]
        if turno_filter:
            producao_fundo_kg_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_fundo_kg_filter.append(setor_cond)
        
        producao_fundo_kg = db.session.query(
            func.sum(LeituraContador.producao_kg)
        ).join(Maquina).filter(*producao_fundo_kg_filter).scalar() or 0
        
        # 2. Número de máquinas ativas
        if setor_filter:
            total_maquinas = Maquina.query.filter(Maquina.setor.ilike(f'%{setor_filter}%')).count()
            maquinas_operando = Maquina.query.filter_by(status='Operando').filter(Maquina.setor.ilike(f'%{setor_filter}%')).count()
        else:
            total_maquinas = Maquina.query.count()
            maquinas_operando = Maquina.query.filter_by(status='Operando').count()
        
        # 3. Produção por dia (período completo selecionado)
        # Usar o período completo do filtro, não limitar a 30 dias
        producao_por_dia_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        if turno_filter:
            producao_por_dia_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_por_dia_filter.append(setor_cond)
        
        producao_por_dia_query = db.session.query(
            LeituraContador.data_leitura,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.sum(
                case(
                    (Maquina.tipo_maquina.ilike('%corpo%'), LeituraContador.producao_metros),
                    else_=0
                )
            ).label('corpo'),
            func.sum(
                case(
                    (Maquina.tipo_maquina.ilike('%fundo%'), LeituraContador.producao_metros),
                    else_=0
                )
            ).label('fundo'),
            func.sum(LeituraContador.producao_kg).label('kg')
        ).join(
            Maquina, Maquina.id == LeituraContador.maquina_id
        ).filter(*producao_por_dia_filter)
        
        # Adicionar filtro de tipo de tecido se fornecido
        if tipo_tecido:
            producao_por_dia_query = producao_por_dia_query.join(Maquina).filter(
                Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )
        
        producao_por_dia = producao_por_dia_query.group_by(
            LeituraContador.data_leitura
        ).order_by(
            LeituraContador.data_leitura
        ).all()
        
        # 4. Produção por máquina (top 10)
        producao_por_maquina_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        if turno_filter:
            producao_por_maquina_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_por_maquina_filter.append(setor_cond)
        
        producao_por_maquina_query = db.session.query(
            Maquina.nome,
            Maquina.tipo_maquina,
            func.sum(LeituraContador.producao_metros).label('total')
        ).join(
            LeituraContador, Maquina.id == LeituraContador.maquina_id
        ).filter(*producao_por_maquina_filter)
        
        # Adicionar filtro de tipo de tecido se fornecido
        if tipo_tecido:
            producao_por_maquina_query = producao_por_maquina_query.filter(
                Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )
        
        producao_por_maquina = producao_por_maquina_query.group_by(
            Maquina.nome, Maquina.tipo_maquina
        ).order_by(
            func.sum(LeituraContador.producao_metros).desc()
        ).limit(10).all()
        
        # 5. Calcular meta_total geral (soma de todas as metas das leituras) ANTES de calcular eficiência
        meta_total_geral = db.session.query(
            func.sum(LeituraContador.meta_producao_metros)
        ).filter(*base_filter).scalar() or 0
        
        # Eficiência geral (calculada em relação às metas cadastradas)
        eficiencia_media = 0
        
        if meta_total_geral > 0:
            # Eficiência real = (produção total / meta total) * 100
            eficiencia_media = (float(producao_total) / float(meta_total_geral)) * 100
        
        # 6. Tempo médio entre leituras (aproximação do tempo de produção)
        tempo_medio = 8.5  # Valor padrão em horas
        total_leituras_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim
        ]
        if turno_filter:
            total_leituras_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            total_leituras_filter.append(setor_cond)
        
        total_leituras = LeituraContador.query.filter(*total_leituras_filter).count()
        
        print(f"  - Total de leituras: {total_leituras}")
        print(f"  - Máquinas operando: {maquinas_operando}/{total_maquinas}")
        
        # 7. Distribuição por turno (apenas Turno A, B e C - excluir Comercial)
        producao_por_turno_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.turno.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        
        # Se filtro de turno específico, filtrar apenas ele, senão mostrar A, B e C
        if turno_filter:
            producao_por_turno_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        else:
            producao_por_turno_filter.append(LeituraContador.turno.in_(['Turno A', 'Turno B', 'Turno C']))
        if setor_cond is not None:
            producao_por_turno_filter.append(setor_cond)
        
        producao_por_turno_query = db.session.query(
            LeituraContador.turno,
            func.sum(LeituraContador.producao_metros).label('total')
        ).filter(*producao_por_turno_filter)
        
        # Adicionar filtro de tipo de tecido se fornecido
        if tipo_tecido:
            producao_por_turno_query = producao_por_turno_query.join(Maquina).filter(
                Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')
            )
        
        producao_por_turno = producao_por_turno_query.group_by(
            LeituraContador.turno
        ).all()
        
        # 8. Dados detalhados por máquina com meta_total
        producao_detalhada_maquina_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        if turno_filter:
            producao_detalhada_maquina_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_detalhada_maquina_filter.append(setor_cond)
        
        producao_detalhada_maquina = db.session.query(
            Maquina.nome,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.sum(LeituraContador.meta_producao_metros).label('meta_total'),
            func.count(LeituraContador.id).label('leituras'),
            Maquina.tipo_maquina
        ).join(
            LeituraContador, Maquina.id == LeituraContador.maquina_id
        ).filter(*producao_detalhada_maquina_filter).group_by(
            Maquina.nome,
            Maquina.tipo_maquina
        ).order_by(
            func.sum(LeituraContador.producao_metros).desc()
        ).all()
        
        # 9. Dados detalhados por turno com meta_total
        producao_detalhada_turno_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.turno.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        
        if turno_filter:
            producao_detalhada_turno_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        else:
            producao_detalhada_turno_filter.append(LeituraContador.turno.in_(['Turno A', 'Turno B', 'Turno C']))
        if setor_cond is not None:
            producao_detalhada_turno_filter.append(setor_cond)
        
        producao_detalhada_turno = db.session.query(
            LeituraContador.turno,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.sum(LeituraContador.meta_producao_metros).label('meta_total'),
            func.count(LeituraContador.id).label('leituras')
        ).filter(*producao_detalhada_turno_filter).group_by(
            LeituraContador.turno
        ).all()
        
        # 10. Dados detalhados por operador com meta_total
        operador_nome_expr = func.coalesce(Funcionario.nome_completo, LeituraContador.funcionario)
        producao_detalhada_operador_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.funcionario.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        if turno_filter:
            producao_detalhada_operador_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_detalhada_operador_filter.append(setor_cond)
        
        producao_detalhada_operador = db.session.query(
            operador_nome_expr,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.sum(LeituraContador.meta_producao_metros).label('meta_total'),
            func.count(LeituraContador.id).label('leituras')
        ).outerjoin(
            Funcionario, Funcionario.id == func.cast(LeituraContador.funcionario, db.Integer)
        ).filter(*producao_detalhada_operador_filter).group_by(
            operador_nome_expr
        ).order_by(
            func.sum(LeituraContador.producao_metros).desc()
        ).all()
        
        # 10B. Dados detalhados por operador E turno (para gráficos separados)
        producao_operador_turno_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.funcionario.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000,
            LeituraContador.turno.isnot(None)
        ]
        if turno_filter:
            producao_operador_turno_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_operador_turno_filter.append(setor_cond)
        
        producao_operador_por_turno = db.session.query(
            LeituraContador.turno,
            operador_nome_expr,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.sum(LeituraContador.meta_producao_metros).label('meta_total'),
            func.count(LeituraContador.id).label('leituras')
        ).outerjoin(
            Funcionario, Funcionario.id == func.cast(LeituraContador.funcionario, db.Integer)
        ).filter(*producao_operador_turno_filter).group_by(
            LeituraContador.turno,
            operador_nome_expr
        ).order_by(
            LeituraContador.turno,
            func.sum(LeituraContador.producao_metros).desc()
        ).all()
        
        # 11. Dados detalhados por dia com meta_total
        producao_detalhada_dia_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        if turno_filter:
            producao_detalhada_dia_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_detalhada_dia_filter.append(setor_cond)
        
        producao_detalhada_dia = db.session.query(
            LeituraContador.data_leitura,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.sum(LeituraContador.meta_producao_metros).label('meta_total')
        ).filter(*producao_detalhada_dia_filter).group_by(
            LeituraContador.data_leitura
        ).order_by(
            LeituraContador.data_leitura
        ).all()
        
        # 12. Dados detalhados por operador por data
        producao_operador_por_data_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.funcionario.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        if turno_filter:
            producao_operador_por_data_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            producao_operador_por_data_filter.append(setor_cond)
        
        producao_operador_por_data = db.session.query(
            operador_nome_expr,
            LeituraContador.data_leitura,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.sum(LeituraContador.meta_producao_metros).label('meta_total')
        ).outerjoin(
            Funcionario, Funcionario.id == func.cast(LeituraContador.funcionario, db.Integer)
        ).filter(*producao_operador_por_data_filter).group_by(
            operador_nome_expr,
            LeituraContador.data_leitura
        ).order_by(
            operador_nome_expr,
            LeituraContador.data_leitura
        ).all()
        
        # Contar máquinas e operadores únicos
        total_maquinas_periodo = db.session.query(
            func.count(func.distinct(LeituraContador.maquina_id))
        ).filter(*base_filter).scalar() or 0
        
        total_operadores_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.funcionario.isnot(None)
        ]
        if turno_filter:
            total_operadores_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        if setor_cond is not None:
            total_operadores_filter.append(setor_cond)
        
        total_operadores_periodo = db.session.query(
            func.count(func.distinct(LeituraContador.funcionario))
        ).filter(*total_operadores_filter).scalar() or 0
        
        return jsonify({
            'success': True,
            'data': {
                'producao_total': round(float(producao_total), 2),
                'producao_total_kg': round(float(producao_total_kg), 2),
                'meta_total': round(float(meta_total_geral), 2),
                'eficiencia': round(eficiencia_media, 1),  # Eficiência real (produção / meta)
                'tempo_medio': round(tempo_medio, 1),
                'total_maquinas': total_maquinas_periodo,
                'total_operadores': total_operadores_periodo,
                'total_leituras': total_leituras,
                'maquinas': {
                    'total': total_maquinas,
                    'operando': maquinas_operando,
                    'paradas': total_maquinas - maquinas_operando
                },
                'producao_por_dia': [
                    {
                        'data': prod[0].isoformat(),
                        'total': round(float(prod[1] or 0), 2),
                        'corpo': round(float(prod[2] or 0), 2),
                        'fundo': round(float(prod[3] or 0), 2),
                        'kg': round(float(prod[4] or 0), 2)
                    } for prod in producao_por_dia
                ],
                'producao_por_maquina': [
                    {
                        'maquina': prod[0],
                        'tipo_maquina': prod[1],
                        'total': round(float(prod[2]), 2)
                    } for prod in producao_por_maquina
                ],
                'producao_por_turno': [
                    {
                        'turno': prod[0] or 'Não definido',
                        'total': round(float(prod[1]), 2)
                    } for prod in producao_por_turno
                ],
                'por_maquina': [
                    {
                        'maquina': m[0],
                        'total': round(float(m[1]), 2),
                        'meta_total': round(float(m[2] or 0), 2),
                        'leituras': m[3],
                        'tipo_maquina': m[4]
                    } for m in producao_detalhada_maquina
                ],
                'por_turno': [
                    {
                        'turno': t[0],
                        'total': round(float(t[1]), 2),
                        'meta_total': round(float(t[2] or 0), 2),
                        'leituras': t[3]
                    } for t in producao_detalhada_turno
                ],
                'por_operador': [
                    {
                        'operador': o[0],
                        'total': round(float(o[1]), 2),
                        'meta_total': round(float(o[2] or 0), 2),
                        'leituras': o[3]
                    } for o in producao_detalhada_operador
                ],
                'por_operador_turno': [
                    {
                        'turno': opt[0],
                        'operador': opt[1],
                        'total': round(float(opt[2]), 2),
                        'meta_total': round(float(opt[3] or 0), 2),
                        'leituras': opt[4]
                    } for opt in producao_operador_por_turno
                ],
                'por_dia': [
                    {
                        'data': d[0].isoformat(),
                        'total': round(float(d[1]), 2),
                        'meta_total': round(float(d[2] or 0), 2)
                    } for d in producao_detalhada_dia
                ],
                'por_operador_por_data': [
                    {
                        'operador': opd[0],
                        'data': opd[1].isoformat(),
                        'total': round(float(opd[2]), 2),
                        'meta_total': round(float(opd[3] or 0), 2)
                    } for opd in producao_operador_por_data
                ],
                'producao_corpo': round(float(producao_corpo), 2),
                'producao_fundo': round(float(producao_fundo), 2),
                'producao_corpo_kg': round(float(producao_corpo_kg), 2),
                'producao_fundo_kg': round(float(producao_fundo_kg), 2),
                'periodo': periodo_texto,
                'data_inicio': data_inicio.isoformat(),
                'data_fim': data_fim.isoformat()
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/relatorios/medias-producao', methods=['GET'])
def get_medias_producao():
    """Obter médias de produção por tear, grupo e mensal"""
    try:
        # Parâmetros de período
        data_inicio_param = request.args.get('data_inicio')
        data_fim_param = request.args.get('data_fim')
        turno_filter = request.args.get('turno', '')
        
        # Definir período
        if data_inicio_param and data_fim_param:
            data_inicio = datetime.strptime(data_inicio_param, '%Y-%m-%d').date()
            data_fim = datetime.strptime(data_fim_param, '%Y-%m-%d').date()
        else:
            # Buscar última data com produção registrada
            ultima_data = db.session.query(
                func.max(LeituraContador.data_leitura)
            ).filter(
                LeituraContador.producao_metros.isnot(None),
                LeituraContador.producao_metros > 0
            ).scalar()
            
            # Se houver filtro de turno, buscar a última data específica desse turno
            if turno_filter:
                ultima_data_turno = db.session.query(
                    func.max(LeituraContador.data_leitura)
                ).filter(
                    LeituraContador.producao_metros.isnot(None),
                    LeituraContador.producao_metros > 0,
                    LeituraContador.turno == turno_filter
                ).scalar()
                if ultima_data_turno:
                    ultima_data = ultima_data_turno
            
            # Usar última data encontrada ou dia atual se não houver dados
            data_inicio = ultima_data if ultima_data else agora().date()
            data_fim = ultima_data if ultima_data else agora().date()
        
        # Definir grupos de teares (pares específicos)
        grupos_teares = {
            '105': 'Grupo 105-106',
            '106': 'Grupo 105-106',
            '107': 'Grupo 107-108',
            '108': 'Grupo 107-108',
            '145': 'Grupo 145-146',
            '146': 'Grupo 145-146',
            '147': 'Tear 147',  # Sem grupo
            '137': 'Grupo 137-138',
            '138': 'Grupo 137-138',
            '139': 'Grupo 139-140',
            '140': 'Grupo 139-140',
            '141': 'Grupo 141-142',
            '142': 'Grupo 141-142',
            '143': 'Grupo 143-144',
            '144': 'Grupo 143-144',
            '148': 'Grupo 148-149',
            '149': 'Grupo 148-149',
            '150': 'Grupo 150-151',
            '151': 'Grupo 150-151',
            '152': 'Grupo 152-153',
            '153': 'Grupo 152-153',
            '154': 'Grupo 154-155',
            '155': 'Grupo 154-155',
            '156': 'Grupo 156-157',
            '157': 'Grupo 156-157',
            '158': 'Grupo 158-159',
            '159': 'Grupo 158-159',
            '160': 'Grupo 160-161',
            '161': 'Grupo 160-161'
        }
        
        # Buscar todas as máquinas que estão no dicionário
        teares_nomes = list(grupos_teares.keys())
        teares_nomes_completos = [f"TEAR {n}" for n in teares_nomes]  # Formato: TEAR 105, TEAR 106, etc.
        
        todas_maquinas = db.session.query(
            Maquina.id,
            Maquina.nome,
            Maquina.tipo_maquina
        ).filter(Maquina.nome.in_(teares_nomes_completos)).all()
        
        # Criar mapeamento: número do tear -> info da máquina
        # Ex: '105' -> {'id': 3, 'tipo': 'FUNDO 100', 'nome_completo': 'TEAR 105'}
        maquina_map = {}
        for m in todas_maquinas:
            numero_tear = m.nome.replace('TEAR ', '')  # 'TEAR 105' -> '105'
            maquina_map[numero_tear] = {
                'id': m.id, 
                'tipo': m.tipo_maquina, 
                'nome_completo': m.nome
            }
        
        # Obter lista de IDs de máquinas para filtrar
        maquina_ids = [info['id'] for info in maquina_map.values()]
        
        # Buscar leituras de produção do período usando IDs (incluindo meta para calcular eficiência)
        leituras_query = db.session.query(
            Maquina.nome.label('tear'),
            LeituraContador.producao_metros,
            LeituraContador.meta_producao_metros
        ).join(
            LeituraContador, Maquina.id == LeituraContador.maquina_id
        ).filter(
            Maquina.id.in_(maquina_ids),
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.meta_producao_metros.isnot(None),
            LeituraContador.meta_producao_metros > 0
        )
        
        if turno_filter:
            leituras_query = leituras_query.filter(
                LeituraContador.turno == turno_filter
            )
        
        leituras = leituras_query.all()
        
        # Calcular médias de eficiência por tear
        tear_dados = {}
        for leitura in leituras:
            # Normalizar nome do tear: 'TEAR 105' -> '105'
            tear_nome_original = leitura.tear
            tear_nome = tear_nome_original.replace('TEAR ', '')
            
            # Calcular eficiência desta leitura (%)
            eficiencia = (leitura.producao_metros / leitura.meta_producao_metros) * 100 if leitura.meta_producao_metros > 0 else 0
            
            if tear_nome not in tear_dados:
                tear_dados[tear_nome] = {
                    'total_eficiencia': 0,
                    'total_leituras': 0
                }
            tear_dados[tear_nome]['total_eficiencia'] += eficiencia
            tear_dados[tear_nome]['total_leituras'] += 1
        
        # Calcular médias de eficiência por grupo
        grupos_dados = {}
        # Inicializar todos os grupos únicos (mesmo vazios)
        grupos_unicos = set(grupos_teares.values())
        for grupo in grupos_unicos:
            grupos_dados[grupo] = {
                'total_eficiencia': 0,
                'total_leituras': 0,
                'teares': set()
            }
        
        # Adicionar dados das leituras
        for leitura in leituras:
            # Normalizar nome do tear: 'TEAR 105' -> '105'
            tear_nome_original = leitura.tear
            tear_nome = tear_nome_original.replace('TEAR ', '')
            grupo = grupos_teares.get(tear_nome, None)
            
            # Calcular eficiência desta leitura (%)
            eficiencia = (leitura.producao_metros / leitura.meta_producao_metros) * 100 if leitura.meta_producao_metros > 0 else 0
            
            if grupo:
                grupos_dados[grupo]['total_eficiencia'] += eficiencia
                grupos_dados[grupo]['total_leituras'] += 1
                grupos_dados[grupo]['teares'].add(tear_nome)
        
        # Formatar médias por grupo
        medias_grupo_data = []
        for grupo, dados in grupos_dados.items():
            media_grupo = dados['total_eficiencia'] / dados['total_leituras'] if dados['total_leituras'] > 0 else 0
            medias_grupo_data.append({
                'grupo': grupo,
                'media_grupo': round(float(media_grupo), 2),
                'total_eficiencia': round(float(dados['total_eficiencia']), 2),
                'total_teares': len(dados['teares'])
            })
        
        # Calcular média mensal de eficiência (últimos 30 dias) dos teares específicos
        data_inicio_mensal = agora().date() - timedelta(days=30)
        data_fim_mensal = agora().date()
        
        # Buscar leituras mensais com meta para calcular eficiência por tear
        leituras_mensais_query = db.session.query(
            Maquina.nome.label('tear'),
            LeituraContador.producao_metros,
            LeituraContador.meta_producao_metros
        ).join(
            Maquina, Maquina.id == LeituraContador.maquina_id
        ).filter(
            LeituraContador.maquina_id.in_(maquina_ids),  # Apenas teares dos grupos
            LeituraContador.data_leitura >= data_inicio_mensal,
            LeituraContador.data_leitura <= data_fim_mensal,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.meta_producao_metros.isnot(None),
            LeituraContador.meta_producao_metros > 0
        )
        
        if turno_filter:
            leituras_mensais_query = leituras_mensais_query.filter(
                LeituraContador.turno == turno_filter
            )
        
        leituras_mensais = leituras_mensais_query.all()
        
        # Calcular eficiência média mensal por tear
        tear_mensal_dados = {}
        total_eficiencia_mensal = 0
        total_leituras_mensais = len(leituras_mensais)
        
        for leitura_mensal in leituras_mensais:
            eficiencia = (leitura_mensal.producao_metros / leitura_mensal.meta_producao_metros) * 100 if leitura_mensal.meta_producao_metros > 0 else 0
            total_eficiencia_mensal += eficiencia
            tear_num = leitura_mensal.tear.replace('TEAR ', '')
            if tear_num not in tear_mensal_dados:
                tear_mensal_dados[tear_num] = {'total_eficiencia': 0, 'total_leituras': 0}
            tear_mensal_dados[tear_num]['total_eficiencia'] += eficiencia
            tear_mensal_dados[tear_num]['total_leituras'] += 1
        
        media_mensal_eficiencia = total_eficiencia_mensal / total_leituras_mensais if total_leituras_mensais > 0 else 0
        
        # Formatar dados dos teares com seus grupos - INCLUIR TODOS OS TEARES
        medias_tear_data = []
        teares_ordenados = sorted(teares_nomes, key=lambda x: int(x) if x.isdigit() else 999)
        
        for tear_nome in teares_ordenados:
            # Buscar dados do tear (se houver produção)
            dados_tear = tear_dados.get(tear_nome, {'total_eficiencia': 0, 'total_leituras': 0})
            media_diaria = dados_tear['total_eficiencia'] / dados_tear['total_leituras'] if dados_tear['total_leituras'] > 0 else 0
            
            # Buscar informações da máquina
            maquina_info = maquina_map.get(tear_nome, {'tipo': 'Desconhecido'})
            grupo_do_tear = grupos_teares.get(tear_nome, None)
            
            medias_tear_data.append({
                'tear': tear_nome,
                'tipo_maquina': maquina_info['tipo'],
                'grupo': grupo_do_tear,
                'media_diaria': round(float(media_diaria), 2),
                'total_eficiencia': round(float(dados_tear['total_eficiencia']), 2),
                'total_leituras': dados_tear['total_leituras']
            })
        
        # Formatar média mensal por tear como lista
        media_mensal_data = []
        for tear_nome in teares_ordenados:
            dados_m = tear_mensal_dados.get(tear_nome, {'total_eficiencia': 0, 'total_leituras': 0})
            media_m = dados_m['total_eficiencia'] / dados_m['total_leituras'] if dados_m['total_leituras'] > 0 else 0
            media_mensal_data.append({
                'tear': tear_nome,
                'media_mensal': round(float(media_m), 2),
                'total_leituras': dados_m['total_leituras']
            })
        
        return jsonify({
            'success': True,
            'data': {
                'medias_tear': medias_tear_data,
                'medias_grupo': medias_grupo_data,
                'media_mensal': media_mensal_data,
                'periodo': {
                    'data_inicio': data_inicio.isoformat(),
                    'data_fim': data_fim.isoformat()
                }
            }
        })
        
    except Exception as e:
        print(f"Erro ao buscar médias de produção: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/relatorios/eficiencia-maquinas', methods=['GET'])
def get_eficiencia_maquinas():
    """Obter dados de eficiência por máquina"""
    try:
        # Parâmetros de período
        data_inicio_param = request.args.get('data_inicio')
        data_fim_param = request.args.get('data_fim')
        dias = request.args.get('dias', 30, type=int)
        tipo_tecido = request.args.get('tipo_tecido', '')
        turno_filter = request.args.get('turno', '')  # Filtro por turno
        
        print(f"EFICIÊNCIA - Parâmetros: data_inicio={data_inicio_param}, data_fim={data_fim_param}, turno={turno_filter}")
        
        # Definir período
        if data_inicio_param and data_fim_param:
            data_inicio = datetime.strptime(data_inicio_param, '%Y-%m-%d').date()
            data_fim = datetime.strptime(data_fim_param, '%Y-%m-%d').date()
            # Calcular dias reais entre as datas
            dias_reais = max((data_fim - data_inicio).days, 1)
        else:
            data_fim = agora().date()
            data_inicio = data_fim - timedelta(days=dias)
            dias_reais = dias
        
        # Calcular eficiência por máquina
        resultados = []
        
        # Base query com filtros
        base_filter = [
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ]
        
        # Adicionar filtro de turno se fornecido
        if turno_filter:
            base_filter.append(LeituraContador.turno.ilike(f'%{turno_filter}%'))
        
        # Definir multiplicador de turnos (se filtrar por turno específico, usar 1, senão 3)
        multiplicador_turnos = 1 if turno_filter else 3
        
        # Adicionar filtro de tipo de tecido
        if tipo_tecido:
            maquinas = Maquina.query.filter(Maquina.tipo_maquina.ilike(f'%{tipo_tecido}%')).all()
        else:
            maquinas = Maquina.query.all()
        
        for maquina in maquinas:
            # Produção real em metros
            producao_real = db.session.query(
                func.sum(LeituraContador.producao_metros)
            ).filter(
                LeituraContador.maquina_id == maquina.id,
                *base_filter
            ).scalar() or 0
            
            # Produção real em kg
            producao_kg = db.session.query(
                func.sum(LeituraContador.producao_kg)
            ).filter(
                LeituraContador.maquina_id == maquina.id,
                *base_filter
            ).scalar() or 0
            
            # Calcular meta para o período
            meta_total = db.session.query(
                func.sum(LeituraContador.meta_producao_metros)
            ).filter(
                LeituraContador.maquina_id == maquina.id,
                *base_filter
            ).scalar() or 0
            
            # Eficiência real = (produção real / meta total) * 100
            eficiencia_real = 0
            if meta_total > 0:
                eficiencia_real = (float(producao_real) / float(meta_total)) * 100
            
            # Capacidade teórica (ajustada pelo número de turnos)
            capacidade_teorica = float(maquina.capacidade_turno or 0) * dias_reais * multiplicador_turnos
            
            # Eficiência vs padrão
            eficiencia_vs_padrao = 0
            if capacidade_teorica > 0:
                eficiencia_vs_padrao = (float(producao_real) / float(capacidade_teorica)) * 100
            
            resultados.append({
                'maquina': maquina.nome,
                'codigo': maquina.codigo,
                'tipo_maquina': maquina.tipo_maquina,
                'producao_real': round(float(producao_real), 2),
                'producao_kg': round(float(producao_kg), 2),
                'meta_total': round(float(meta_total), 2),
                'capacidade_teorica': round(float(capacidade_teorica), 2),
                'eficiencia': round(eficiencia_real, 1),  # Eficiência real (vs meta)
                'eficiencia_vs_padrao': round(eficiencia_vs_padrao, 1),  # Performance vs padrão
                'status': maquina.status
            })
        
        periodo_descricao = f'{data_inicio.isoformat()} a {data_fim.isoformat()}'
        if turno_filter:
            periodo_descricao += f' - {turno_filter}'
        
        print(f"EFICIÊNCIA - Retornando {len(resultados)} máquinas. Turno: {turno_filter or 'Todos'}")
        
        return jsonify({
            'success': True,
            'data': resultados,
            'periodo': periodo_descricao,
            'turno': turno_filter or None
        })
        
    except Exception as e:
        print(f"Erro ao calcular eficiência: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/relatorios/detalhes-turno', methods=['GET'])
def get_detalhes_turno():
    """Obter detalhes de produção por turno"""
    try:
        turno = request.args.get('turno')
        dias = request.args.get('dias', 30, type=int)
        data_inicio_param = request.args.get('data_inicio')
        data_fim_param = request.args.get('data_fim')
        
        if not turno:
            return jsonify({'success': False, 'error': 'Turno não especificado'}), 400
        
        # Calcular período
        if data_inicio_param and data_fim_param:
            data_inicio = datetime.strptime(data_inicio_param, '%Y-%m-%d').date()
            data_fim = datetime.strptime(data_fim_param, '%Y-%m-%d').date()
        else:
            data_fim = agora().date()
            data_inicio = data_fim - timedelta(days=dias)
        
        # 1. Resumo geral do turno
        producao_total = db.session.query(
            func.sum(LeituraContador.producao_metros)
        ).filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).scalar() or 0
        
        total_leituras = LeituraContador.query.filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim
        ).count()
        
        # 2. Produção por máquina
        producao_por_maquina = db.session.query(
            Maquina.nome,
            Maquina.codigo,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.count(LeituraContador.id).label('leituras')
        ).join(
            LeituraContador, Maquina.id == LeituraContador.maquina_id
        ).filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).group_by(
            Maquina.id, Maquina.nome, Maquina.codigo
        ).order_by(
            func.sum(LeituraContador.producao_metros).desc()
        ).all()
        
        # 3. Produção por operador
        producao_por_operador = db.session.query(
            LeituraContador.funcionario,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.count(LeituraContador.id).label('leituras')
        ).filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.funcionario.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).group_by(
            LeituraContador.funcionario
        ).order_by(
            func.sum(LeituraContador.producao_metros).desc()
        ).all()
        
        # 4. Produção por dia
        producao_por_dia = db.session.query(
            LeituraContador.data_leitura,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.count(LeituraContador.id).label('leituras')
        ).filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).group_by(
            LeituraContador.data_leitura
        ).order_by(
            LeituraContador.data_leitura.desc()
        ).all()
        
        # 5. Lista de leituras detalhadas (limitada às últimas 100)
        leituras = db.session.query(
            LeituraContador,
            Maquina.nome.label('maquina_nome')
        ).join(
            Maquina, Maquina.id == LeituraContador.maquina_id
        ).filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim
        ).order_by(
            LeituraContador.data_leitura.desc()
        ).limit(100).all()
        
        # Contar máquinas e operadores únicos
        maquinas_unicas = db.session.query(
            func.count(func.distinct(LeituraContador.maquina_id))
        ).filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim
        ).scalar() or 0
        
        operadores_unicos = db.session.query(
            func.count(func.distinct(LeituraContador.funcionario))
        ).filter(
            LeituraContador.turno == turno,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.funcionario.isnot(None)
        ).scalar() or 0
        
        return jsonify({
            'success': True,
            'data': {
                'turno': turno,
                'resumo': {
                    'producao_total': round(float(producao_total), 2),
                    'total_leituras': total_leituras,
                    'maquinas': maquinas_unicas,
                    'operadores': operadores_unicos
                },
                'por_maquina': [
                    {
                        'nome': m[0],
                        'codigo': m[1],
                        'total': round(float(m[2]), 2),
                        'leituras': m[3]
                    } for m in producao_por_maquina
                ],
                'por_operador': [
                    {
                        'operador': o[0],
                        'total': round(float(o[1]), 2),
                        'leituras': o[2]
                    } for o in producao_por_operador
                ],
                'por_dia': [
                    {
                        'data': d[0].isoformat(),
                        'total': round(float(d[1]), 2),
                        'leituras': d[2]
                    } for d in producao_por_dia
                ],
                'leituras': [
                    {
                        'id': l[0].id,
                        'data': l[0].data_leitura.isoformat(),
                        'hora': l[0].hora_leitura.strftime('%H:%M') if l[0].hora_leitura else '',
                        'maquina': l[1],
                        'operador': l[0].funcionario,
                        'leitura_anterior': float(l[0].leitura_anterior) if l[0].leitura_anterior else 0,
                        'leitura_atual': float(l[0].leitura_atual),
                        'producao': float(l[0].producao_metros) if l[0].producao_metros else 0
                    } for l in leituras
                ],
                'periodo': {
                    'inicio': data_inicio.isoformat(),
                    'fim': data_fim.isoformat()
                }
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/relatorios/detalhes-maquina', methods=['GET'])
def get_detalhes_maquina():
    """Obter detalhes de produção por máquina"""
    try:
        maquina_nome = request.args.get('maquina')
        dias = request.args.get('dias', 30, type=int)
        data_inicio_param = request.args.get('data_inicio')
        data_fim_param = request.args.get('data_fim')
        
        if not maquina_nome:
            return jsonify({'success': False, 'error': 'Máquina não especificada'}), 400
        
        # Buscar máquina
        maquina = Maquina.query.filter_by(nome=maquina_nome).first()
        if not maquina:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
        
        # Calcular período
        if data_inicio_param and data_fim_param:
            data_inicio = datetime.strptime(data_inicio_param, '%Y-%m-%d').date()
            data_fim = datetime.strptime(data_fim_param, '%Y-%m-%d').date()
        else:
            data_fim = agora().date()
            data_inicio = data_fim - timedelta(days=dias)
        
        # Resumo e dados semelhantes ao endpoint de turno
        producao_total = db.session.query(
            func.sum(LeituraContador.producao_metros)
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).scalar() or 0

        producao_total_kg = db.session.query(
            func.sum(LeituraContador.producao_kg)
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_kg.isnot(None)
        ).scalar() or 0

        meta_total_periodo = db.session.query(
            func.sum(LeituraContador.meta_producao_metros)
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).scalar() or 0
        
        total_leituras = LeituraContador.query.filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim
        ).count()
        
        # Produção por turno
        producao_por_turno = db.session.query(
            LeituraContador.turno,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.coalesce(func.sum(LeituraContador.producao_kg), 0).label('total_kg'),
            func.count(LeituraContador.id).label('leituras')
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.turno.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).group_by(
            LeituraContador.turno
        ).order_by(
            func.sum(LeituraContador.producao_metros).desc()
        ).all()
        
        # Produção por operador
        producao_por_operador = db.session.query(
            LeituraContador.funcionario,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.count(LeituraContador.id).label('leituras')
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.funcionario.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).group_by(
            LeituraContador.funcionario
        ).order_by(
            func.sum(LeituraContador.producao_metros).desc()
        ).all()
        
        # Produção por dia
        producao_por_dia = db.session.query(
            LeituraContador.data_leitura,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.coalesce(func.sum(LeituraContador.producao_kg), 0).label('total_kg'),
            func.count(LeituraContador.id).label('leituras')
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).group_by(
            LeituraContador.data_leitura
        ).order_by(
            LeituraContador.data_leitura.desc()
        ).all()

        # Produção por turno em cada dia (para gráfico detalhado por dia/turno)
        # INCLUIR SOMA DAS METAS (mesma lógica do modal de premiações)
        producao_por_turno_dia = db.session.query(
            LeituraContador.data_leitura,
            LeituraContador.turno,
            func.sum(LeituraContador.producao_metros).label('total'),
            func.coalesce(func.sum(LeituraContador.producao_kg), 0).label('total_kg'),
            func.coalesce(func.sum(LeituraContador.meta_producao_metros), 0).label('meta_total'),
            func.count(LeituraContador.id).label('leituras')
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.turno.isnot(None),
            LeituraContador.producao_metros.isnot(None),
            LeituraContador.producao_metros > 0,
            LeituraContador.producao_metros < 10000
        ).group_by(
            LeituraContador.data_leitura,
            LeituraContador.turno
        ).order_by(
            LeituraContador.data_leitura.asc(),
            LeituraContador.turno.asc()
        ).all()
        
        turnos_unicos = db.session.query(
            func.count(func.distinct(LeituraContador.turno))
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.turno.isnot(None)
        ).scalar() or 0
        
        operadores_unicos = db.session.query(
            func.count(func.distinct(LeituraContador.funcionario))
        ).filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim,
            LeituraContador.funcionario.isnot(None)
        ).scalar() or 0

        lancamentos_maquina = LeituraContador.query.filter(
            LeituraContador.maquina_id == maquina.id,
            LeituraContador.data_leitura >= data_inicio,
            LeituraContador.data_leitura <= data_fim
        ).order_by(
            LeituraContador.data_leitura.desc(),
            LeituraContador.hora_leitura.desc(),
            LeituraContador.id.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': {
                'maquina': {
                    'nome': maquina.nome,
                    'codigo': maquina.codigo,
                    'tipo': maquina.tipo_maquina,
                    'status': maquina.status
                },
                'resumo': {
                    'producao_total': round(float(producao_total), 2),
                    'producao_total_kg': round(float(producao_total_kg), 2),
                    'meta_total': round(float(meta_total_periodo), 2),
                    'total_leituras': total_leituras,
                    'turnos': turnos_unicos,
                    'operadores': operadores_unicos
                },
                'por_turno': [
                    {
                        'turno': t[0],
                        'total': round(float(t[1]), 2),
                        'total_kg': round(float(t[2] or 0), 2),
                        'leituras': t[3]
                    } for t in producao_por_turno
                ],
                'por_operador': [
                    {
                        'operador': o[0],
                        'total': round(float(o[1]), 2),
                        'leituras': o[2]
                    } for o in producao_por_operador
                ],
                'por_dia': [
                    {
                        'data': d[0].isoformat(),
                        'total': round(float(d[1]), 2),
                        'total_kg': round(float(d[2] or 0), 2),
                        'leituras': d[3]
                    } for d in producao_por_dia
                ],
                'por_turno_dia': [
                    {
                        'data': td[0].isoformat(),
                        'turno': td[1],
                        'total': round(float(td[2]), 2),
                        'total_kg': round(float(td[3] or 0), 2),
                        'meta_total': round(float(td[4] or 0), 2),
                        'leituras': td[5]
                    } for td in producao_por_turno_dia
                ],
                'lancamentos': [
                    {
                        'id': l.id,
                        'data': l.data_leitura.isoformat() if l.data_leitura else None,
                        'hora': l.hora_leitura.strftime('%H:%M') if l.hora_leitura else '',
                        'turno': l.turno,
                        'operador': l.funcionario,
                        'leitura_anterior': float(l.leitura_anterior) if l.leitura_anterior is not None else 0,
                        'leitura_atual': float(l.leitura_atual) if l.leitura_atual is not None else 0,
                        'producao': float(l.producao_metros) if l.producao_metros is not None else 0,
                        'producao_kg': float(l.producao_kg) if l.producao_kg is not None else 0
                    } for l in lancamentos_maquina
                ],
                'periodo': {
                    'inicio': data_inicio.isoformat(),
                    'fim': data_fim.isoformat()
                }
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================================
# ROTAS PARA PARADAS DE MÁQUINA
# ============================================================================

@producao_bp.route('/paradas', methods=['GET'])
def get_paradas():
    """Listar paradas de máquina com filtros - RAFIBAG (Célula de Corte)"""
    try:
        from sqlalchemy.orm import joinedload
        
        # Parâmetros de paginação
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        
        # Filtros
        maquina_id = request.args.get('maquina_id', type=int)
        data_inicio = request.args.get('data_inicio', type=str)
        data_fim = request.args.get('data_fim', type=str)
        status = request.args.get('status', type=str)
        motivo = request.args.get('motivo', type=str)
        setor = request.args.get('setor', type=str)
        
        # Query base com EAGER LOADING para evitar N+1 queries
        query = ParadaMaquina.query.options(
            joinedload(ParadaMaquina.maquina),
            joinedload(ParadaMaquina.funcionario)
        )
        
        # FILTRO REMOVIDO: Não filtrar mais por setor específico
        # RAFIBAG agora inclui múltiplas células (Célula de Corte, Célula 01, etc.)
        # O JavaScript já busca apenas máquinas de /maquinas-rafibag
        
        # Aplicar filtros
        if maquina_id:
            query = query.filter(ParadaMaquina.maquina_id == maquina_id)
        
        if setor:
            # Filtrar por setor através do relacionamento com a máquina
            query = query.filter(ParadaMaquina.maquina.has(Maquina.setor.ilike(f'%{setor}%')))
        
        if data_inicio:
            query = query.filter(ParadaMaquina.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            query = query.filter(ParadaMaquina.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if status:
            query = query.filter(ParadaMaquina.status == status)
        
        if motivo:
            query = query.filter(ParadaMaquina.motivo == motivo)

        # Ordenar por data e hora mais recentes
        query = query.order_by(ParadaMaquina.data_parada.desc(), ParadaMaquina.hora_inicio.desc())
        
        # Paginação
        paradas_paginadas = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'paradas': [parada.to_dict() for parada in paradas_paginadas.items],
            'page': page,
            'pages': paradas_paginadas.pages,
            'per_page': per_page,
            'total': paradas_paginadas.total
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas/<int:parada_id>', methods=['GET'])
def get_parada(parada_id):
    """Obter detalhes de uma parada específica"""
    try:
        parada = ParadaMaquina.query.get_or_404(parada_id)
        return jsonify({
            'success': True,
            'data': parada.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas', methods=['POST'])
def create_parada():
    """Registrar nova parada de máquina - RAFIBAG (Célula de Corte)"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('maquina_id'):
            return jsonify({'success': False, 'error': 'Máquina é obrigatória'}), 400
        
        if not data.get('data_parada'):
            return jsonify({'success': False, 'error': 'Data da parada é obrigatória'}), 400
        
        if not data.get('hora_inicio'):
            return jsonify({'success': False, 'error': 'Hora de início é obrigatória'}), 400
        
        if not data.get('motivo'):
            return jsonify({'success': False, 'error': 'Motivo da parada é obrigatório'}), 400
        
        # Verificar se a máquina RAFIBAG existe
        maquina = MaquinaRafibag.query.get(data['maquina_id'])
        if not maquina:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
        
        # VALIDAÇÃO REMOVIDA: Não validar mais setor específico
        # RAFIBAG agora inclui múltiplas células (Célula de Corte, Célula 01, etc.)
        # A página RAFIBAG já carrega apenas máquinas de /maquinas-rafibag
        
        # Criar nova parada
        parada = ParadaMaquina(
            setor_id=data.get('setor_id'),
            maquina_id=data['maquina_id'],
            funcionario_id=data.get('funcionario_id'),
            turno=data.get('turno'),
            data_parada=datetime.strptime(data['data_parada'], '%Y-%m-%d').date(),
            hora_inicio=datetime.strptime(data['hora_inicio'], '%H:%M').time(),
            motivo=data['motivo'],
            descricao=data.get('descricao'),
            observacoes=data.get('observacoes'),
            usuario_registro=data.get('usuario_registro', 'Sistema')
        )
        
        # Se há hora de fim, calcular duração e marcar como finalizada
        if data.get('hora_fim'):
            hora_fim = datetime.strptime(data['hora_fim'], '%H:%M').time()
            parada.hora_fim = hora_fim
            
            if data.get('data_fim'):
                data_fim = datetime.strptime(data['data_fim'], '%Y-%m-%d').date()
                inicio = datetime.combine(parada.data_parada, parada.hora_inicio)
                fim = datetime.combine(data_fim, hora_fim)
                if fim < inicio:
                    fim += timedelta(days=1)
                parada.duracao_minutos = int((fim - inicio).total_seconds() / 60)
            else:
                parada.calcular_duracao()
            
            parada.status = 'Finalizada'
        else:
            parada.status = 'Em Andamento'
            # Alterar status da máquina para "Parada" automaticamente
            maquina.status = 'Parada'
        
        db.session.add(parada)
        db.session.flush()
        if parada.status == 'Em Andamento':
            machine_label = maquina.codigo or maquina.nome or 'Máquina'
            stop_message = parada.motivo
            if parada.descricao:
                stop_message += f' - {parada.descricao}'
            create_machine_stop_notifications(
                'rafibag',
                parada.id,
                machine_label,
                stop_message,
                '/manutencao'
            )
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parada registrada com sucesso',
            'data': parada.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas/<int:parada_id>', methods=['PUT'])
def update_parada(parada_id):
    """Atualizar parada de máquina"""
    try:
        parada = ParadaMaquina.query.get_or_404(parada_id)
        data = request.get_json()
        
        # Atualizar campos permitidos
        if 'setor_id' in data:
            parada.setor_id = data['setor_id']

        if 'maquina_id' in data:
            maquina = MaquinaRafibag.query.get(data['maquina_id'])
            if not maquina:
                return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
            parada.maquina_id = data['maquina_id']
        
        if 'funcionario_id' in data:
            parada.funcionario_id = data['funcionario_id']
        
        if 'turno' in data:
            parada.turno = data['turno']
        
        if 'data_parada' in data:
            parada.data_parada = datetime.strptime(data['data_parada'], '%Y-%m-%d').date()
        
        if 'hora_inicio' in data:
            parada.hora_inicio = datetime.strptime(data['hora_inicio'], '%H:%M').time()
        
        if 'hora_fim' in data:
            if data['hora_fim']:
                hora_fim = datetime.strptime(data['hora_fim'], '%H:%M').time()
                parada.hora_fim = hora_fim
                
                if data.get('data_fim'):
                    data_fim = datetime.strptime(data['data_fim'], '%Y-%m-%d').date()
                    inicio = datetime.combine(parada.data_parada, parada.hora_inicio)
                    fim = datetime.combine(data_fim, hora_fim)
                    if fim < inicio:
                        fim += timedelta(days=1)
                    parada.duracao_minutos = int((fim - inicio).total_seconds() / 60)
                else:
                    parada.calcular_duracao()
                
                parada.status = 'Finalizada'
            else:
                parada.hora_fim = None
                parada.duracao_minutos = None
                parada.status = 'Em Andamento'
        
        if 'motivo' in data:
            parada.motivo = data['motivo']
        
        if 'descricao' in data:
            parada.descricao = data['descricao']
        
        if 'observacoes' in data:
            parada.observacoes = data['observacoes']
        
        if 'status' in data:
            parada.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parada atualizada com sucesso',
            'data': parada.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas/<int:parada_id>/finalizar', methods=['PUT'])
def finalizar_parada(parada_id):
    """Finalizar uma parada em andamento"""
    try:
        parada = ParadaMaquina.query.get_or_404(parada_id)
        data = request.get_json()
        
        if parada.status == 'Finalizada':
            return jsonify({'success': False, 'error': 'Parada já finalizada'}), 400
        
        if not data.get('hora_fim'):
            return jsonify({'success': False, 'error': 'Hora de fim é obrigatória'}), 400
        
        parada.hora_fim = datetime.strptime(data['hora_fim'], '%H:%M').time()
        parada.calcular_duracao()
        parada.status = 'Finalizada'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parada finalizada com sucesso',
            'data': parada.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas/<int:parada_id>', methods=['DELETE'])
def delete_parada(parada_id):
    """Inativa parada de máquina (soft delete)"""
    try:
        parada = ParadaMaquina.query.get_or_404(parada_id)
        
        parada.ativo = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parada excluída com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas/ativas', methods=['GET'])
def get_paradas_ativas():
    """Obter paradas em andamento (status Em Andamento) de máquinas que não estão operando"""
    try:
        # Buscar paradas com status 'Em Andamento' e máquinas com status diferente de 'Operando'
        setor = request.args.get('setor', type=str)

        paradas_ativas = ParadaMaquina.query.join(
            Maquina, ParadaMaquina.maquina_id == Maquina.id
        ).filter(
            ParadaMaquina.status == 'Em Andamento',
            Maquina.status != 'Operando'  # Apenas máquinas paradas ou em manutenção
        )

        paradas_ativas = paradas_ativas.order_by(ParadaMaquina.data_parada.desc(), ParadaMaquina.hora_inicio.desc()).all()
        
        # Calcular duração atual para cada parada
        from datetime import datetime, time
        agora = agora()
        
        paradas_data = []
        for parada in paradas_ativas:
            # Calcular duração atual se a parada ainda está em andamento
            if parada.hora_inicio:
                inicio = datetime.combine(parada.data_parada, parada.hora_inicio)
                duracao_atual = int((agora - inicio).total_seconds() / 60)
                
                parada_dict = parada.to_dict()
                parada_dict['duracao_minutos'] = duracao_atual
                paradas_data.append(parada_dict)
        
        return jsonify({
            'success': True,
            'data': paradas_data,
            'total': len(paradas_data)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@producao_bp.route('/paradas/estatisticas', methods=['GET'])
def get_estatisticas_paradas():
    """Obter estatísticas de paradas - RAFIBAG (todas as células)"""
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio', type=str)
        data_fim = request.args.get('data_fim', type=str)
        maquina_id = request.args.get('maquina_id', type=int)
        setor = request.args.get('setor', type=str)
        
        # Query base - SEM FILTRO DE SETOR (tabela paradas_maquina_rafibag já é exclusiva RAFIBAG)
        query = ParadaMaquina.query.join(MaquinaRafibag)
        
        # Aplicar filtros
        if data_inicio:
            query = query.filter(ParadaMaquina.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            query = query.filter(ParadaMaquina.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            query = query.filter(ParadaMaquina.maquina_id == maquina_id)

        # Total de paradas
        total_paradas = query.count()
        
        # Paradas em andamento
        paradas_andamento = query.filter(ParadaMaquina.status == 'Em Andamento').count()
        
        # Paradas finalizadas
        paradas_finalizadas = query.filter(ParadaMaquina.status == 'Finalizada').count()
        
        # Tempo total de paradas (apenas finalizadas)
        tempo_total = db.session.query(func.sum(ParadaMaquina.duracao_minutos))\
            .join(MaquinaRafibag)\
            .filter(ParadaMaquina.status == 'Finalizada')

        if data_inicio:
            tempo_total = tempo_total.filter(ParadaMaquina.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            tempo_total = tempo_total.filter(ParadaMaquina.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            tempo_total = tempo_total.filter(ParadaMaquina.maquina_id == maquina_id)
        
        tempo_total_minutos = tempo_total.scalar() or 0
        
        # Paradas por motivo
        paradas_por_motivo = db.session.query(
            ParadaMaquina.motivo,
            func.count(ParadaMaquina.id).label('quantidade'),
            func.sum(ParadaMaquina.duracao_minutos).label('tempo_total')
        ).join(MaquinaRafibag).filter(ParadaMaquina.status == 'Finalizada')

        if data_inicio:
            paradas_por_motivo = paradas_por_motivo.filter(ParadaMaquina.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            paradas_por_motivo = paradas_por_motivo.filter(ParadaMaquina.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            paradas_por_motivo = paradas_por_motivo.filter(ParadaMaquina.maquina_id == maquina_id)
        
        paradas_por_motivo = paradas_por_motivo.group_by(ParadaMaquina.motivo).all()
        
        # Paradas por máquina
        paradas_por_maquina = db.session.query(
            MaquinaRafibag.nome,
            MaquinaRafibag.codigo,
            func.count(ParadaMaquina.id).label('quantidade'),
            func.sum(ParadaMaquina.duracao_minutos).label('tempo_total')
        ).join(MaquinaRafibag).filter(ParadaMaquina.status == 'Finalizada')

        if data_inicio:
            paradas_por_maquina = paradas_por_maquina.filter(ParadaMaquina.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            paradas_por_maquina = paradas_por_maquina.filter(ParadaMaquina.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            paradas_por_maquina = paradas_por_maquina.filter(ParadaMaquina.maquina_id == maquina_id)
        
        paradas_por_maquina = paradas_por_maquina.group_by(MaquinaRafibag.nome, MaquinaRafibag.codigo)\
            .order_by(func.sum(ParadaMaquina.duracao_minutos).desc()).all()
        
        return jsonify({
            'success': True,
            'data': {
                'resumo': {
                    'total_paradas': total_paradas,
                    'paradas_andamento': paradas_andamento,
                    'paradas_finalizadas': paradas_finalizadas,
                    'tempo_total_minutos': int(tempo_total_minutos),
                    'tempo_total_horas': round(tempo_total_minutos / 60, 2)
                },
                'por_motivo': [
                    {
                        'motivo': m[0],
                        'quantidade': m[1],
                        'tempo_total_minutos': int(m[2]) if m[2] else 0,
                        'tempo_total_horas': round(float(m[2]) / 60, 2) if m[2] else 0
                    } for m in paradas_por_motivo
                ],
                'por_maquina': [
                    {
                        'maquina_nome': m[0],
                        'maquina_codigo': m[1],
                        'quantidade': m[2],
                        'tempo_total_minutos': int(m[3]) if m[3] else 0,
                        'tempo_total_horas': round(float(m[3]) / 60, 2) if m[3] else 0
                    } for m in paradas_por_maquina
                ]
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== ROTAS MTBF/MTTR ====================

@producao_bp.route('/relatorios/mtbf-mttr', methods=['GET'])
def get_mtbf_mttr_report():
    """
    Endpoint para obter relatório completo de MTBF e MTTR
    
    Parâmetros (query string):
        - data_inicio: formato YYYY-MM-DD (opcional, padrão: 30 dias atrás)
        - data_fim: formato YYYY-MM-DD (opcional, padrão: hoje)
        - maquina_id: ID específico da máquina (opcional)
        - tipo_maquina: CORPO 90, CORPO 100, FUNDO, FUNDO 90, FUNDO 100, PAINEL ou AMBOS (opcional)
    
    Retorna:
        JSON com dados de MTBF, MTTR, disponibilidade por máquina e resumo geral
    """
    try:
        from sqlalchemy import and_
        
        # Capturar parâmetros
        data_inicio_str = request.args.get('data_inicio')
        data_fim_str = request.args.get('data_fim')
        maquina_id = request.args.get('maquina_id', type=int)
        tipo_maquina = request.args.get('tipo_maquina')
        setor = request.args.get('setor', type=str)
        
        # Definir período padrão: últimos 30 dias
        if data_fim_str:
            data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d').date()
        else:
            data_fim = agora().date()
        
        if data_inicio_str:
            data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d').date()
        else:
            data_inicio = data_fim - timedelta(days=30)
        
        # Calcular total de horas no período
        delta = (data_fim - data_inicio).days + 1  # +1 para incluir o dia final
        horas_periodo = delta * 24
        
        # Query principal
        query = db.session.query(
            Maquina.id,
            Maquina.codigo,
            Maquina.nome,
            Maquina.tipo_maquina,
            func.count(ParadaMaquina.id).label('numero_falhas'),
            func.sum(ParadaMaquina.duracao_minutos).label('tempo_total_reparo')
        ).outerjoin(
            ParadaMaquina,
            and_(
                ParadaMaquina.maquina_id == Maquina.id,
                ParadaMaquina.status == 'Finalizada',
                ParadaMaquina.motivo.in_(['Manutenção', 'Quebra']),
                ParadaMaquina.data_parada >= data_inicio,
                ParadaMaquina.data_parada <= data_fim
            )
        )
        
        # Aplicar filtros adicionais
        if maquina_id:
            query = query.filter(Maquina.id == maquina_id)
        
        if tipo_maquina:
            query = query.filter(Maquina.tipo_maquina == tipo_maquina)

        query = query.group_by(Maquina.id, Maquina.codigo, Maquina.nome, Maquina.tipo_maquina)
        resultados = query.all()
        
        # Processar dados
        dados_maquinas = []
        soma_mtbf = 0
        soma_mttr = 0
        soma_disp = 0
        total_falhas_sistema = 0
        maquinas_com_dados = 0
        
        for row in resultados:
            numero_falhas = row.numero_falhas or 0
            tempo_reparo_min = row.tempo_total_reparo or 0
            
            # Calcular MTBF (horas)
            if numero_falhas > 0:
                mtbf_horas = horas_periodo / numero_falhas
                mttr_horas = (tempo_reparo_min / 60.0) / numero_falhas
                disponibilidade = (mtbf_horas / (mtbf_horas + mttr_horas)) * 100
                taxa_falha = 1 / mtbf_horas
                
                soma_mtbf += mtbf_horas
                soma_mttr += mttr_horas
                soma_disp += disponibilidade
                maquinas_com_dados += 1
                total_falhas_sistema += numero_falhas
                
                # Classificação
                if disponibilidade >= 98:
                    status_class = 'Excelente'
                    cor = 'success'
                elif disponibilidade >= 95:
                    status_class = 'Ótimo'
                    cor = 'info'
                elif disponibilidade >= 90:
                    status_class = 'Bom'
                    cor = 'warning'
                else:
                    status_class = 'Crítico'
                    cor = 'danger'
            else:
                # Sem falhas no período
                mtbf_horas = None
                mttr_horas = None
                disponibilidade = None
                taxa_falha = None
                status_class = 'Sem Falhas'
                cor = 'success'
            
            dados_maquinas.append({
                'maquina_id': row.id,
                'codigo': row.codigo,
                'nome': row.nome,
                'tipo_maquina': row.tipo_maquina,
                'numero_falhas': numero_falhas,
                'tempo_total_reparo_min': tempo_reparo_min,
                'tempo_total_reparo_horas': round(tempo_reparo_min / 60.0, 2) if tempo_reparo_min else 0,
                'mtbf_horas': round(mtbf_horas, 2) if mtbf_horas else None,
                'mttr_horas': round(mttr_horas, 2) if mttr_horas else None,
                'disponibilidade_percentual': round(disponibilidade, 2) if disponibilidade else None,
                'taxa_falha': round(taxa_falha, 6) if taxa_falha else None,
                'status_classificacao': status_class,
                'cor': cor
            })
        
        # Ordenar por disponibilidade (melhor primeiro)
        dados_maquinas.sort(
            key=lambda x: (x['disponibilidade_percentual'] is None, -(x['disponibilidade_percentual'] or 0))
        )
        
        # Calcular médias gerais
        mtbf_medio = soma_mtbf / maquinas_com_dados if maquinas_com_dados > 0 else 0
        mttr_medio = soma_mttr / maquinas_com_dados if maquinas_com_dados > 0 else 0
        disp_media = soma_disp / maquinas_com_dados if maquinas_com_dados > 0 else 0
        taxa_falha_media = 1 / mtbf_medio if mtbf_medio > 0 else 0
        
        # Calcular período anterior para comparação (mesmo tamanho do período)
        data_inicio_anterior = data_inicio - timedelta(days=delta)
        data_fim_anterior = data_inicio - timedelta(days=1)
        
        # Query para período anterior
        query_anterior = db.session.query(
            func.count(ParadaMaquina.id).label('falhas_anteriores'),
            func.sum(ParadaMaquina.duracao_minutos).label('tempo_anterior')
        ).join(
            Maquina, ParadaMaquina.maquina_id == Maquina.id
        ).filter(
            ParadaMaquina.status == 'Finalizada',
            ParadaMaquina.motivo.in_(['Manutenção', 'Quebra']),
            ParadaMaquina.data_parada >= data_inicio_anterior,
            ParadaMaquina.data_parada <= data_fim_anterior
        )
        
        if maquina_id:
            query_anterior = query_anterior.filter(Maquina.id == maquina_id)
        if tipo_maquina:
            query_anterior = query_anterior.filter(Maquina.tipo_maquina == tipo_maquina)
        resultado_anterior = query_anterior.first()
        falhas_anteriores = resultado_anterior.falhas_anteriores or 0
        tempo_anterior = resultado_anterior.tempo_anterior or 0
        
        # Calcular indicadores do período anterior
        if falhas_anteriores > 0:
            mtbf_anterior = horas_periodo / falhas_anteriores
            mttr_anterior = (tempo_anterior / 60.0) / falhas_anteriores
            disp_anterior = (mtbf_anterior / (mtbf_anterior + mttr_anterior)) * 100
            
            # Calcular variações percentuais
            variacao_mtbf = ((mtbf_medio - mtbf_anterior) / mtbf_anterior * 100) if mtbf_anterior > 0 else 0
            variacao_mttr = ((mttr_medio - mttr_anterior) / mttr_anterior * 100) if mttr_anterior > 0 else 0
            variacao_disp = ((disp_media - disp_anterior) / disp_anterior * 100) if disp_anterior > 0 else 0
            variacao_falhas = ((total_falhas_sistema - falhas_anteriores) / falhas_anteriores * 100) if falhas_anteriores > 0 else 0
        else:
            mtbf_anterior = mttr_anterior = disp_anterior = 0
            variacao_mtbf = variacao_mttr = variacao_disp = variacao_falhas = 0
        
        # Análise de problemas críticos
        maquinas_criticas = [m for m in dados_maquinas if m['disponibilidade_percentual'] and m['disponibilidade_percentual'] < 90]
        maquinas_excelentes = [m for m in dados_maquinas if m['disponibilidade_percentual'] and m['disponibilidade_percentual'] >= 98]
        
        # Análise por tipo de máquina
        analise_tipo = {}
        for row in resultados:
            tipo = row.tipo_maquina
            if tipo not in analise_tipo:
                analise_tipo[tipo] = {'falhas': 0, 'tempo_reparo': 0, 'qtd_maquinas': 0}
            analise_tipo[tipo]['qtd_maquinas'] += 1
            if row.numero_falhas:
                analise_tipo[tipo]['falhas'] += row.numero_falhas
            if row.tempo_total_reparo:
                analise_tipo[tipo]['tempo_reparo'] += row.tempo_total_reparo
        
        # Obter detalhes das falhas mais recentes para análise
        falhas_recentes = db.session.query(
            ParadaMaquina.motivo,
            func.count(ParadaMaquina.id).label('quantidade')
        ).join(
            Maquina, ParadaMaquina.maquina_id == Maquina.id
        ).filter(
            ParadaMaquina.status == 'Finalizada',
            ParadaMaquina.motivo.in_(['Manutenção', 'Quebra']),
            ParadaMaquina.data_parada >= data_inicio,
            ParadaMaquina.data_parada <= data_fim
        )
        
        if maquina_id:
            falhas_recentes = falhas_recentes.filter(Maquina.id == maquina_id)
        if tipo_maquina:
            falhas_recentes = falhas_recentes.filter(Maquina.tipo_maquina == tipo_maquina)
        falhas_recentes = falhas_recentes.group_by(ParadaMaquina.motivo).all()
        
        distribuicao_falhas = {
            'manutencao': 0,
            'quebra': 0
        }
        for falha in falhas_recentes:
            if falha.motivo == 'Manutenção':
                distribuicao_falhas['manutencao'] = falha.quantidade
            elif falha.motivo == 'Quebra':
                distribuicao_falhas['quebra'] = falha.quantidade
        
        # Gerar insights automáticos
        insights = []
        
        # Insight 1: Tendência geral
        if variacao_disp > 0:
            insights.append({
                'tipo': 'positivo',
                'icone': 'fa-arrow-up',
                'titulo': 'Disponibilidade Melhorou',
                'descricao': f'Aumento de {abs(variacao_disp):.1f}% em relação ao período anterior',
                'recomendacao': 'Continue com as práticas atuais de manutenção'
            })
        elif variacao_disp < -5:
            insights.append({
                'tipo': 'alerta',
                'icone': 'fa-exclamation-triangle',
                'titulo': 'Queda na Disponibilidade',
                'descricao': f'Redução de {abs(variacao_disp):.1f}% em relação ao período anterior',
                'recomendacao': 'Investigar causas da deterioração e intensificar manutenção preventiva'
            })
        
        # Insight 2: MTBF
        if mtbf_medio < 100:
            insights.append({
                'tipo': 'critico',
                'icone': 'fa-exclamation-circle',
                'titulo': 'MTBF Crítico',
                'descricao': f'MTBF médio de {mtbf_medio:.1f}h está abaixo do recomendado (>120h)',
                'recomendacao': 'Implementar manutenção preditiva e revisar processos operacionais'
            })
        elif mtbf_medio > 200:
            insights.append({
                'tipo': 'positivo',
                'icone': 'fa-check-circle',
                'titulo': 'MTBF Excelente',
                'descricao': f'MTBF médio de {mtbf_medio:.1f}h indica alta confiabilidade',
                'recomendacao': 'Documentar boas práticas para replicar em outras máquinas'
            })
        
        # Insight 3: MTTR
        if mttr_medio > 6:
            insights.append({
                'tipo': 'alerta',
                'icone': 'fa-clock',
                'titulo': 'MTTR Elevado',
                'descricao': f'Tempo médio de reparo de {mttr_medio:.1f}h está acima do ideal (<4h)',
                'recomendacao': 'Melhorar estoque de peças, treinar equipe e otimizar diagnóstico'
            })
        elif mttr_medio < 2:
            insights.append({
                'tipo': 'positivo',
                'icone': 'fa-bolt',
                'titulo': 'Reparos Rápidos',
                'descricao': f'MTTR de {mttr_medio:.1f}h indica eficiência excelente da manutenção',
                'recomendacao': 'Compartilhar práticas com outras equipes'
            })
        
        # Insight 4: Máquinas críticas
        if len(maquinas_criticas) > 0:
            insights.append({
                'tipo': 'critico',
                'icone': 'fa-tools',
                'titulo': f'{len(maquinas_criticas)} Máquina(s) Crítica(s)',
                'descricao': f'Máquinas com disponibilidade < 90%: {", ".join([m["codigo"] for m in maquinas_criticas[:3]])}',
                'recomendacao': 'Priorizar manutenção profunda e considerar substituição se persistir'
            })
        
        # Insight 5: Tipo de falha predominante
        total_falhas_tipo = distribuicao_falhas['manutencao'] + distribuicao_falhas['quebra']
        if total_falhas_tipo > 0:
            perc_quebras = (distribuicao_falhas['quebra'] / total_falhas_tipo) * 100
            if perc_quebras > 60:
                insights.append({
                    'tipo': 'alerta',
                    'icone': 'fa-wrench',
                    'titulo': 'Predominância de Quebras',
                    'descricao': f'{perc_quebras:.1f}% das falhas são quebras não planejadas',
                    'recomendacao': 'Intensificar manutenção preventiva para reduzir quebras inesperadas'
                })
        
        # Insight 6: Comparação com meta
        meta_disponibilidade = 98.0
        if disp_media >= meta_disponibilidade:
            insights.append({
                'tipo': 'sucesso',
                'icone': 'fa-trophy',
                'titulo': 'Meta Atingida!',
                'descricao': f'Disponibilidade de {disp_media:.1f}% alcançou a meta World Class (≥98%)',
                'recomendacao': 'Manter padrão de excelência e documentar práticas bem-sucedidas'
            })
        else:
            gap = meta_disponibilidade - disp_media
            insights.append({
                'tipo': 'info',
                'icone': 'fa-bullseye',
                'titulo': 'Próximo da Meta',
                'descricao': f'Faltam {gap:.1f}% para atingir a meta World Class de {meta_disponibilidade}%',
                'recomendacao': f'Reduzir MTTR em {(mttr_medio * 0.1):.1f}h ou aumentar MTBF em {(mtbf_medio * 0.05):.1f}h'
            })
        
        # Resposta expandida
        return jsonify({
            'success': True,
            'data': dados_maquinas,
            'resumo': {
                'mtbf_medio': round(mtbf_medio, 2),
                'mttr_medio': round(mttr_medio, 2),
                'disponibilidade_media': round(disp_media, 2),
                'total_falhas': total_falhas_sistema,
                'taxa_falha_media': round(taxa_falha_media, 6),
                'periodo_dias': delta,
                'periodo_horas': horas_periodo,
                'data_inicio': data_inicio.isoformat(),
                'data_fim': data_fim.isoformat(),
                'maquinas_analisadas': len(resultados),
                'maquinas_com_falhas': maquinas_com_dados,
                'maquinas_criticas': len(maquinas_criticas),
                'maquinas_excelentes': len(maquinas_excelentes),
                
                # Comparação com período anterior
                'periodo_anterior': {
                    'mtbf': round(mtbf_anterior, 2),
                    'mttr': round(mttr_anterior, 2),
                    'disponibilidade': round(disp_anterior, 2),
                    'falhas': falhas_anteriores
                },
                'variacoes': {
                    'mtbf': round(variacao_mtbf, 1),
                    'mttr': round(variacao_mttr, 1),
                    'disponibilidade': round(variacao_disp, 1),
                    'falhas': round(variacao_falhas, 1)
                },
                
                # Distribuição de falhas
                'distribuicao_falhas': distribuicao_falhas,
                
                # Análise por tipo de máquina
                'por_tipo': {
                    tipo: {
                        'qtd_maquinas': info['qtd_maquinas'],
                        'total_falhas': info['falhas'],
                        'mtbf_tipo': round(horas_periodo / info['falhas'], 2) if info['falhas'] > 0 else None,
                        'mttr_tipo': round((info['tempo_reparo'] / 60.0) / info['falhas'], 2) if info['falhas'] > 0 else None
                    }
                    for tipo, info in analise_tipo.items()
                }
            },
            'insights': insights
        })
        
    except Exception as e:
        return jsonify({
            'success': False, 
            'error': str(e)
        }), 500


@producao_bp.route('/relatorios/mtbf-mttr/evolucao', methods=['GET'])
def get_mtbf_mttr_evolucao():
    """
    Retorna evolução de MTBF/MTTR ao longo do tempo (mensal)
    
    Parâmetros:
        - meses: número de meses retroativos (padrão: 6)
        - maquina_id: filtrar por máquina específica
    """
    try:
        from collections import defaultdict
        
        meses_retroativos = request.args.get('meses', 6, type=int)
        maquina_id = request.args.get('maquina_id', type=int)
        setor = request.args.get('setor', type=str)
        
        data_inicio = agora() - timedelta(days=30 * meses_retroativos)
        
        # Query base
        query = db.session.query(
            ParadaMaquina.data_parada,
            Maquina.codigo,
            ParadaMaquina.duracao_minutos
        ).join(
            Maquina, ParadaMaquina.maquina_id == Maquina.id
        ).filter(
            ParadaMaquina.status == 'Finalizada',
            ParadaMaquina.motivo.in_(['Manutenção', 'Quebra']),
            ParadaMaquina.data_parada >= data_inicio.date()
        )
        
        if maquina_id:
            query = query.filter(Maquina.id == maquina_id)

        paradas = query.all()
        
        # Agrupar por mês
        periodos = defaultdict(lambda: {'falhas': 0, 'tempo_reparo': 0})
        
        for parada in paradas:
            chave = parada.data_parada.strftime('%Y-%m')
            periodos[chave]['falhas'] += 1
            periodos[chave]['tempo_reparo'] += parada.duracao_minutos
        
        # Calcular MTBF/MTTR por período
        resultados = []
        horas_por_periodo = 720  # 30 dias
        
        for periodo, dados in sorted(periodos.items()):
            falhas = dados['falhas']
            if falhas > 0:
                mtbf = horas_por_periodo / falhas
                mttr = (dados['tempo_reparo'] / 60.0) / falhas
                disp = (mtbf / (mtbf + mttr)) * 100
            else:
                mtbf = mttr = disp = None
            
            resultados.append({
                'periodo': periodo,
                'falhas': falhas,
                'mtbf_horas': round(mtbf, 2) if mtbf else None,
                'mttr_horas': round(mttr, 2) if mttr else None,
                'disponibilidade': round(disp, 2) if disp else None
            })
        
        return jsonify({
            'success': True,
            'data': resultados
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/relatorios/operadores-treinamento', methods=['GET'])
def get_operadores_treinamento():
    """
    Retorna lista de operadores em treinamento com suas métricas de evolução
    """
    try:
        # Funcionários marcados em treinamento no cadastro
        funcionarios_cadastrados = Funcionario.query.filter(
            Funcionario.em_treinamento == True,
            Funcionario.ativo == True
        ).all()

        operadores_por_id = {f.id: f for f in funcionarios_cadastrados}
        operadores_sem_id = {}

        # Complementar com operadores marcados em treinamento nas leituras
        leituras_treinamento = LeituraContador.query.filter(
            LeituraContador.em_treinamento == True,
            LeituraContador.funcionario.isnot(None)
        ).all()

        for leitura in leituras_treinamento:
            valor_funcionario = str(leitura.funcionario).strip()
            if not valor_funcionario:
                continue

            funcionario = None
            if valor_funcionario.isdigit():
                funcionario = Funcionario.query.filter(
                    Funcionario.id == int(valor_funcionario),
                    Funcionario.ativo == True
                ).first()
            else:
                funcionario = Funcionario.query.filter(
                    func.lower(Funcionario.nome_completo) == valor_funcionario.lower(),
                    Funcionario.ativo == True
                ).first()

            if funcionario:
                operadores_por_id[funcionario.id] = funcionario
            elif valor_funcionario.lower() not in operadores_sem_id:
                operadores_sem_id[valor_funcionario.lower()] = {
                    'id': None,
                    'nome_completo': valor_funcionario,
                    'turno': None,
                    'funcao': None,
                    'data_inicio_treinamento': None
                }

        if not operadores_por_id and not operadores_sem_id:
            return jsonify({
                'success': True,
                'data': [],
                'message': 'Nenhum operador em treinamento encontrado'
            })

        operadores_data = []

        operadores_consolidados = list(operadores_por_id.values()) + list(operadores_sem_id.values())

        for funcionario in operadores_consolidados:
            funcionario_id = funcionario.id if hasattr(funcionario, 'id') else None
            funcionario_nome = funcionario.nome_completo if hasattr(funcionario, 'nome_completo') else funcionario.get('nome_completo')
            funcionario_turno = funcionario.turno if hasattr(funcionario, 'turno') else funcionario.get('turno')
            funcionario_funcao = funcionario.funcao if hasattr(funcionario, 'funcao') else funcionario.get('funcao')
            data_inicio_treinamento = (
                funcionario.data_inicio_treinamento if hasattr(funcionario, 'data_inicio_treinamento')
                else funcionario.get('data_inicio_treinamento')
            )

            filtros_funcionario = []
            if funcionario_id is not None:
                filtros_funcionario.append(LeituraContador.funcionario == str(funcionario_id))
            if funcionario_nome:
                filtros_funcionario.append(func.lower(LeituraContador.funcionario) == funcionario_nome.lower())

            query_leituras = LeituraContador.query.filter(
                LeituraContador.producao_metros > 0,
                LeituraContador.producao_metros < 10000  # Validação de segurança
            )
            if filtros_funcionario:
                query_leituras = query_leituras.filter(or_(*filtros_funcionario))

            leituras = query_leituras.all()

            query_dias_treinamento = db.session.query(
                func.count(func.distinct(func.date(LeituraContador.data_leitura)))
            ).filter(
                LeituraContador.em_treinamento == True,
                LeituraContador.data_leitura.isnot(None)
            )
            if filtros_funcionario:
                query_dias_treinamento = query_dias_treinamento.filter(or_(*filtros_funcionario))
            
            # Calcular métricas
            total_leituras = len(leituras)
            dias_treinamento = query_dias_treinamento.scalar() or 0
            producao_total = sum([l.producao_metros for l in leituras])
            producao_kg = sum([l.producao_kg for l in leituras if l.producao_kg])
            
            # Calcular eficiência média
            eficiencias = []
            for leitura in leituras:
                if leitura.meta_producao_metros and leitura.meta_producao_metros > 0:
                    eficiencia = (leitura.producao_metros / leitura.meta_producao_metros) * 100
                    if 0 <= eficiencia <= 200:  # Filtrar valores absurdos
                        eficiencias.append(eficiencia)
            
            eficiencia_media = sum(eficiencias) / len(eficiencias) if eficiencias else 0
            
            operadores_data.append({
                'id': funcionario_id,
                'nome': funcionario_nome,
                'turno': funcionario_turno,
                'funcao': funcionario_funcao,
                'dias_treinamento': dias_treinamento,
                'data_inicio_treinamento': data_inicio_treinamento.isoformat() if data_inicio_treinamento else None,
                'total_leituras': total_leituras,
                'producao_total': round(producao_total, 2),
                'producao_kg': round(producao_kg, 2),
                'eficiencia_media': round(eficiencia_media, 2)
            })
        
        # Ordenar por dias de treinamento (mais recentes primeiro)
        operadores_data.sort(key=lambda x: x['dias_treinamento'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': operadores_data,
            'total': len(operadores_data)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/relatorios/evolucao-operador', methods=['GET'])
def get_evolucao_operador():
    """
    Retorna a evolução diária de produção de um operador específico
    """
    try:
        operador_id = request.args.get('operador_id', type=int)
        if not operador_id:
            return jsonify({'success': False, 'error': 'operador_id é obrigatório'}), 400
        
        # Verificar se o operador existe
        funcionario = Funcionario.query.get(operador_id)
        if not funcionario:
            return jsonify({'success': False, 'error': 'Operador não encontrado'}), 404
        
        # Definir período de análise
        data_fim = hoje()
        dias = request.args.get('dias', type=int)
        data_inicio_param = request.args.get('data_inicio')
        data_fim_param = request.args.get('data_fim')
        
        if data_inicio_param and data_fim_param:
            data_inicio = datetime.strptime(data_inicio_param, '%Y-%m-%d').date()
            data_fim = datetime.strptime(data_fim_param, '%Y-%m-%d').date()
        elif dias:
            data_inicio = data_fim - timedelta(days=dias)
        else:
            data_inicio = data_fim - timedelta(days=30)
        
        # Buscar leituras do operador no período
        # Procurar tanto pelo ID quanto pelo nome
        query = LeituraContador.query.filter(
            and_(
                LeituraContador.data_leitura >= data_inicio,
                LeituraContador.data_leitura <= data_fim,
                or_(
                    LeituraContador.funcionario == str(operador_id),
                    func.lower(LeituraContador.funcionario) == funcionario.nome_completo.lower()
                )
            )
        )
        
        # Agrupar por data e calcular métricas
        resultados = query.with_entities(
            LeituraContador.data_leitura,
            func.sum(LeituraContador.producao_metros).label('metros'),
            func.sum(LeituraContador.producao_kg).label('kg'),
            func.count(LeituraContador.id).label('leituras')
        ).group_by(LeituraContador.data_leitura).order_by(LeituraContador.data_leitura).all()
        
        # Formatar dados para o frontend
        por_dia = []
        for resultado in resultados:
            por_dia.append({
                'data': resultado.data_leitura.strftime('%Y-%m-%d'),
                'metros': float(resultado.metros) if resultado.metros else 0,
                'kg': float(resultado.kg) if resultado.kg else 0,
                'leituras': resultado.leituras
            })
        
        return jsonify({
            'success': True,
            'data': {
                'por_dia': por_dia,
                'operador': {
                    'id': funcionario.id,
                    'nome': funcionario.nome_completo,
                    'turno': funcionario.turno,
                    'funcao': funcionario.funcao
                },
                'periodo': {
                    'data_inicio': data_inicio.isoformat(),
                    'data_fim': data_fim.isoformat()
                }
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== ROTAS PARADAS POLIJUTA ====================

@producao_bp.route('/paradas-polijuta/tipos-manutencao', methods=['GET'])
def get_tipos_manutencao_polijuta():
    """Retorna tipos de manutenção distintos cadastrados na tabela paradas_maquina_polijuta."""
    try:
        _DEFAULTS = ['Corretiva', 'Preventiva', 'Preditiva', 'Melhoria/Segurança']
        rows = (
            db.session.query(ParadaMaquinaPolijuta.tipo_manutencao)
            .filter(
                ParadaMaquinaPolijuta.tipo_manutencao.isnot(None),
                ParadaMaquinaPolijuta.tipo_manutencao != ''
            )
            .distinct()
            .order_by(ParadaMaquinaPolijuta.tipo_manutencao)
            .all()
        )
        tipos = [r[0] for r in rows]
        # garantir que os padrões sempre apareçam, na frente
        for d in reversed(_DEFAULTS):
            if d not in tipos:
                tipos.insert(0, d)
        return jsonify({'success': True, 'data': tipos})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta', methods=['GET'])
def get_paradas_polijuta():
    """Listar paradas de máquina POLIJUTA com filtros (todas máquinas exceto Célula de Corte)"""
    try:
        from sqlalchemy.orm import joinedload
        
        # Parâmetros de paginação
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        
        # Filtros
        maquina_id = request.args.get('maquina_id', type=int)
        data_inicio = request.args.get('data_inicio', type=str)
        data_fim = request.args.get('data_fim', type=str)
        status = request.args.get('status', type=str)
        motivo = request.args.get('motivo', type=str)
        setor = request.args.get('setor', type=str)
        
        # Query base com EAGER LOADING para evitar N+1 queries
        query = ParadaMaquinaPolijuta.query.options(
            joinedload(ParadaMaquinaPolijuta.maquina),
            joinedload(ParadaMaquinaPolijuta.funcionario)
        )
        
        # FILTRO AUTOMÁTICO: Apenas máquinas da POLIJUTA (excluir Célula de Corte da RAFIBAG)
        query = query.filter(ParadaMaquinaPolijuta.maquina.has(Maquina.setor != 'Célula de Corte'))

        # Excluir registros soft-deleted
        query = query.filter(ParadaMaquinaPolijuta.ativo == True)
        
        # Aplicar filtros
        if maquina_id:
            query = query.filter(ParadaMaquinaPolijuta.maquina_id == maquina_id)
        
        if setor:
            # Filtrar por setor através do relacionamento com a máquina
            query = query.filter(ParadaMaquinaPolijuta.maquina.has(Maquina.setor.ilike(f'%{setor}%')))
        
        if data_inicio:
            query = query.filter(ParadaMaquinaPolijuta.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            query = query.filter(ParadaMaquinaPolijuta.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if status:
            query = query.filter(ParadaMaquinaPolijuta.status == status)
        
        if motivo:
            query = query.filter(ParadaMaquinaPolijuta.motivo == motivo)

        # Ordenar por data e hora mais recentes
        query = query.order_by(ParadaMaquinaPolijuta.data_parada.desc(), ParadaMaquinaPolijuta.hora_inicio.desc())
        
        # Paginação
        paradas_paginadas = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'success': True,
            'paradas': [parada.to_dict() for parada in paradas_paginadas.items],
            'page': page,
            'pages': paradas_paginadas.pages,
            'per_page': per_page,
            'total': paradas_paginadas.total
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta/<int:parada_id>', methods=['GET'])
def get_parada_polijuta(parada_id):
    """Obter detalhes de uma parada específica POLIJUTA"""
    try:
        parada = ParadaMaquinaPolijuta.query.get_or_404(parada_id)
        return jsonify({
            'success': True,
            'data': parada.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta', methods=['POST'])
def create_parada_polijuta():
    """Registrar nova parada de máquina POLIJUTA"""
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('maquina_id'):
            return jsonify({'success': False, 'error': 'Máquina é obrigatória'}), 400
        
        if not data.get('data_parada'):
            return jsonify({'success': False, 'error': 'Data da parada é obrigatória'}), 400
        
        if not data.get('hora_inicio'):
            return jsonify({'success': False, 'error': 'Hora de início é obrigatória'}), 400
        
        if not data.get('motivo'):
            return jsonify({'success': False, 'error': 'Motivo da parada é obrigatório'}), 400
        
        # Verificar se a máquina existe
        maquina = Maquina.query.get(data['maquina_id'])
        if not maquina:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
        
        # VALIDAÇÃO POLIJUTA: Excluir máquinas do setor "Célula de Corte" (RAFIBAG)
        if maquina.setor == 'Célula de Corte':
            return jsonify({
                'success': False, 
                'error': 'Esta máquina pertence à RAFIBAG (Célula de Corte). Use a página de paradas da RAFIBAG.'
            }), 400
        
        # Criar nova parada
        parada = ParadaMaquinaPolijuta(
            maquina_id=data['maquina_id'],
            funcionario_id=data.get('funcionario_id'),
            turno=data.get('turno'),
            data_parada=datetime.strptime(data['data_parada'], '%Y-%m-%d').date(),
            hora_inicio=datetime.strptime(data['hora_inicio'], '%H:%M').time(),
            motivo=data['motivo'],
            descricao=data.get('descricao'),
            descricao_servico=data.get('descricao_servico'),
            tipo_manutencao=data.get('tipo_manutencao'),
            tecnico=data.get('tecnico'),
            num_pecas=data.get('num_pecas'),
            observacoes=data.get('observacoes'),
            usuario_registro=data.get('usuario_registro', 'Sistema')
        )

        if data.get('data_fim'):
            parada.data_fim = datetime.strptime(data['data_fim'], '%Y-%m-%d').date()

        # Se há hora de fim, calcular duração e marcar como finalizada
        if data.get('hora_fim'):
            hora_fim = datetime.strptime(data['hora_fim'], '%H:%M').time()
            parada.hora_fim = hora_fim

            data_fim_calc = parada.data_fim or parada.data_parada
            inicio = datetime.combine(parada.data_parada, parada.hora_inicio)
            fim = datetime.combine(data_fim_calc, hora_fim)
            if fim < inicio:
                fim += timedelta(days=1)
            parada.duracao_minutos = int((fim - inicio).total_seconds() / 60)
            parada.status = 'Finalizada'
        else:
            parada.status = 'Em Andamento'
            # Alterar status da máquina para "Parada" automaticamente
            maquina.status = 'Parada'
        
        db.session.add(parada)
        db.session.flush()
        if parada.status == 'Em Andamento':
            machine_label = maquina.codigo or maquina.nome or 'Máquina'
            stop_message = parada.motivo
            if parada.descricao:
                stop_message += f' - {parada.descricao}'
            create_machine_stop_notifications(
                'polijuta',
                parada.id,
                machine_label,
                stop_message,
                '/manutencao-polijuta'
            )
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parada registrada com sucesso',
            'data': parada.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta/<int:parada_id>', methods=['PUT'])
def update_parada_polijuta(parada_id):
    """Atualizar parada de máquina POLIJUTA"""
    try:
        parada = ParadaMaquinaPolijuta.query.get_or_404(parada_id)
        data = request.get_json()

        # Atualizar campos permitidos
        if 'maquina_id' in data:
            maquina = Maquina.query.get(data['maquina_id'])
            if not maquina:
                return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
            parada.maquina_id = data['maquina_id']

        if 'funcionario_id' in data:
            parada.funcionario_id = data['funcionario_id']

        if 'turno' in data:
            parada.turno = data['turno']

        if 'data_parada' in data:
            parada.data_parada = datetime.strptime(data['data_parada'], '%Y-%m-%d').date()

        if 'data_fim' in data:
            parada.data_fim = datetime.strptime(data['data_fim'], '%Y-%m-%d').date() if data['data_fim'] else None

        if 'hora_inicio' in data:
            parada.hora_inicio = datetime.strptime(data['hora_inicio'], '%H:%M').time()

        if 'hora_fim' in data:
            if data['hora_fim']:
                hora_fim = datetime.strptime(data['hora_fim'], '%H:%M').time()
                parada.hora_fim = hora_fim

                data_fim_calc = parada.data_fim or parada.data_parada
                inicio = datetime.combine(parada.data_parada, parada.hora_inicio)
                fim = datetime.combine(data_fim_calc, hora_fim)
                if fim < inicio:
                    fim += timedelta(days=1)
                parada.duracao_minutos = int((fim - inicio).total_seconds() / 60)
                parada.status = 'Finalizada'
            else:
                parada.hora_fim = None
                parada.duracao_minutos = None
                parada.status = 'Em Andamento'

        if 'motivo' in data:
            parada.motivo = data['motivo']

        if 'descricao' in data:
            parada.descricao = data['descricao']

        if 'descricao_servico' in data:
            parada.descricao_servico = data['descricao_servico']

        if 'tipo_manutencao' in data:
            parada.tipo_manutencao = data['tipo_manutencao']

        if 'tecnico' in data:
            parada.tecnico = data['tecnico']

        if 'num_pecas' in data:
            parada.num_pecas = data['num_pecas']

        if 'observacoes' in data:
            parada.observacoes = data['observacoes']

        if 'status' in data:
            parada.status = data['status']

        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parada atualizada com sucesso',
            'data': parada.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta/<int:parada_id>/finalizar', methods=['PUT'])
def finalizar_parada_polijuta(parada_id):
    """Finalizar uma parada em andamento POLIJUTA"""
    try:
        parada = ParadaMaquinaPolijuta.query.get_or_404(parada_id)
        data = request.get_json()
        
        if parada.status == 'Finalizada':
            return jsonify({'success': False, 'error': 'Parada já finalizada'}), 400
        
        if not data.get('hora_fim'):
            return jsonify({'success': False, 'error': 'Hora de fim é obrigatória'}), 400
        
        parada.hora_fim = datetime.strptime(data['hora_fim'], '%H:%M').time()
        parada.calcular_duracao()
        parada.status = 'Finalizada'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parada finalizada com sucesso',
            'data': parada.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta/<int:parada_id>', methods=['DELETE'])
def delete_parada_polijuta(parada_id):
    """Inativa parada de máquina POLIJUTA (soft delete)"""
    try:
        print(f"Tentando inativar parada POLIJUTA ID: {parada_id}")
        parada = ParadaMaquinaPolijuta.query.get_or_404(parada_id)
        print(f"Parada encontrada: Máquina {parada.maquina_id}, Status: {parada.status}")
        
        parada.ativo = False
        db.session.commit()
        print(f"Parada {parada_id} inativada com sucesso")
        
        return jsonify({
            'success': True,
            'message': 'Parada excluída com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Erro ao excluir parada {parada_id}: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta/ativas', methods=['GET'])
def get_paradas_ativas_polijuta():
    """Obter paradas em andamento POLIJUTA"""
    try:
        paradas_ativas = ParadaMaquinaPolijuta.query.join(
            Maquina, ParadaMaquinaPolijuta.maquina_id == Maquina.id
        ).filter(
            ParadaMaquinaPolijuta.status == 'Em Andamento',
            ParadaMaquinaPolijuta.ativo == True,
            Maquina.status != 'Operando'
        )

        paradas_ativas = paradas_ativas.order_by(ParadaMaquinaPolijuta.data_parada.desc(), ParadaMaquinaPolijuta.hora_inicio.desc()).all()

        from datetime import datetime, time
        agora = agora()
        
        paradas_data = []
        for parada in paradas_ativas:
            if parada.hora_inicio:
                inicio = datetime.combine(parada.data_parada, parada.hora_inicio)
                duracao_atual = int((agora - inicio).total_seconds() / 60)
                
                parada_dict = parada.to_dict()
                parada_dict['duracao_minutos'] = duracao_atual
                paradas_data.append(parada_dict)
        
        return jsonify({
            'success': True,
            'data': paradas_data,
            'total': len(paradas_data)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/paradas-polijuta/estatisticas', methods=['GET'])
def get_estatisticas_paradas_polijuta():
    """Obter estatísticas de paradas POLIJUTA (excluir Célula de Corte)"""
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio', type=str)
        data_fim = request.args.get('data_fim', type=str)
        maquina_id = request.args.get('maquina_id', type=int)
        
        # Query base - FILTRO AUTOMÁTICO POLIJUTA (excluir soft-deleted)
        query = ParadaMaquinaPolijuta.query.join(Maquina).filter(
            Maquina.setor != 'Célula de Corte',
            ParadaMaquinaPolijuta.ativo == True
        )
        
        # Aplicar filtros
        if data_inicio:
            query = query.filter(ParadaMaquinaPolijuta.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            query = query.filter(ParadaMaquinaPolijuta.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            query = query.filter(ParadaMaquinaPolijuta.maquina_id == maquina_id)

        # Total de paradas
        total_paradas = query.count()
        
        # Paradas em andamento
        paradas_andamento = query.filter(ParadaMaquinaPolijuta.status == 'Em Andamento').count()
        
        # Paradas finalizadas
        paradas_finalizadas = query.filter(ParadaMaquinaPolijuta.status == 'Finalizada').count()
        
        # Tempo total de paradas (apenas finalizadas)
        tempo_total = db.session.query(func.sum(ParadaMaquinaPolijuta.duracao_minutos))\
            .join(Maquina)\
            .filter(ParadaMaquinaPolijuta.status == 'Finalizada')\
            .filter(Maquina.setor != 'Célula de Corte')

        if data_inicio:
            tempo_total = tempo_total.filter(ParadaMaquinaPolijuta.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            tempo_total = tempo_total.filter(ParadaMaquinaPolijuta.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            tempo_total = tempo_total.filter(ParadaMaquinaPolijuta.maquina_id == maquina_id)
        
        tempo_total_minutos = tempo_total.scalar() or 0
        
        # Paradas por motivo
        paradas_por_motivo = db.session.query(
            ParadaMaquinaPolijuta.motivo,
            func.count(ParadaMaquinaPolijuta.id).label('quantidade'),
            func.sum(ParadaMaquinaPolijuta.duracao_minutos).label('tempo_total')
        ).join(Maquina).filter(ParadaMaquinaPolijuta.status == 'Finalizada').filter(Maquina.setor != 'Célula de Corte')

        if data_inicio:
            paradas_por_motivo = paradas_por_motivo.filter(ParadaMaquinaPolijuta.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            paradas_por_motivo = paradas_por_motivo.filter(ParadaMaquinaPolijuta.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            paradas_por_motivo = paradas_por_motivo.filter(ParadaMaquinaPolijuta.maquina_id == maquina_id)
        
        paradas_por_motivo = paradas_por_motivo.group_by(ParadaMaquinaPolijuta.motivo).all()
        
        # Paradas por máquina
        paradas_por_maquina = db.session.query(
            Maquina.nome,
            Maquina.codigo,
            func.count(ParadaMaquinaPolijuta.id).label('quantidade'),
            func.sum(ParadaMaquinaPolijuta.duracao_minutos).label('tempo_total')
        ).join(Maquina).filter(ParadaMaquinaPolijuta.status == 'Finalizada').filter(Maquina.setor != 'Célula de Corte')

        if data_inicio:
            paradas_por_maquina = paradas_por_maquina.filter(ParadaMaquinaPolijuta.data_parada >= datetime.strptime(data_inicio, '%Y-%m-%d').date())
        
        if data_fim:
            paradas_por_maquina = paradas_por_maquina.filter(ParadaMaquinaPolijuta.data_parada <= datetime.strptime(data_fim, '%Y-%m-%d').date())
        
        if maquina_id:
            paradas_por_maquina = paradas_por_maquina.filter(ParadaMaquinaPolijuta.maquina_id == maquina_id)
        
        paradas_por_maquina = paradas_por_maquina.group_by(Maquina.nome, Maquina.codigo)\
            .order_by(func.sum(ParadaMaquinaPolijuta.duracao_minutos).desc()).all()
        
        return jsonify({
            'success': True,
            'data': {
                'resumo': {
                    'total_paradas': total_paradas,
                    'paradas_andamento': paradas_andamento,
                    'paradas_finalizadas': paradas_finalizadas,
                    'tempo_total_minutos': int(tempo_total_minutos),
                    'tempo_total_horas': round(tempo_total_minutos / 60, 2)
                },
                'por_motivo': [
                    {
                        'motivo': m[0],
                        'quantidade': m[1],
                        'tempo_total_minutos': int(m[2]) if m[2] else 0,
                        'tempo_total_horas': round(float(m[2]) / 60, 2) if m[2] else 0
                    } for m in paradas_por_motivo
                ],
                'por_maquina': [
                    {
                        'maquina_nome': m[0],
                        'maquina_codigo': m[1],
                        'quantidade': m[2],
                        'tempo_total_minutos': int(m[3]) if m[3] else 0,
                        'tempo_total_horas': round(float(m[3]) / 60, 2) if m[3] else 0
                    } for m in paradas_por_maquina
                ]
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== ROTAS CONFIGURAÃ‡ÃƒO PREVENTIVAS ====================

@producao_bp.route('/configuracoes/preventivas/<string:setor>', methods=['GET'])
def get_configuracao_preventivas(setor):
    """Obter configuraÃ§Ã£o de preventivas de um setor"""
    try:
        setor_upper = setor.upper()
        config = ConfiguracaoPreventiva.query.filter_by(setor=setor_upper).first()
        
        # Se nÃ£o existe, criar com valor padrÃ£o
        if not config:
            config = ConfiguracaoPreventiva(setor=setor_upper, preventivas_ativas=True)
            db.session.add(config)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'data': config.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/configuracoes/preventivas/<string:setor>', methods=['PUT'])
def update_configuracao_preventivas(setor):
    """Atualizar configuraÃ§Ã£o de preventivas de um setor"""
    try:
        setor_upper = setor.upper()
        data = request.get_json()
        
        config = ConfiguracaoPreventiva.query.filter_by(setor=setor_upper).first()
        
        if not config:
            config = ConfiguracaoPreventiva(setor=setor_upper)
            db.session.add(config)
        
        # Atualizar campos
        if 'preventivas_ativas' in data:
            config.preventivas_ativas = data['preventivas_ativas']
        
        if 'usuario_alteracao' in data:
            config.usuario_alteracao = data['usuario_alteracao']
        
        config.data_alteracao = agora()
        
        db.session.commit()
        
        status_text = "ativadas" if config.preventivas_ativas else "pausadas"
        
        return jsonify({
            'success': True,
            'message': f'Preventivas {status_text} com sucesso',
            'data': config.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/configuracoes/preventivas/<string:setor>/toggle', methods=['POST'])
def toggle_preventivas(setor):
    """Alternar estado das preventivas (pausar/ativar)"""
    try:
        setor_upper = setor.upper()
        config = ConfiguracaoPreventiva.query.filter_by(setor=setor_upper).first()
        
        if not config:
            config = ConfiguracaoPreventiva(setor=setor_upper, preventivas_ativas=True)
            db.session.add(config)
        
        # Inverter o estado
        config.preventivas_ativas = not config.preventivas_ativas
        config.data_alteracao = agora()
        
        # Pegar usuÃ¡rio se enviado
        data = request.get_json() or {}
        if 'usuario_alteracao' in data:
            config.usuario_alteracao = data['usuario_alteracao']
        
        db.session.commit()
        
        status_text = "ativadas" if config.preventivas_ativas else "pausadas"
        
        return jsonify({
            'success': True,
            'message': f'Preventivas {status_text} com sucesso',
            'data': config.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== ROTAS PARA PREVENTIVAS INDIVIDUAIS =====

@producao_bp.route('/preventivas/<string:setor>', methods=['GET'])
def listar_preventivas(setor):
    """Listar preventivas do setor (ativas e pausadas)"""
    try:
        setor_upper = setor.upper()
        
        # Buscar preventivas ativas e pausadas (suporta POLIJUTA e RAFIBAG)
        if setor_upper in ['POLIJUTA', 'RAFIBAG']:
            preventivas = (
                PreventivaPolijuta.query
                .filter(PreventivaPolijuta.status.in_(['ativa', 'pausada']))
                .order_by(PreventivaPolijuta.data_inicio.desc())
                .all()
            )
        else:
            return jsonify({'success': False, 'error': 'Setor não suportado'}), 400
        
        return jsonify({
            'success': True,
            'data': [p.to_dict() for p in preventivas]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/preventivas/<string:setor>', methods=['POST'])
def criar_preventiva(setor):
    """Criar nova preventiva"""
    try:
        setor_upper = setor.upper()
        
        # Validar setor
        if setor_upper not in ['POLIJUTA', 'RAFIBAG']:
            return jsonify({'success': False, 'error': 'Setor não suportado'}), 400
        
        data = request.get_json()
        
        if not data or 'maquina_id' not in data:
            return jsonify({'success': False, 'error': 'maquina_id é obrigatório'}), 400
        
        # Verificar se a máquina existe
        maquina = Maquina.query.get(data['maquina_id'])
        if not maquina:
            return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
        
        # Criar nova preventiva
        preventiva = PreventivaPolijuta(
            maquina_id=data['maquina_id'],
            funcionario_id=data.get('funcionario_id'),
            funcionario_nome=data.get('funcionario_nome'),
            descricao=data.get('descricao', ''),
            data_inicio=agora(),
            status='ativa',
            usuario_criacao=data.get('usuario_criacao'),
            historico_status=json.dumps([{
                'status': 'ativa',
                'timestamp': agora().isoformat(),
                'usuario': data.get('usuario_criacao')
            }])
        )
        
        db.session.add(preventiva)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Preventiva criada com sucesso',
            'data': preventiva.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/preventivas/<int:preventiva_id>/pausar', methods=['PUT'])
def pausar_preventiva(preventiva_id):
    """Pausar uma preventiva"""
    try:
        preventiva = PreventivaPolijuta.query.get(preventiva_id)
        
        if not preventiva:
            return jsonify({'success': False, 'error': 'Preventiva não encontrada'}), 404
        
        if preventiva.status != 'ativa':
            return jsonify({'success': False, 'error': 'Preventiva não está ativa'}), 400
        
        data = request.get_json() or {}
        
        # Atualizar status
        preventiva.status = 'pausada'
        preventiva.data_atualizacao = agora()
        
        # Adicionar ao histórico
        historico = json.loads(preventiva.historico_status) if preventiva.historico_status else []
        historico.append({
            'status': 'pausada',
            'timestamp': agora().isoformat(),
            'usuario': data.get('usuario')
        })
        preventiva.historico_status = json.dumps(historico)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Preventiva pausada com sucesso',
            'data': preventiva.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/preventivas/<int:preventiva_id>/iniciar', methods=['PUT'])
def iniciar_preventiva(preventiva_id):
    """Iniciar/retomar uma preventiva"""
    try:
        preventiva = PreventivaPolijuta.query.get(preventiva_id)
        
        if not preventiva:
            return jsonify({'success': False, 'error': 'Preventiva não encontrada'}), 404
        
        if preventiva.status not in ['pausada', 'ativa']:
            return jsonify({'success': False, 'error': 'Preventiva não pode ser iniciada'}), 400
        
        data = request.get_json() or {}
        
        # Atualizar status
        preventiva.status = 'ativa'
        preventiva.data_atualizacao = agora()
        
        # Adicionar ao histórico
        historico = json.loads(preventiva.historico_status) if preventiva.historico_status else []
        historico.append({
            'status': 'ativa',
            'timestamp': agora().isoformat(),
            'usuario': data.get('usuario')
        })
        preventiva.historico_status = json.dumps(historico)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Preventiva iniciada com sucesso',
            'data': preventiva.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/preventivas/<int:preventiva_id>', methods=['PUT'])
def atualizar_preventiva(preventiva_id):
    """Atualizar informações de uma preventiva"""
    try:
        preventiva = PreventivaPolijuta.query.get(preventiva_id)
        
        if not preventiva:
            return jsonify({'success': False, 'error': 'Preventiva não encontrada'}), 404
        
        if preventiva.status == 'concluida':
            return jsonify({'success': False, 'error': 'Não é possível editar uma preventiva concluída'}), 400
        
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'Dados não fornecidos'}), 400
        
        # Atualizar campos permitidos
        if 'funcionario_nome' in data:
            preventiva.funcionario_nome = data['funcionario_nome']
        
        if 'descricao' in data:
            preventiva.descricao = data['descricao']
        
        if 'maquina_id' in data:
            # Verificar se a máquina existe
            maquina = Maquina.query.get(data['maquina_id'])
            if not maquina:
                return jsonify({'success': False, 'error': 'Máquina não encontrada'}), 404
            preventiva.maquina_id = data['maquina_id']
        
        preventiva.data_atualizacao = agora()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Preventiva atualizada com sucesso',
            'data': preventiva.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@producao_bp.route('/preventivas/<int:preventiva_id>/concluir', methods=['PUT'])
def concluir_preventiva(preventiva_id):
    """Concluir uma preventiva"""
    try:
        preventiva = PreventivaPolijuta.query.get(preventiva_id)
        
        if not preventiva:
            return jsonify({'success': False, 'error': 'Preventiva não encontrada'}), 404
        
        if preventiva.status == 'concluida':
            return jsonify({'success': False, 'error': 'Preventiva já foi concluída'}), 400
        
        data = request.get_json() or {}
        
        # Atualizar status
        preventiva.status = 'concluida'
        preventiva.data_fim = agora()
        preventiva.data_atualizacao = agora()
        preventiva.calcular_duracao()
        
        # Adicionar ao histórico
        historico = json.loads(preventiva.historico_status) if preventiva.historico_status else []
        historico.append({
            'status': 'concluida',
            'timestamp': agora().isoformat(),
            'usuario': data.get('usuario')
        })
        preventiva.historico_status = json.dumps(historico)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Preventiva concluída com sucesso',
            'data': preventiva.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
