from flask import Blueprint, request, jsonify
from app.models.user import db
from app.models.Tecelagem import TipoTecido, TipoTecidoSupra
from datetime import datetime
from sqlalchemy import text, or_
from app.utils.timezone import agora

tipos_tecidos_bp = Blueprint('tipos_tecidos', __name__)

@tipos_tecidos_bp.route('/tipos-tecidos', methods=['GET'])
def get_tipos_tecidos():
    """Listar todos os tipos de tecidos"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '', type=str)
        categoria = request.args.get('categoria', '', type=str)
        ativo = request.args.get('ativo', '', type=str)
        
        query = TipoTecido.query
        
        if search:
            query = query.filter(
                (TipoTecido.nome.contains(search)) | 
                (TipoTecido.codigo.contains(search)) |
                (TipoTecido.descricao.contains(search))
            )
        
        if categoria:
            query = query.filter(TipoTecido.categoria == categoria)
            
        if ativo:
            ativo_bool = ativo.lower() == 'true'
            query = query.filter(TipoTecido.ativo == ativo_bool)
        
        tipos = query.order_by(TipoTecido.nome).paginate(
            page=page,
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [tipo.to_dict() for tipo in tipos.items],
            'pagination': {
                'page': page,
                'pages': tipos.pages,
                'per_page': per_page,
                'total': tipos.total
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@tipos_tecidos_bp.route('/tipos-tecidos/ativos', methods=['GET'])
def get_tipos_tecidos_ativos():
    """Listar tipos de tecidos ativos (para dropdowns)"""
    try:
        setor = (request.args.get('setor') or '').strip().upper()
        modelo = TipoTecidoSupra if setor == 'SUPRA' else TipoTecido
        query = modelo.query.filter_by(ativo=True)

        tipos = query.order_by(modelo.nome).all()
        return jsonify({
            'success': True,
            'data': [tipo.to_dict() for tipo in tipos]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@tipos_tecidos_bp.route('/tipos-tecidos', methods=['POST'])
def create_tipo_tecido():
    """Criar novo tipo de tecido"""
    try:
        data = request.get_json()
        
        # Validações obrigatórias
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        
        if not data.get('codigo'):
            return jsonify({'success': False, 'error': 'Código é obrigatório'}), 400
        
        # Verificar se código já existe
        if TipoTecido.query.filter_by(codigo=data['codigo']).first():
            return jsonify({'success': False, 'error': 'Código já existe'}), 400
        
        # Verificar se nome já existe
        if TipoTecido.query.filter_by(nome=data['nome']).first():
            return jsonify({'success': False, 'error': 'Nome já existe'}), 400
        
        # Converter valores numéricos
        gramatura_minima = None
        gramatura_maxima = None
        largura_nominal = None
        
        if data.get('gramatura_minima'):
            try:
                gramatura_minima = float(data['gramatura_minima'])
            except (ValueError, TypeError):
                return jsonify({'success': False, 'error': 'Gramatura mínima deve ser um número'}), 400
        
        if data.get('gramatura_maxima'):
            try:
                gramatura_maxima = float(data['gramatura_maxima'])
            except (ValueError, TypeError):
                return jsonify({'success': False, 'error': 'Gramatura máxima deve ser um número'}), 400
        
        if data.get('largura_nominal'):
            try:
                largura_nominal = float(data['largura_nominal'])
            except (ValueError, TypeError):
                return jsonify({'success': False, 'error': 'Largura nominal deve ser um número'}), 400
        
        # Validar que gramatura_minima < gramatura_maxima
        if gramatura_minima and gramatura_maxima and gramatura_minima >= gramatura_maxima:
            return jsonify({'success': False, 'error': 'Gramatura mínima deve ser menor que a máxima'}), 400
        
        tipo_tecido = TipoTecido(
            nome=data['nome'],
            codigo=data['codigo'],
            descricao=data.get('descricao'),
            categoria=data.get('categoria'),
            gramatura_minima=gramatura_minima,
            gramatura_maxima=gramatura_maxima,
            largura_nominal=largura_nominal,
            ativo=data.get('ativo', True)
        )
        
        db.session.add(tipo_tecido)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': tipo_tecido.to_dict(),
            'message': 'Tipo de tecido criado com sucesso'
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@tipos_tecidos_bp.route('/tipos-tecidos/<int:tipo_id>', methods=['GET'])
def get_tipo_tecido(tipo_id):
    """Obter um tipo de tecido específico"""
    try:
        tipo = TipoTecido.query.get_or_404(tipo_id)
        return jsonify({
            'success': True,
            'data': tipo.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 404


@tipos_tecidos_bp.route('/tipos-tecidos/<int:tipo_id>', methods=['PUT'])
def update_tipo_tecido(tipo_id):
    """Atualizar um tipo de tecido"""
    try:
        tipo = TipoTecido.query.get_or_404(tipo_id)
        data = request.get_json()
        
        # Validar campos alteráveis
        if 'nome' in data:
            if not data['nome']:
                return jsonify({'success': False, 'error': 'Nome não pode ser vazio'}), 400
            
            # Verificar se novo nome já existe
            existe = TipoTecido.query.filter(
                TipoTecido.nome == data['nome'],
                TipoTecido.id != tipo_id
            ).first()
            if existe:
                return jsonify({'success': False, 'error': 'Nome já existe'}), 400
            
            tipo.nome = data['nome']
        
        if 'codigo' in data:
            if not data['codigo']:
                return jsonify({'success': False, 'error': 'Código não pode ser vazio'}), 400
            
            # Verificar se novo código já existe
            existe = TipoTecido.query.filter(
                TipoTecido.codigo == data['codigo'],
                TipoTecido.id != tipo_id
            ).first()
            if existe:
                return jsonify({'success': False, 'error': 'Código já existe'}), 400
            
            tipo.codigo = data['codigo']
        
        if 'descricao' in data:
            tipo.descricao = data['descricao']
        
        if 'categoria' in data:
            tipo.categoria = data['categoria']
        
        if 'gramatura_minima' in data:
            if data['gramatura_minima']:
                try:
                    tipo.gramatura_minima = float(data['gramatura_minima'])
                except (ValueError, TypeError):
                    return jsonify({'success': False, 'error': 'Gramatura mínima deve ser um número'}), 400
            else:
                tipo.gramatura_minima = None
        
        if 'gramatura_maxima' in data:
            if data['gramatura_maxima']:
                try:
                    tipo.gramatura_maxima = float(data['gramatura_maxima'])
                except (ValueError, TypeError):
                    return jsonify({'success': False, 'error': 'Gramatura máxima deve ser um número'}), 400
            else:
                tipo.gramatura_maxima = None
        
        if 'largura_nominal' in data:
            if data['largura_nominal']:
                try:
                    tipo.largura_nominal = float(data['largura_nominal'])
                except (ValueError, TypeError):
                    return jsonify({'success': False, 'error': 'Largura nominal deve ser um número'}), 400
            else:
                tipo.largura_nominal = None
        
        if 'ativo' in data:
            tipo.ativo = data['ativo']
        
        # Validar que gramatura_minima < gramatura_maxima
        if tipo.gramatura_minima and tipo.gramatura_maxima and tipo.gramatura_minima >= tipo.gramatura_maxima:
            return jsonify({'success': False, 'error': 'Gramatura mínima deve ser menor que a máxima'}), 400
        
        tipo.atualizado_em = agora()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': tipo.to_dict(),
            'message': 'Tipo de tecido atualizado com sucesso'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@tipos_tecidos_bp.route('/tipos-tecidos/<int:tipo_id>', methods=['DELETE'])
def delete_tipo_tecido(tipo_id):
    """Deletar um tipo de tecido"""
    try:
        tipo = TipoTecido.query.get_or_404(tipo_id)
        db.session.delete(tipo)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Tipo de tecido deletado com sucesso'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@tipos_tecidos_bp.route('/tipos-tecidos/inicializar', methods=['POST'])
def inicializar_tipos_tecidos():
    """Inicializar tipos de tecidos padrão no banco de dados"""
    try:
        from app.models.Tecelagem import Maquina, LeituraContador

        # Garantir sequência alinhada no PostgreSQL (evitar PK duplicada)
        bind = db.session.get_bind()
        if bind and bind.dialect.name == 'postgresql':
            db.session.execute(text(
                """
                SELECT setval(
                    COALESCE(pg_get_serial_sequence('tipos_tecidos','id'), 'tipos_tecidos_id_seq'),
                    COALESCE((SELECT MAX(id) FROM tipos_tecidos), 0) + 1,
                    false
                )
                """
            ))
        
        # Definir tipos padrão
        tipos_padrao = [
            {
                'nome': 'CORPO 90',
                'codigo': 'CORPO_90',
                'categoria': 'CORPO',
                'descricao': 'Tecido Corpo 90X90',
                'gramatura_minima': 160,
                'gramatura_maxima': 200,
                'largura_nominal': 1.5
            },
            {
                'nome': 'CORPO 100',
                'codigo': 'CORPO_100',
                'categoria': 'CORPO',
                'descricao': 'Tecido Corpo 100X100',
                'gramatura_minima': 160,
                'gramatura_maxima': 200,
                'largura_nominal': 1.5
            },
            {
                'nome': 'FUNDO 90',
                'codigo': 'FUNDO_90',
                'categoria': 'FUNDO',
                'descricao': 'Tecido Fundo 90X90',
                'gramatura_minima': 160,
                'gramatura_maxima': 200,
                'largura_nominal': 1.5
            },
            {
                'nome': 'FUNDO 100',
                'codigo': 'FUNDO_100',
                'categoria': 'FUNDO',
                'descricao': 'Tecido Fundo 100X100',
                'gramatura_minima': 160,
                'gramatura_maxima': 200,
                'largura_nominal': 1.5
            },
            {
                'nome': 'PAINEL',
                'codigo': 'PAINEL',
                'categoria': 'PAINEL',
                'descricao': 'Tecido Painel',
                'gramatura_minima': 190,
                'gramatura_maxima': 240,
                'largura_nominal': 1.5
            }
        ]
        
        tipos_criados = 0
        tipos_existentes = 0
        
        for tipo_data in tipos_padrao:
            # Verificar se já existe (por nome ou código)
            with db.session.no_autoflush:
                existente = TipoTecido.query.filter(
                    or_(
                        TipoTecido.nome == tipo_data['nome'],
                        TipoTecido.codigo == tipo_data['codigo']
                    )
                ).first()
            
            if existente:
                tipos_existentes += 1
                continue
            
            # Criar novo tipo
            tipo = TipoTecido(
                nome=tipo_data['nome'],
                codigo=tipo_data['codigo'],
                categoria=tipo_data['categoria'],
                descricao=tipo_data['descricao'],
                gramatura_minima=tipo_data['gramatura_minima'],
                gramatura_maxima=tipo_data['gramatura_maxima'],
                largura_nominal=tipo_data['largura_nominal'],
                ativo=True
            )
            
            db.session.add(tipo)
            tipos_criados += 1
        
        if tipos_criados > 0:
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Inicialização concluída. {tipos_criados} tipo(s) criado(s), {tipos_existentes} já existiam.',
            'criados': tipos_criados,
            'existentes': tipos_existentes,
            'total': TipoTecido.query.count()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500