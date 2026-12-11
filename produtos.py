from flask import Blueprint, request, jsonify
from app.models.user import db
from app.models.Tecelagem import Produto
from datetime import datetime

produtos_bp = Blueprint('produtos', __name__)

@produtos_bp.route('/produtos', methods=['GET'])
def get_produtos():
    """Listar todos os produtos"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '', type=str)
        tipo = request.args.get('tipo', '', type=str)
        status = request.args.get('status', '', type=str)
        
        query = Produto.query
        
        if search:
            query = query.filter(
                Produto.nome.contains(search) | 
                Produto.codigo.contains(search)
            )
        
        if tipo:
            query = query.filter(Produto.tipo_extrusao == tipo)
            
        if status:
            query = query.filter(Produto.status == status)
        
        produtos = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [produto.to_dict() for produto in produtos.items],
            'pagination': {
                'page': page,
                'pages': produtos.pages,
                'per_page': per_page,
                'total': produtos.total
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['GET'])
def get_produto(produto_id):
    """Obter produto específico"""
    try:
        produto = Produto.query.get_or_404(produto_id)
        return jsonify({
            'success': True,
            'data': produto.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@produtos_bp.route('/produtos', methods=['POST'])
def create_produto():
    """Criar novo produto"""
    try:
        data = request.get_json()
        
        # Validações básicas
        if not data.get('nome'):
            return jsonify({'success': False, 'error': 'Nome é obrigatório'}), 400
        if not data.get('codigo'):
            return jsonify({'success': False, 'error': 'Código é obrigatório'}), 400
        
        # Verificar se código já existe
        if Produto.query.filter_by(codigo=data['codigo']).first():
            return jsonify({'success': False, 'error': 'Código já cadastrado'}), 400
        
        produto = Produto(
            codigo=data['codigo'],
            nome=data['nome'],
            descricao=data.get('descricao'),
            tipo_extrusao=data.get('tipo_extrusao'),
            dimensoes=data.get('dimensoes'),
            peso_metro=data.get('peso_metro'),
            cor=data.get('cor'),
            material_base=data.get('material_base'),
            preco_venda=data.get('preco_venda'),
            margem_lucro=data.get('margem_lucro'),
            status=data.get('status', 'Ativo')
        )
        
        db.session.add(produto)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': produto.to_dict(),
            'message': 'Produto criado com sucesso'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['PUT'])
def update_produto(produto_id):
    """Atualizar produto"""
    try:
        produto = Produto.query.get_or_404(produto_id)
        data = request.get_json()
        
        # Verificar se código já existe em outro produto
        if data.get('codigo') and data['codigo'] != produto.codigo:
            if Produto.query.filter_by(codigo=data['codigo']).first():
                return jsonify({'success': False, 'error': 'Código já cadastrado'}), 400
        
        # Atualizar campos
        if 'codigo' in data:
            produto.codigo = data['codigo']
        if 'nome' in data:
            produto.nome = data['nome']
        if 'descricao' in data:
            produto.descricao = data['descricao']
        if 'tipo_extrusao' in data:
            produto.tipo_extrusao = data['tipo_extrusao']
        if 'dimensoes' in data:
            produto.dimensoes = data['dimensoes']
        if 'peso_metro' in data:
            produto.peso_metro = data['peso_metro']
        if 'cor' in data:
            produto.cor = data['cor']
        if 'material_base' in data:
            produto.material_base = data['material_base']
        if 'preco_venda' in data:
            produto.preco_venda = data['preco_venda']
        if 'margem_lucro' in data:
            produto.margem_lucro = data['margem_lucro']
        if 'status' in data:
            produto.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': produto.to_dict(),
            'message': 'Produto atualizado com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['DELETE'])
def delete_produto(produto_id):
    """Deletar produto"""
    try:
        produto = Produto.query.get_or_404(produto_id)
        
        # Verificar se produto tem ordens de produção
        if produto.ordens_producao:
            return jsonify({
                'success': False, 
                'error': 'Não é possível deletar produto com ordens de produção'
            }), 400
        
        db.session.delete(produto)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Produto deletado com sucesso'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@produtos_bp.route('/produtos/tipos', methods=['GET'])
def get_tipos_extrusao():
    """Obter tipos de extrusão disponíveis"""
    try:
        tipos = db.session.query(Produto.tipo_extrusao).distinct().all()
        tipos_list = [tipo[0] for tipo in tipos if tipo[0]]
        
        return jsonify({
            'success': True,
            'data': tipos_list
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

