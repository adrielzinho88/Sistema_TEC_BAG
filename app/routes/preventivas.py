"""
Rotas para Gestão de Manutenção Preventiva
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.user import db, User
from app.models.preventivas import (
    TipoManutencao, ModeloPreventiva, ItemPreventiva, 
    ExecutaoPreventiva, RespostaItemPreventiva,
    Equipamento, AtividadePreventiva
)
from app.utils.timezone import agora, hoje
from datetime import datetime, timedelta
from decimal import Decimal
import calendar

preventiva_bp = Blueprint('preventiva', __name__, url_prefix='/preventiva')


# ==================== MODELOS DE PREVENTIVA ====================

@preventiva_bp.route('/modelos', methods=['GET'])
@login_required
def listar_modelos():
    """Lista todos os modelos de preventiva"""
    pagina = request.args.get('pagina', 1, type=int)
    setor = request.args.get('setor', '', type=str)
    tipo = request.args.get('tipo', '', type=str)
    
    query = ModeloPreventiva.query
    
    if setor:
        query = query.filter_by(setor=setor)
    
    if tipo:
        query = query.filter_by(tipo_manutencao_id=tipo)
    
    modelos = query.order_by(ModeloPreventiva.codigo).paginate(page=pagina, per_page=20)
    
    # Tipos de manutenção para filtro
    tipos = TipoManutencao.query.filter_by(ativo=True).all()
    
    return render_template('preventiva_modelos.html', 
                         modelos=modelos,
                         tipos=tipos,
                         filtro_setor=setor,
                         filtro_tipo=tipo)


@preventiva_bp.route('/modelos/novo', methods=['GET', 'POST'])
@login_required
def criar_modelo():
    """Cria um novo modelo de preventiva"""
    if request.method == 'POST':
        try:
            # Validar dados obrigatórios
            codigo = request.form.get('codigo', '').strip()
            titulo = request.form.get('titulo', '').strip()
            tipo_manutencao_id = request.form.get('tipo_manutencao_id', type=int)
            setor = request.form.get('setor', '').strip()
            
            if not all([codigo, titulo, tipo_manutencao_id, setor]):
                flash('Código, Título, Tipo e Setor são obrigatórios', 'danger')
                return redirect(request.referrer or url_for('preventiva.criar_modelo'))
            
            # Verificar se código já existe
            if ModeloPreventiva.query.filter_by(codigo=codigo).first():
                flash(f'Código "{codigo}" já existe', 'danger')
                return redirect(request.referrer or url_for('preventiva.criar_modelo'))
            
            novo_modelo = ModeloPreventiva(
                codigo=codigo,
                titulo=titulo,
                descricao=request.form.get('descricao', ''),
                tipo_manutencao_id=tipo_manutencao_id,
                setor=setor,
                intervalo_dias=request.form.get('intervalo_dias', type=int),
                intervalo_horas=request.form.get('intervalo_horas', type=int),
                intervalo_ciclos=request.form.get('intervalo_ciclos', type=int),
                responsavel_padrao=request.form.get('responsavel_padrao', ''),
                duracao_estimada_minutos=request.form.get('duracao_estimada_minutos', type=int),
                criado_por=current_user.username,
                atualizado_por=current_user.username
            )
            
            db.session.add(novo_modelo)
            db.session.commit()
            
            flash(f'Modelo "{codigo}" criado com sucesso', 'success')
            return redirect(url_for('preventiva.editar_modelo', modelo_id=novo_modelo.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao criar modelo: {str(e)}', 'danger')
            return redirect(request.referrer or url_for('preventiva.listar_modelos'))
    
    tipos = TipoManutencao.query.filter_by(ativo=True).all()
    return render_template('preventiva_modelo_form.html', tipos=tipos, modelo=None, itens=[])


@preventiva_bp.route('/modelos/<int:modelo_id>', methods=['GET'])
@login_required
def ver_modelo(modelo_id):
    """Visualiza um modelo de preventiva"""
    modelo = ModeloPreventiva.query.get_or_404(modelo_id)
    itens = ItemPreventiva.query.filter_by(modelo_id=modelo_id).order_by(ItemPreventiva.ordem).all()
    
    return render_template('preventiva_modelo_detalhe.html', modelo=modelo, itens=itens)


@preventiva_bp.route('/modelos/<int:modelo_id>/editar', methods=['GET', 'POST'])
@login_required
def editar_modelo(modelo_id):
    """Edita um modelo de preventiva"""
    modelo = ModeloPreventiva.query.get_or_404(modelo_id)
    
    if request.method == 'POST':
        try:
            modelo.titulo = request.form.get('titulo', '').strip()
            modelo.descricao = request.form.get('descricao', '').strip()
            modelo.tipo_manutencao_id = request.form.get('tipo_manutencao_id', type=int)
            modelo.setor = request.form.get('setor', '').strip()
            modelo.intervalo_dias = request.form.get('intervalo_dias', type=int)
            modelo.intervalo_horas = request.form.get('intervalo_horas', type=int)
            modelo.intervalo_ciclos = request.form.get('intervalo_ciclos', type=int)
            modelo.responsavel_padrao = request.form.get('responsavel_padrao', '')
            modelo.duracao_estimada_minutos = request.form.get('duracao_estimada_minutos', type=int)
            modelo.atualizado_por = current_user.username
            modelo.atualizado_em = agora()
            
            db.session.commit()
            
            flash(f'Modelo "{modelo.codigo}" atualizado com sucesso', 'success')
            return redirect(url_for('preventiva.ver_modelo', modelo_id=modelo.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar modelo: {str(e)}', 'danger')
            return redirect(request.referrer or url_for('preventiva.listar_modelos'))
    
    tipos = TipoManutencao.query.filter_by(ativo=True).all()
    itens = ItemPreventiva.query.filter_by(modelo_id=modelo_id).order_by(ItemPreventiva.ordem).all()
    
    return render_template('preventiva_modelo_form.html', modelo=modelo, tipos=tipos, itens=itens)


# ==================== ITENS DO MODELO ====================

@preventiva_bp.route('/modelos/<int:modelo_id>/item/novo', methods=['POST'])
@login_required
def criar_item(modelo_id):
    """Cria um novo item no modelo"""
    modelo = ModeloPreventiva.query.get_or_404(modelo_id)
    
    try:
        descricao = request.form.get('descricao', '').strip()
        if not descricao:
            flash('Descrição do item é obrigatória', 'danger')
            return redirect(url_for('preventiva.editar_modelo', modelo_id=modelo_id))
        
        # Contar itens existentes para definir ordem
        proximo_numero = ItemPreventiva.query.filter_by(modelo_id=modelo_id).count() + 1
        
        novo_item = ItemPreventiva(
            modelo_id=modelo_id,
            numero_item=str(proximo_numero),
            descricao=descricao,
            observacoes=request.form.get('observacoes', ''),
            tipo_resposta=request.form.get('tipo_resposta', 'SIM_NAO'),
            unidade=request.form.get('unidade', ''),
            valor_minimo=Decimal(request.form.get('valor_minimo', 0)) if request.form.get('valor_minimo') else None,
            valor_maximo=Decimal(request.form.get('valor_maximo', 0)) if request.form.get('valor_maximo') else None,
            valor_nominal=Decimal(request.form.get('valor_nominal', 0)) if request.form.get('valor_nominal') else None,
            ordem=proximo_numero
        )
        
        db.session.add(novo_item)
        db.session.commit()
        
        flash('Item adicionado com sucesso', 'success')
        return redirect(url_for('preventiva.editar_modelo', modelo_id=modelo_id))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao criar item: {str(e)}', 'danger')
        return redirect(url_for('preventiva.editar_modelo', modelo_id=modelo_id))


@preventiva_bp.route('/item/<int:item_id>/editar', methods=['POST'])
@login_required
def editar_item(item_id):
    """Edita um item"""
    item = ItemPreventiva.query.get_or_404(item_id)
    
    try:
        item.descricao = request.form.get('descricao', '').strip()
        item.observacoes = request.form.get('observacoes', '')
        item.tipo_resposta = request.form.get('tipo_resposta', 'SIM_NAO')
        item.unidade = request.form.get('unidade', '')
        item.valor_minimo = Decimal(request.form.get('valor_minimo', 0)) if request.form.get('valor_minimo') else None
        item.valor_maximo = Decimal(request.form.get('valor_maximo', 0)) if request.form.get('valor_maximo') else None
        item.valor_nominal = Decimal(request.form.get('valor_nominal', 0)) if request.form.get('valor_nominal') else None
        
        db.session.commit()
        
        flash('Item atualizado com sucesso', 'success')
        return redirect(url_for('preventiva.editar_modelo', modelo_id=item.modelo_id))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao atualizar item: {str(e)}', 'danger')
        return redirect(request.referrer or url_for('preventiva.listar_modelos'))


@preventiva_bp.route('/item/<int:item_id>/deletar', methods=['POST'])
@login_required
def deletar_item(item_id):
    """Deleta um item"""
    item = ItemPreventiva.query.get_or_404(item_id)
    modelo_id = item.modelo_id
    
    try:
        db.session.delete(item)
        db.session.commit()
        flash('Item removido com sucesso', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao remover item: {str(e)}', 'danger')
    
    return redirect(url_for('preventiva.editar_modelo', modelo_id=modelo_id))


# ==================== EXECUÇÃO DE PREVENTIVAS ====================

@preventiva_bp.route('/execucoes', methods=['GET'])
@login_required
def listar_execucoes():
    """Lista execuções de preventivas"""
    pagina = request.args.get('pagina', 1, type=int)
    status = request.args.get('status', '', type=str)
    modelo_id = request.args.get('modelo_id', '', type=int)
    setor = request.args.get('setor', '', type=str)
    
    query = ExecutaoPreventiva.query
    
    if status:
        query = query.filter_by(status=status)
    
    if modelo_id:
        query = query.filter_by(modelo_id=modelo_id)
    
    if setor:
        query = query.join(ModeloPreventiva).filter(ModeloPreventiva.setor == setor)
    
    execucoes = query.order_by(ExecutaoPreventiva.data_planejamento.desc()).paginate(page=pagina, per_page=20)
    
    modelos = ModeloPreventiva.query.filter_by(ativo=True).all()
    
    return render_template('preventiva_execucoes.html',
                         execucoes=execucoes,
                         modelos=modelos,
                         filtro_status=status,
                         filtro_modelo_id=modelo_id,
                         filtro_setor=setor)


@preventiva_bp.route('/execucoes/nova', methods=['GET', 'POST'])
@login_required
def criar_execucao():
    """Cria uma nova execução de preventiva"""
    if request.method == 'POST':
        try:
            modelo_id = request.form.get('modelo_id', type=int)
            numero_os = request.form.get('numero_os', '').strip()
            
            if not modelo_id or not numero_os:
                flash('Modelo e Número OS são obrigatórios', 'danger')
                return redirect(request.referrer or url_for('preventiva.criar_execucao'))
            
            # Verificar se OS já existe
            if ExecutaoPreventiva.query.filter_by(numero_os=numero_os).first():
                flash(f'OS "{numero_os}" já registrada', 'danger')
                return redirect(request.referrer or url_for('preventiva.criar_execucao'))
            
            modelo = ModeloPreventiva.query.get_or_404(modelo_id)
            
            # Parse datas
            # Tentar primeiro com ISO (data_planejamento_iso), depois com DD/MM/YYYY (data_planejamento)
            data_planejamento_str = request.form.get('data_planejamento_iso') or request.form.get('data_planejamento', '')
            
            try:
                if 'data_planejamento_iso' in request.form:
                    # Formato ISO: YYYY-MM-DD
                    data_planejamento = datetime.strptime(data_planejamento_str, '%Y-%m-%d').date()
                else:
                    # Formato brasileiro: DD/MM/YYYY
                    data_planejamento = datetime.strptime(data_planejamento_str, '%d/%m/%Y').date()
            except ValueError:
                # Fallback para data de hoje
                data_planejamento = hoje()
            
            # Calcular semana ISO
            semana = data_planejamento.isocalendar()[1]
            
            nova_execucao = ExecutaoPreventiva(
                modelo_id=modelo_id,
                numero_os=numero_os,
                data_planejamento=data_planejamento,
                tecnico=request.form.get('tecnico', '').strip(),
                supervisor=request.form.get('supervisor', '').strip(),
                status='Planejada',
                semana=semana,
                observacoes_gerais=request.form.get('observacoes_gerais', '')
            )
            
            db.session.add(nova_execucao)
            db.session.commit()
            
            flash(f'Execução OS{numero_os} criada com sucesso', 'success')
            return redirect(url_for('preventiva.registrar_execucao', execucao_id=nova_execucao.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao criar execução: {str(e)}', 'danger')
            return redirect(request.referrer or url_for('preventiva.listar_execucoes'))
    
    modelos = ModeloPreventiva.query.filter_by(ativo=True).all()
    return render_template('preventiva_execucao_form.html', modelos=modelos)


@preventiva_bp.route('/execucoes/<int:execucao_id>/registrar', methods=['GET', 'POST'])
@login_required
def registrar_execucao(execucao_id):
    """Registra respostas de itens em uma execução"""
    execucao = ExecutaoPreventiva.query.get_or_404(execucao_id)
    modelo = execucao.modelo
    itens = ItemPreventiva.query.filter_by(modelo_id=modelo.id).order_by(ItemPreventiva.ordem).all()
    
    if request.method == 'POST':
        try:
            # Atualizar dados de execução
            data_execucao_str = request.form.get('data_execucao_iso') or request.form.get('data_execucao', '')
            if data_execucao_str:
                try:
                    if 'data_execucao_iso' in request.form:
                        execucao.data_execucao = datetime.strptime(data_execucao_str, '%Y-%m-%d').date()
                    else:
                        execucao.data_execucao = datetime.strptime(data_execucao_str, '%d/%m/%Y').date()
                except ValueError:
                    pass
            
            hora_inicio_str = request.form.get('hora_inicio', '')
            if hora_inicio_str:
                execucao.hora_inicio = datetime.strptime(hora_inicio_str, '%H:%M').time()
            
            hora_fim_str = request.form.get('hora_fim', '')
            if hora_fim_str:
                execucao.hora_fim = datetime.strptime(hora_fim_str, '%H:%M').time()
            
            execucao.tecnico = request.form.get('tecnico', '').strip()
            execucao.supervisor = request.form.get('supervisor', '').strip()
            execucao.observacoes_gerais = request.form.get('observacoes_gerais', '')
            
            if execucao.data_execucao and execucao.data_planejamento:
                execucao.calcular_dias_atraso()
            
            # Calcular duração
            execucao.calcular_duracao()
            
            # Registrar respostas de cada item
            em_conformidade_todas = True
            respostas_salvas = 0
            
            for item in itens:
                resposta_str = request.form.get(f'resposta_item_{item.id}', '').strip()
                
                if resposta_str:
                    # Verificar se já existe resposta
                    resposta = RespostaItemPreventiva.query.filter_by(
                        execucao_id=execucao_id,
                        item_id=item.id
                    ).first()
                    
                    if not resposta:
                        resposta = RespostaItemPreventiva(
                            execucao_id=execucao_id,
                            item_id=item.id
                        )
                        db.session.add(resposta)
                    
                    resposta.resposta = resposta_str
                    resposta.observacoes = request.form.get(f'obs_item_{item.id}', '')
                    resposta.validar_conformidade()
                    
                    if resposta.em_conformidade is False:
                        em_conformidade_todas = False
                    
                    respostas_salvas += 1
            
            execucao.em_conformidade = em_conformidade_todas
            execucao.status = 'Concluída' if respostas_salvas == len(itens) else 'Em Execução'
            
            db.session.commit()
            
            flash(f'Execução registrada com sucesso', 'success')
            return redirect(url_for('preventiva.ver_execucao', execucao_id=execucao_id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao registrar execução: {str(e)}', 'danger')
            return redirect(request.referrer or url_for('preventiva.listar_execucoes'))
    
    # GET - mostrar formulário preenchido
    respostas = {r.item_id: r for r in execucao.respostas_itens}
    
    return render_template('preventiva_registrar_execucao.html',
                         execucao=execucao,
                         modelo=modelo,
                         itens=itens,
                         respostas=respostas)


@preventiva_bp.route('/execucoes/<int:execucao_id>', methods=['GET'])
@login_required
def ver_execucao(execucao_id):
    """Visualiza detalhes de uma execução"""
    execucao = ExecutaoPreventiva.query.get_or_404(execucao_id)
    modelo = execucao.modelo
    itens = ItemPreventiva.query.filter_by(modelo_id=modelo.id).order_by(ItemPreventiva.ordem).all()
    respostas = {r.item_id: r for r in execucao.respostas_itens}
    
    return render_template('preventiva_ver_execucao.html',
                         execucao=execucao,
                         modelo=modelo,
                         itens=itens,
                         respostas=respostas)


@preventiva_bp.route('/execucoes/<int:execucao_id>/cancelar', methods=['POST'])
@login_required
def cancelar_execucao(execucao_id):
    """Cancela uma execução"""
    execucao = ExecutaoPreventiva.query.get_or_404(execucao_id)
    
    try:
        execucao.status = 'Cancelada'
        execucao.justificativa_atraso = request.form.get('motivo', '')
        db.session.commit()
        
        flash(f'Execução OS{execucao.numero_os} cancelada', 'success')
        return redirect(url_for('preventiva.ver_execucao', execucao_id=execucao_id))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao cancelar: {str(e)}', 'danger')
        return redirect(request.referrer or url_for('preventiva.listar_execucoes'))


# ==================== RELATÓRIOS ====================

@preventiva_bp.route('/relatorios', methods=['GET'])
@login_required
def relatorios():
    """Dashboard de relatórios de preventivas"""
    # Estatísticas gerais
    total_modelos = ModeloPreventiva.query.count()
    total_execucoes = ExecutaoPreventiva.query.count()
    execucoes_concluidas = ExecutaoPreventiva.query.filter_by(status='Concluída').count()
    execucoes_em_atraso = ExecutaoPreventiva.query.filter(
        ExecutaoPreventiva.dias_de_atraso > 0
    ).count()
    
    # Conformidade geral
    execucoes_conforme = ExecutaoPreventiva.query.filter_by(em_conformidade=True).count()
    taxa_conformidade = (execucoes_conforme / total_execucoes * 100) if total_execucoes > 0 else 0
    
    # Ultimas execuções
    ultimas_execucoes = ExecutaoPreventiva.query.order_by(
        ExecutaoPreventiva.data_execucao.desc()
    ).limit(10).all()
    
    return render_template('preventiva_relatorios.html',
                         total_modelos=total_modelos,
                         total_execucoes=total_execucoes,
                         execucoes_concluidas=execucoes_concluidas,
                         execucoes_em_atraso=execucoes_em_atraso,
                         taxa_conformidade=taxa_conformidade,
                         ultimas_execucoes=ultimas_execucoes)


@preventiva_bp.route('/tipos-manutencao', methods=['GET', 'POST'])
@login_required
def gerenciar_tipos():
    """Gerencia tipos de manutenção"""
    if request.method == 'POST':
        try:
            nome = request.form.get('nome', '').strip()
            if not nome or TipoManutencao.query.filter_by(nome=nome).first():
                flash('Nome inválido ou já existe', 'danger')
                return redirect(request.referrer or url_for('preventiva.gerenciar_tipos'))
            
            novo_tipo = TipoManutencao(
                nome=nome,
                descricao=request.form.get('descricao', ''),
                setor=request.form.get('setor', '')
            )
            
            db.session.add(novo_tipo)
            db.session.commit()
            flash(f'Tipo "{nome}" criado', 'success')
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erro: {str(e)}', 'danger')
        
        return redirect(url_for('preventiva.gerenciar_tipos'))
    
    tipos = TipoManutencao.query.all()
    return render_template('preventiva_tipos_manutencao.html', tipos=tipos)


# ==================== API - Puxar dados do modelo ====================

@preventiva_bp.route('/api/modelo/<int:modelo_id>/dados', methods=['GET'])
@login_required
def api_dados_modelo(modelo_id):
    """API que retorna dados completos do modelo: equipamentos, atividades, etc"""
    modelo = ModeloPreventiva.query.get_or_404(modelo_id)
    
    # Puxar equipamentos e atividades associadas ao modelo
    atividades = AtividadePreventiva.query.filter_by(
        modelo_id=modelo_id,
        ativo=True
    ).order_by(AtividadePreventiva.ordem).all()
    
    # Extrair equipamentos únicos
    equipamentos_unicos = {}
    for atividade in atividades:
        if atividade.equipamento_id not in equipamentos_unicos:
            equipamentos_unicos[atividade.equipamento_id] = atividade.equipamento.to_dict()
    
    # Montar resposta JSON
    return jsonify({
        'sucesso': True,
        'modelo': {
            'id': modelo.id,
            'codigo': modelo.codigo,
            'titulo': modelo.titulo,
            'descricao': modelo.descricao,
            'tipo_manutencao': modelo.tipo_manutencao.nome if modelo.tipo_manutencao else None,
            'duracao_estimada_minutos': modelo.duracao_estimada_minutos,
            'responsavel_padrao': modelo.responsavel_padrao,
            'setor': modelo.setor
        },
        'equipamentos': list(equipamentos_unicos.values()),
        'atividades': [a.to_dict() for a in atividades],
        'total_equipamentos': len(equipamentos_unicos),
        'total_atividades': len(atividades)
    })


