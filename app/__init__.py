from flask import Flask, render_template, redirect, request, url_for, flash, session
from flask_cors import CORS
from config.config import config
from datetime import datetime, timedelta
from flask_login import LoginManager, current_user, login_user, logout_user
from sqlalchemy import inspect, text, func
from sqlalchemy.exc import OperationalError
from app.access_control import ACCESS_PAGES
from app.utils.timezone import agora, hoje
import os

# Flag global para evitar múltiplas execuções de ensure_schema_compatibility
_SCHEMA_CHECKED = False

LEGACY_ACCESS_ALIASES = {
    'maquinas_tecelagem': ('maquinas',),
    'maquinas_rafibag': ('maquinas',),
    'funcionarios_tecelagem': ('funcionarios',),
    'funcionarios_rafibag': ('funcionarios',),
    'nao_conforme_tecelagem': ('nao_conforme',),
    'nao_conforme_rafibag': ('nao_conforme',),
    'nao_conforme_supra': ('nao_conforme',),
    'leituras_tec_leve': ('leituras',),
    'metas_tec_leve': ('metas',),
    'maquinas_tec_leve': ('maquinas_tecelagem',),
    'tipos_tecidos_tec_leve': ('tipos_tecidos',),
    'relatorios_tec_leve': ('relatorios',),
    'relatorio_premiacoes_tec_leve': ('relatorio_premiacoes',),
    'historico_tec_leve': ('historico',),
    'checklist_expedicao': ('expedicao',)
}

PAGE_ENDPOINTS = {
    'maquinas_tecelagem': 'maquinas_rafibag',
    'maquinas_rafibag': 'maquinas',
    'funcionarios_tecelagem': 'funcionarios',
    'funcionarios_rafibag': 'funcionarios_rafibag',
    'nao_conforme_tecelagem': 'nao_conforme',
    'nao_conforme_rafibag': 'nao_conforme_rafibag',
    'nao_conforme_supra': 'nao_conforme_supra',
    'paradas_polijuta': 'paradas_polijuta',
    'manutencao_polijuta': 'manutencao_polijuta',
    'manuais_manutencao_polijuta': 'manuais_manutencao_polijuta',
    'mtbf_mttr_polijuta': 'mtbf_mttr_polijuta',
    'producao_extrusao': 'extrusao.producao_extrusao',
    'conversor_extrusao': 'extrusao.conversor_extrusao',
    'residuo_extrusao': 'extrusao.residuo_extrusao',
    'graficos_extrusao': 'extrusao.graficos_extrusao',
    'historico_bobinadeiras_extrusao': 'extrusao.historico_bobinadeiras_extrusao',
    'manutencao_extrusao': 'extrusao.manutencao_extrusao',
}

def create_app(config_name='default'):
    """Factory function para criar a aplicação Flask"""
    INACTIVITY_TIMEOUT_SECONDS = 30 * 60  # 30 minutos

    app = Flask(
        __name__,
        template_folder='templates',
        static_folder='static'
    )

    # Carregar configurações
    app.config.from_object(config[config_name])
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=12)  # 12 horas (controle real é por inatividade)
    
    # Otimizações de pool de conexões PostgreSQL
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_size': 5,         # Número de conexões mantidas no pool
        'max_overflow': 10,     # Conexões extras permitidas em picos
        'pool_timeout': 30,     # Timeout para obter conexão do pool
        'pool_recycle': 3600,   # Reciclar conexões após 1 hora
        'pool_pre_ping': True,  # Verificar se conexão está viva antes de usar
        'echo': False           # Desabilitar log de SQL (reduz overhead)
    }

    # Importar modelos e extensões que dependem de app
    from app.models.user import User, db
    from app.models import monitor as _monitor_models  # garante criação das tabelas
    from app.models import expedicao as _expedicao_models  # garante criação da tabela de expedição

    # Inicializar extensões
    db.init_app(app)
    
    # Garantir que as conexões sejam sempre fechadas após cada request
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        """Remove a sessão do banco após cada request para liberar conexões"""
        db.session.remove()
    
    # Garantir rollback em caso de erro
    @app.teardown_request
    def handle_db_errors(error=None):
        """Garantir rollback automático em caso de exceção"""
        if error is not None:
            try:
                db.session.rollback()
            except Exception:
                pass

    login_manager = LoginManager(app)
    login_manager.login_view = 'login'

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return User.query.get(int(user_id))
        except (ValueError, TypeError):
            return None

    # Configurar CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    @app.before_request
    def refresh_session_timeout():
        if not current_user.is_authenticated:
            return None

        # Não atualizar timestamp para a rota de check-session
        # pois ela é apenas uma verificação passiva
        if request.endpoint == 'check_session':
            return None

        now_ts = agora().timestamp()
        last_activity = session.get('last_activity')

        if last_activity is not None:
            try:
                elapsed = now_ts - float(last_activity)
                if elapsed > INACTIVITY_TIMEOUT_SECONDS:
                    logout_user()
                    session.clear()
                    return redirect(url_for('login'))
            except (ValueError, TypeError):
                pass

        session['last_activity'] = now_ts

    @app.before_request
    def require_login_for_app():
        # Permitir acesso às rotas públicas básicas (incluindo debug temporário)
        if request.endpoint in {'login', 'logout', 'static', 'favicon', 'check_session', 'migrate.add_coringa_column', 'producao.fix_celula_corte'}:
            return None

        # Endpoints públicos de manuais — acessíveis via QR Code sem login
        PUBLIC_MANUAIS_ENDPOINTS = {
            'manuais.servir_arquivo_polijuta',
            'manuais.servir_qr_polijuta',
            'manuais.download_qr_polijuta',
        }
        if request.endpoint in PUBLIC_MANUAIS_ENDPOINTS:
            return None

        if current_user.is_authenticated:
            return None

        # Para API, retornar 401 JSON
        if request.path.startswith('/api'):
            return {'error': 'Unauthorized'}, 401

        # Para páginas, redirecionar para login
        return redirect(url_for('login', next=request.path))

    def has_page_access(page_key):
        try:
            # current_user may be an anonymous proxy without `can_access` during
            # unauthenticated requests (e.g. login page). Guard access accordingly.
            can = getattr(current_user, 'can_access', None)
            if callable(can) and can(page_key):
                return True

            for legacy_key in LEGACY_ACCESS_ALIASES.get(page_key, ()): 
                if callable(can) and can(legacy_key):
                    return True

            # Default: deny access for anonymous users, allow for authenticated
            # users with empty access list handled by User.can_access.
            if hasattr(current_user, 'is_authenticated') and current_user.is_authenticated:
                # If user is authenticated but none of the checks matched, deny.
                return False

            return False
        except Exception:
            return False

    # Disponibilizar has_page_access em todos os templates
    @app.context_processor
    def inject_access_control():
        return dict(has_page_access=has_page_access)

    @app.before_request
    def enforce_admin_for_users_api():
        if request.path.startswith('/api/users') and not current_user.admin:
            return {'error': 'Forbidden'}, 403
    
    # Rotas principais
    @app.route('/')
    def index():
        if not has_page_access('index'):
            for page_key in ACCESS_PAGES.keys():
                if has_page_access(page_key):
                    endpoint = PAGE_ENDPOINTS.get(page_key, page_key)
                    return redirect(url_for(endpoint))
            logout_user()
            return redirect(url_for('login'))
        return render_template('base.html', page_title='Dashboard')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        if request.method == 'POST':
            try:
                username = (request.form.get('username') or '').strip()
                password = request.form.get('password') or ''
                
                # Buscar usuário ignorando maiúsculas/minúsculas
                user = User.query.filter(func.lower(User.username) == func.lower(username)).first()

                if user and user.ativo and user.check_password(password):
                    user.ultimo_login = agora()
                    db.session.commit()
                    login_user(user)
                    session.permanent = True
                    session['last_activity'] = agora().timestamp()
                    next_url = request.args.get('next') or url_for('index')
                    return redirect(next_url)

                flash('Usuario ou senha invalidos.', 'error')
            except OperationalError:
                db.session.rollback()
                flash('Não foi possível conectar ao banco de dados. Verifique o PostgreSQL e a DATABASE_URL.', 'error')

        return render_template('login.html', page_title='Login')

    @app.route('/logout', methods=['GET', 'POST'])
    def logout():
        logout_user()
        session.clear()
        return redirect(url_for('login'))
    
    @app.route('/api/check-session')
    def check_session():
        """Endpoint para verificar se a sessão do usuário está ativa"""
        from flask import jsonify
        return jsonify({
            'authenticated': current_user.is_authenticated,
            'user_id': current_user.id if current_user.is_authenticated else None
        })
    
    @app.route('/favicon.ico')
    def favicon():
        return '', 204
    
    # Rotas para páginas principais
    @app.route('/leituras')
    def leituras():
        if not has_page_access('leituras'):
            return redirect(url_for('login'))
        return render_template('leituras.html', page_title='Leituras de Contador')
    
    @app.route('/maquinas')
    def maquinas():
        if not has_page_access('maquinas_tecelagem'):
            return redirect(url_for('login'))
        return render_template('maquinas.html', page_title='Máquinas Tecelagem')

    @app.route('/maquinas-rafibag')
    def maquinas_rafibag():
        if not has_page_access('maquinas_rafibag'):
            return redirect(url_for('login'))
        return render_template('maquinas_rafibag.html', page_title='Máquinas Tecelagem Bag')
    
    @app.route('/produtos')
    def produtos():
        if not has_page_access('produtos'):
            return redirect(url_for('login'))
        return render_template('produtos.html', page_title='Produtos')
    
    @app.route('/funcionarios')
    def funcionarios():
        if not has_page_access('funcionarios_tecelagem'):
            return redirect(url_for('login'))
        return render_template('funcionarios.html', page_title='Funcionários Tecelagem Bag')

    @app.route('/funcionarios-rafibag')
    def funcionarios_rafibag():
        if not has_page_access('funcionarios_rafibag'):
            return redirect(url_for('login'))
        return render_template('funcionarios_rafibag.html', page_title='Funcionários Rafibag')

    @app.route('/producao-celula-corte')
    def producao_celula_corte():
        if not has_page_access('producao_celula_corte'):
            return redirect(url_for('login'))
        return render_template('celula_corte_grade.html', page_title='Produção Célula Corte')

    @app.route('/users')
    def users_page():
        if not current_user.is_authenticated or not current_user.admin:
            return redirect(url_for('login'))
        access_sections = {
            'polijuta': {
                'title': 'POLIJUTA',
                'groups': [
                    {
                        'title': 'Produção Tecelagem Bag',
                        'pages': ['leituras', 'metas', 'refugos']
                    },
                    {
                        'title': 'Recursos Tecelagem Bag',
                        'pages': ['maquinas_tecelagem', 'funcionarios_tecelagem', 'produtos', 'tipos_tecidos']
                    },
                    {
                        'title': 'Relatórios Tecelagem Bag',
                        'pages': ['index', 'relatorios', 'relatorio_premiacoes', 'historico']
                    },
                    {
                        'title': 'Manutenção Tecelagem Bag',
                        'pages': ['paradas_polijuta']
                    },
                    {
                        'title': 'Extrusão',
                        'pages': ['producao_extrusao', 'conversor_extrusao', 'residuo_extrusao', 'graficos_extrusao', 'manutencao_extrusao', 'historico_bobinadeiras_extrusao']
                    },
                    {
                        'title': 'Acabamento',
                        'pages': ['lancamentos_acabamento', 'maquinas_acabamento', 'funcionarios_acabamento', 'relatorios_acabamento', 'relatorio_premiacoes_acabamento', 'historico_acabamento']
                    },
                    {
                        'title': 'Qualidade Polijuta',
                        'pages': ['nao_conforme_tecelagem', 'ata_polijuta']
                    },
                    {
                        'title': 'Manutenção Polijuta',
                        'pages': ['paradas_all_polijuta', 'manutencao_polijuta', 'manuais_manutencao_polijuta', 'mtbf_mttr_polijuta']
                    },
                    {
                        'title': 'Produção Tecelagem Leve',
                        'pages': ['leituras_tec_leve', 'metas_tec_leve']
                    },
                    {
                        'title': 'Recursos Tecelagem Leve',
                        'pages': ['maquinas_tec_leve', 'tipos_tecidos_tec_leve', 'funcionarios_tec_leve']
                    },
                    {
                        'title': 'Relatórios Tecelagem Leve',
                        'pages': ['relatorios_tec_leve', 'relatorio_premiacoes_tec_leve', 'historico_tec_leve']
                    },
                    {
                        'title': 'Segurança do Trabalho',
                        'pages': ['cadastro_epi', 'solicitacao_epi', 'liberacao_epi', 'ata_seguranca']
                    },
                ],
                'pages': ['index', 'leituras', 'metas', 'refugos', 'producao_extrusao', 'conversor_extrusao', 'residuo_extrusao', 
                          'graficos_extrusao', 'manutencao_extrusao', 'historico_bobinadeiras_extrusao', 'nao_conforme_tecelagem', 
                          'maquinas_tecelagem', 'funcionarios_tecelagem', 'produtos', 'tipos_tecidos', 'relatorios', 'relatorio_premiacoes', 
                          'historico', 'lancamentos_acabamento', 'maquinas_acabamento', 'funcionarios_acabamento', 'relatorios_acabamento', 
                          'relatorio_premiacoes_acabamento', 'historico_acabamento', 'paradas_polijuta', 'paradas_all_polijuta', 
                          'manutencao_polijuta', 'manuais_manutencao_polijuta', 'mtbf_mttr_polijuta', 'ata_polijuta', 'leituras_tec_leve', 
                          'metas_tec_leve', 'maquinas_tec_leve', 'tipos_tecidos_tec_leve', 'funcionarios_tec_leve', 'relatorios_tec_leve', 
                          'relatorio_premiacoes_tec_leve', 'historico_tec_leve', 'cadastro_epi', 'solicitacao_epi', 'liberacao_epi', 
                          'ata_seguranca']
            },
            'rafibag': {
                'title': 'RAFIBAG',
                'groups': [
                    {
                        'title': 'Produção Célula Corte',
                        'pages': ['producao_celula_corte', 'refugos_rafibag']
                    },
                    {
                        'title': 'Manutenção',
                        'pages': ['paradas', 'manutencao', 'mtbf_mttr']
                    },
                    {
                        'title': 'Qualidade',
                        'pages': ['nao_conforme_rafibag', 'ata_rafibag']
                    },
                    {
                        'title': 'Recursos',
                        'pages': ['maquinas_rafibag', 'funcionarios_rafibag']
                    },
                    {
                        'title': 'Segurança do Trabalho',
                        'pages': ['ata_seguranca_rafibag']
                    }
                ],
                'pages': ['producao_celula_corte', 'refugos_rafibag', 'paradas', 'manutencao', 'mtbf_mttr', 'nao_conforme_rafibag', 'ata_rafibag', 'maquinas_rafibag', 'funcionarios_rafibag', 'ata_seguranca_rafibag']
            },
            'supra': {
                'title': 'SUPRA',
                'groups': [
                    {
                        'title': 'Produção Tecelagem Bag',
                        'pages': ['leituras_supra', 'metas_supra']
                    },
                    {
                        'title': 'Recursos Tecelagem Bag',
                        'pages': ['maquinas_supra', 'produtos_supra', 'tipos_tecidos_supra', 'funcionarios_supra']
                    },
                    {
                        'title': 'Relatórios Tecelagem Bag',
                        'pages': ['relatorios_supra', 'relatorio_premiacoes_supra', 'historico_supra']
                    },
                    {
                        'title': 'Aparas',
                        'pages': ['aparas_supra']
                    },
                    {
                        'title': 'Qualidade',
                        'pages': ['nao_conforme_supra', 'ata_supra']
                    }
                ],
                'pages': ['leituras_supra', 'metas_supra', 'maquinas_supra', 'produtos_supra', 'tipos_tecidos_supra', 'relatorios_supra', 'relatorio_premiacoes_supra', 'historico_supra', 'funcionarios_supra', 'aparas_supra', 'nao_conforme_supra', 'ata_supra']
            }
        }

        # Garantir que todas as páginas definidas em ACCESS_PAGES apareçam em alguma seção
        used_pages = set()
        for section in access_sections.values():
            for page_key in section.get('pages', []):
                used_pages.add(page_key)

        missing_pages = [key for key in ACCESS_PAGES.keys() if key not in used_pages]

        if missing_pages:
            access_sections['outros'] = {
                'title': 'Outros acessos',
                'pages': missing_pages
            }

        return render_template(
            'users.html',
            page_title='Usuários do App',
            access_pages=ACCESS_PAGES,
            access_sections=access_sections
        )
    
    @app.route('/metas')
    def metas():
        if not has_page_access('metas'):
            return redirect(url_for('login'))
        return render_template('metas.html', page_title='Metas de Premiação')
    
    @app.route('/tipos-tecidos')
    def tipos_tecidos():
        if not has_page_access('tipos_tecidos'):
            return redirect(url_for('login'))
        return render_template('tipos_tecidos.html', page_title='Tipos de Tecidos')

    @app.route('/produtos-supra')
    def produtos_supra():
        if not has_page_access('produtos_supra'):
            return redirect(url_for('login'))
        return render_template('produtos.html', page_title='Produtos')

    @app.route('/tipos-tecidos-supra')
    def tipos_tecidos_supra():
        if not has_page_access('tipos_tecidos_supra'):
            return redirect(url_for('login'))
        return render_template('tipos_tecidos.html', page_title='Tipos de Tecidos')
    
    @app.route('/paradas')
    def paradas():
        if not has_page_access('paradas'):
            return redirect(url_for('login'))
        return render_template('paradas.html', page_title='Paradas de Máquina')
    
    @app.route('/paradas-polijuta')
    def paradas_polijuta():
        if not has_page_access('paradas_polijuta'):
            return redirect(url_for('login'))
        return render_template('paradas.html', page_title='Paradas de Máquina - Polijuta')
    
    @app.route('/paradas-all-polijuta')
    def paradas_all_polijuta():
        if not has_page_access('paradas_all_polijuta'):
            return redirect(url_for('login'))
        return render_template('paradas_all_polijuta.html', page_title='Paradas de Máquinas - Todos os Setores (Polijuta)')

    @app.route('/manutencao')
    def manutencao():
        if not has_page_access('manutencao'):
            return redirect(url_for('login'))
        return render_template('manutencao.html', page_title='Controle de Manução')
    
    @app.route('/manutencao-polijuta')
    def manutencao_polijuta():
        if not has_page_access('manutencao_polijuta'):
            return redirect(url_for('login'))
        return render_template('manutencao.html', page_title='Controle de Manutenção - Polijuta')

    @app.route('/manuais-manutencao-polijuta')
    def manuais_manutencao_polijuta():
        if not has_page_access('manuais_manutencao_polijuta'):
            return redirect(url_for('login'))
        return render_template('manuais_manutencao_polijuta.html', page_title='Manuais de Manutenção - Polijuta')

    @app.route('/relatorios')
    def relatorios():
        if not has_page_access('relatorios'):
            return redirect(url_for('login'))
        return render_template('relatorios.html', page_title='Relatórios')
    
    @app.route('/relatorio-premiacoes')
    def relatorio_premiacoes():
        if not has_page_access('relatorio_premiacoes'):
            return redirect(url_for('login'))
        return render_template('relatorio_premiacoes.html', page_title='Relatório de Premiações')
    
    @app.route('/historico')
    def historico():
        if not has_page_access('historico'):
            return redirect(url_for('login'))
        return render_template('historico.html', page_title='Histórico')
    
    @app.route('/mtbf-mttr')
    def mtbf_mttr():
        if not has_page_access('mtbf_mttr'):
            return redirect(url_for('login'))
        return render_template('mtbf_mttr.html', page_title='MTBF & MTTR')
    
    @app.route('/graficos-relatorios-polijuta')
    def mtbf_mttr_polijuta():
        if not has_page_access('mtbf_mttr_polijuta'):
            return redirect(url_for('login'))
        return render_template('mtbf_mttr.html', page_title='Gráficos e Relatórios')
    
    @app.route('/refugos')
    def refugos():
        if not has_page_access('refugos'):
            return redirect(url_for('login'))
        return render_template('refugos.html', page_title='Refugos')
    
    @app.route('/refugos-rafibag')
    def refugos_rafibag():
        if not has_page_access('refugos_rafibag'):
            return redirect(url_for('login'))
        return render_template('refugos_rafibag.html', page_title='Refugos - RAFIBAG')
    
    @app.route('/ata-polijuta')
    def ata_polijuta():
        if not has_page_access('ata_polijuta'):
            return redirect(url_for('login'))
        return render_template('ata.html', page_title='Ata - Polijuta')
    
    @app.route('/ata-supra')
    def ata_supra():
        if not has_page_access('ata_supra'):
            return redirect(url_for('login'))
        return render_template('ata_supra.html', page_title='Ata - Supra')

    @app.route('/ata-rafibag')
    def ata_rafibag():
        if not has_page_access('ata_rafibag'):
            return redirect(url_for('login'))
        return render_template('ata_rafibag.html', page_title='Ata - Rafibag')
    
    @app.route('/nao-conforme')
    def nao_conforme():
        if not has_page_access('nao_conforme_tecelagem'):
            return redirect(url_for('login'))
        return render_template(
            'nao_conforme.html',
            page_title='Liberação de Produto - Tecelagem Bag',
            nao_conforme_setor='',
            nao_conforme_setor_label='Tecelagem Bag',
            nao_conforme_setor_fixo=False,
            nao_conforme_api_base='/api/nao-conforme'
        )

    @app.route('/nao-conforme-rafibag')
    def nao_conforme_rafibag():
        if not has_page_access('nao_conforme_rafibag'):
            return redirect(url_for('login'))
        return render_template(
            'nao_conforme.html',
            page_title='Liberação de Produto - Rafibag',
            nao_conforme_setor='',
            nao_conforme_setor_label='Rafibag',
            nao_conforme_setor_fixo=False,
            nao_conforme_api_base='/api/nao-conforme-rafibag'
        )

    @app.route('/nao-conforme-supra')
    def nao_conforme_supra():
        if not has_page_access('nao_conforme_supra'):
            return redirect(url_for('login'))
        return render_template(
            'nao_conforme.html',
            page_title='Liberação de Produto - Supra',
            nao_conforme_setor='SUPRA',
            nao_conforme_setor_label='Supra',
            nao_conforme_setor_fixo=True,
            nao_conforme_api_base='/api/nao-conforme-supra'
        )

    @app.route('/lancamentos-acabamento')
    def lancamentos_acabamento():
        if not has_page_access('lancamentos_acabamento'):
            return redirect(url_for('login'))
        return render_template('lancamentos_acabamento.html', page_title='Lançamentos Acabamento')

    @app.route('/maquinas-acabamento')
    def maquinas_acabamento():
        if not has_page_access('maquinas_acabamento'):
            return redirect(url_for('login'))
        return render_template('maquinas_acabamento.html', page_title='Máquinas Acabamento')

    @app.route('/funcionarios-acabamento')
    def funcionarios_acabamento():
        if not has_page_access('funcionarios_acabamento'):
            return redirect(url_for('login'))
        return render_template('funcionarios_acabamento.html', page_title='Funcionários Acabamento')

    @app.route('/relatorios-acabamento')
    def relatorios_acabamento():
        if not has_page_access('relatorios_acabamento'):
            return redirect(url_for('login'))
        return render_template('relatorios_acabamento.html', page_title='Relatórios Acabamento')

    @app.route('/relatorio-premiacoes-acabamento')
    def relatorio_premiacoes_acabamento():
        if not has_page_access('relatorio_premiacoes_acabamento'):
            return redirect(url_for('login'))
        return render_template('relatorio_premiacoes_acabamento.html', page_title='Relatório de Premiações Acabamento')

    @app.route('/historico-acabamento')
    def historico_acabamento():
        if not has_page_access('historico_acabamento'):
            return redirect(url_for('login'))
        return render_template('historico_acabamento.html', page_title='Histórico Acabamento')

    # Rotas SUPRA Tecelagem Bag
    @app.route('/leituras-supra')
    def leituras_supra():
        if not has_page_access('leituras_supra'):
            return redirect(url_for('login'))
        return render_template('leituras.html', page_title='Leituras do Contador - Supra', page_setor='SUPRA')

    @app.route('/maquinas-supra')
    def maquinas_supra():
        if not has_page_access('maquinas_supra'):
            return redirect(url_for('login'))
        return render_template('maquinas.html', page_title='Máquinas Tecelagem - Supra', page_setor='SUPRA')

    @app.route('/metas-supra')
    def metas_supra():
        if not has_page_access('metas_supra'):
            return redirect(url_for('login'))
        return render_template('metas.html', page_title='Metas de Premiação - Supra', page_setor='SUPRA')

    @app.route('/relatorios-supra')
    def relatorios_supra():
        if not has_page_access('relatorios_supra'):
            return redirect(url_for('login'))
        return render_template('relatorios.html', page_title='Relatórios - Supra', page_setor='SUPRA')

    @app.route('/relatorio-premiacoes-supra')
    def relatorio_premiacoes_supra():
        if not has_page_access('relatorio_premiacoes_supra'):
            return redirect(url_for('login'))
        return render_template('relatorio_premiacoes.html', page_title='Premiações - Supra', page_setor='SUPRA')

    @app.route('/historico-supra')
    def historico_supra():
        if not has_page_access('historico_supra'):
            return redirect(url_for('login'))
        return render_template('historico.html', page_title='Histórico - Supra', page_setor='SUPRA')

    @app.route('/funcionarios-supra')
    def funcionarios_supra():
        if not has_page_access('funcionarios_supra'):
            return redirect(url_for('login'))
        return render_template('funcionarios_supra.html', page_title='Funcionários - Supra')

    @app.route('/aparas-supra-page')
    def aparas_supra_page():
        if not has_page_access('aparas_supra'):
            return redirect(url_for('login'))
        return render_template('aparas_supra.html', page_title='Controle de Aparas - Supra')


    @app.route('/leituras-tec-leve')
    def leituras_tec_leve():
        if not has_page_access('leituras_tec_leve'):
            return redirect(url_for('login'))
        return render_template('leituras.html', page_title='Leituras do Contador - Tec. Leve', page_setor='TEC_LEVE')

    @app.route('/maquinas-tec-leve')
    def maquinas_tec_leve():
        if not has_page_access('maquinas_tec_leve'):
            return redirect(url_for('login'))
        return render_template('maquinas.html', page_title='Máquinas Tecelagem Leve', page_setor='TEC_LEVE')

    @app.route('/metas-tec-leve')
    def metas_tec_leve():
        if not has_page_access('metas_tec_leve'):
            return redirect(url_for('login'))
        return render_template('metas.html', page_title='Metas de Premiação - Tec. Leve', page_setor='TEC_LEVE')

    @app.route('/relatorios-tec-leve')
    def relatorios_tec_leve():
        if not has_page_access('relatorios_tec_leve'):
            return redirect(url_for('login'))
        return render_template('relatorios.html', page_title='Relatórios - Tec. Leve', page_setor='TEC_LEVE')

    @app.route('/relatorio-premiacoes-tec-leve')
    def relatorio_premiacoes_tec_leve():
        if not has_page_access('relatorio_premiacoes_tec_leve'):
            return redirect(url_for('login'))
        return render_template('relatorio_premiacoes.html', page_title='Premiações - Tec. Leve', page_setor='TEC_LEVE')

    @app.route('/historico-tec-leve')
    def historico_tec_leve():
        if not has_page_access('historico_tec_leve'):
            return redirect(url_for('login'))
        return render_template('historico.html', page_title='Histórico - Tec. Leve', page_setor='TEC_LEVE')

    @app.route('/cadastro-epi')
    def cadastro_epi():
        if not has_page_access('cadastro_epi'):
            return redirect(url_for('login'))
        return render_template('cadastro_epi.html', page_title='Cadastro de EPI')

    @app.route('/solicitacao-epi')
    def solicitacao_epi():
        if not has_page_access('solicitacao_epi'):
            return redirect(url_for('login'))
        return render_template(
            'solicitacao_epi.html',
            page_title='Solicitação de EPI',
            data_hora_atual=agora().strftime('%d/%m/%Y %H:%M:%S'),
        )

    @app.route('/liberacao-epi')
    def liberacao_epi():
        if not has_page_access('liberacao_epi'):
            return redirect(url_for('login'))
        return render_template('liberacao_epi.html', page_title='Liberação de EPI')

    @app.route('/ata-seguranca')
    def ata_seguranca():
        if not has_page_access('ata_seguranca'):
            return redirect(url_for('login'))
        return render_template('ata_seguranca.html', page_title='Ata de Segurança')

    @app.route('/ata-seguranca-rafibag')
    def ata_seguranca_rafibag():
        if not has_page_access('ata_seguranca_rafibag'):
            return redirect(url_for('login'))
        return render_template('ata_seguranca_rafibag.html', page_title='Ata de Segurança — Rafibag')

    @app.route('/documento-epi/<int:epi_id>')
    def documento_epi(epi_id):
        from app.models.epi import SolicitacaoEPI, CadastroEPI, _parse_epis
        registro = SolicitacaoEPI.query.get_or_404(epi_id)
        nomes = _parse_epis(registro.epi_descricao)

        preview = request.args.get('preview') in ['1', 'true', 'yes']

        # Busca dados do cadastro para cada EPI pelo nome (remove sufixo de tamanho, ex: "Luva (M)")
        import re as _re
        epis = []
        for nome in nomes:
            nome_base = _re.sub(r'\s*\([^)]+\)\s*$', '', nome).strip()
            cad = CadastroEPI.query.filter_by(nome=nome_base).first()
            epis.append({
                'nome':       nome,
                'marca':      cad.marca or '' if cad else '',
                'numero_ca':  cad.numero_ca or '' if cad else '',
                'ca_validade': cad.ca_validade.strftime('%d/%m/%Y') if cad and cad.ca_validade else '',
            })

        return render_template('documento_os_epi.html', r=registro, epis=epis, preview=preview)

    # Registrar blueprints
    from app.routes.user import user_bp
    from app.routes.produtos import produtos_bp
    from app.routes.producao import producao_bp
    from app.routes.metas import metas_bp
    from app.routes.funcionarios import funcionarios_bp
    from app.routes.refugos import refugos_bp
    from app.routes.refugos_rafibag import refugos_rafibag_bp
    from app.routes.tipos_tecidos import tipos_tecidos_bp
    from app.routes.nao_conforme import nao_conforme_bp
    from app.routes.atas import atas_bp
    from app.routes.atas_supra import atas_supra_bp
    from app.routes.atas_rafibag import atas_rafibag_bp
    from app.routes.acabamento import acabamento_bp
    from app.routes.celula_corte import celula_corte_bp
    from app.routes.extrusao import extrusao_bp
    from app.routes.monitor import monitor_bp
    from app.routes.manuais import manuais_bp
    from app.routes.expedicao import expedicao_bp
    from app.routes.epi import epi_bp
    from app.routes.atas_seguranca import atas_seguranca_bp
    from app.routes.atas_seguranca_rafibag import atas_seguranca_rafibag_bp
    from app.routes.preventivas import preventiva_bp

    app.register_blueprint(user_bp, url_prefix='/api')
    app.register_blueprint(produtos_bp, url_prefix='/api')
    app.register_blueprint(producao_bp, url_prefix='/api')
    app.register_blueprint(metas_bp, url_prefix='/api')
    app.register_blueprint(funcionarios_bp, url_prefix='/api')
    app.register_blueprint(refugos_bp, url_prefix='/api')
    app.register_blueprint(refugos_rafibag_bp, url_prefix='/api')
    app.register_blueprint(tipos_tecidos_bp, url_prefix='/api')
    app.register_blueprint(nao_conforme_bp, url_prefix='/api')
    app.register_blueprint(atas_bp)
    app.register_blueprint(atas_supra_bp)
    app.register_blueprint(atas_rafibag_bp)
    app.register_blueprint(acabamento_bp, url_prefix='/api')
    app.register_blueprint(celula_corte_bp, url_prefix='/api')
    app.register_blueprint(extrusao_bp)
    app.register_blueprint(monitor_bp)
    app.register_blueprint(manuais_bp)
    app.register_blueprint(expedicao_bp)
    app.register_blueprint(epi_bp, url_prefix='/api')
    app.register_blueprint(atas_seguranca_bp)
    app.register_blueprint(atas_seguranca_rafibag_bp)
    app.register_blueprint(preventiva_bp)

    # Inicializar monitoramento de requests e queries
    from app.utils.query_monitor import setup_monitoring
    setup_monitoring(app)
    
    def ensure_schema_compatibility():
        """Garante colunas necessárias em bancos já existentes."""
        global _SCHEMA_CHECKED
        
        # Se já foi verificado nesta instância, pular
        if _SCHEMA_CHECKED:
            return
        
        # Permitir desabilitar via variável de ambiente (útil em produção)
        if os.environ.get('SKIP_SCHEMA_CHECK') == '1':
            print("[DB] Verificação de schema desabilitada (SKIP_SCHEMA_CHECK=1)")
            _SCHEMA_CHECKED = True
            return
        
        try:
            inspector = inspect(db.engine)

            renames = [
                ('funcionarios', 'funcionarios_tec_bag'),
                ('metas_premiacao', 'metas_premiacao_tec_bag'),
                ('maquinas', 'maquinas_tec_bag'),
                ('paradas_maquina', 'paradas_maquina_rafibag'),
                ('nao_conforme', 'nao_conforme_polijuta'),
                ('refugos', 'refugos_tec_bag'),
                ('tipos_tecidos', 'tipos_tecido_tec_bag')
            ]

            for old_name, new_name in renames:
                try:
                    old_exists = inspector.has_table(old_name)
                    new_exists = inspector.has_table(new_name)

                    # Se nenhuma das duas existe, pular
                    if not old_exists and not new_exists:
                        continue

                    if old_exists and not new_exists:
                        db.session.execute(text(f'ALTER TABLE {old_name} RENAME TO {new_name}'))
                        db.session.commit()
                        print(f"[DB] Tabela renomeada: '{old_name}' -> '{new_name}'.")
                        continue

                    if not old_exists:
                        continue

                    # Apenas contar se ambas existirem e precisarem de decisão
                    old_count = db.session.execute(text(f'SELECT COUNT(*) FROM {old_name}')).scalar() or 0
                    
                    if old_count == 0:
                        # Tabela antiga vazia, apenas remover
                        db.session.execute(text(f'DROP TABLE {old_name} CASCADE'))
                        db.session.commit()
                        print(f"[DB] Tabela antiga vazia removida: '{old_name}'.")
                        continue
                    
                    # Só contar a nova se a antiga tiver dados
                    new_count = db.session.execute(text(f'SELECT COUNT(*) FROM {new_name}')).scalar() if new_exists else 0

                    if new_exists and old_count > 0 and (new_count or 0) == 0:
                        db.session.execute(text(f'DROP TABLE {new_name} CASCADE'))
                        db.session.execute(text(f'ALTER TABLE {old_name} RENAME TO {new_name}'))
                        db.session.commit()
                        print(f"[DB] Tabela consolidada e renomeada: '{old_name}' -> '{new_name}'.")
                        continue

                    if new_exists and old_count > 0 and (new_count or 0) > 0:
                        print(
                            f"[DB] Atenção: '{old_name}' e '{new_name}' possuem dados "
                            f"(old={old_count}, new={new_count}). Migração manual necessária."
                        )
                except Exception as error:
                    db.session.rollback()
                    print(f"[DB] Falha ao renomear tabela '{old_name}' para '{new_name}': {error}")

            # Criar tabelas Rafibag se não existirem
            try:
                from app.models.Tecelagem import MaquinaRafibag, NaoConformeRafibag
                from app.models.funcionario import FuncionarioRafibag

                db.Model.metadata.create_all(db.engine, tables=[
                    MaquinaRafibag.__table__,
                    FuncionarioRafibag.__table__,
                    NaoConformeRafibag.__table__
                ])
            except Exception as error:
                print(f"[DB] Falha ao garantir tabelas Rafibag: {error}")

            # Adicionar colunas faltantes em leituras_contador
            if inspector.has_table('leituras_contador'):
                colunas = {col['name'] for col in inspector.get_columns('leituras_contador')}
                colunas_necessarias = {
                    'em_treinamento': "ALTER TABLE leituras_contador ADD COLUMN em_treinamento BOOLEAN DEFAULT FALSE",
                    'urdumeiro': "ALTER TABLE leituras_contador ADD COLUMN urdumeiro VARCHAR(100)"
                }

                for coluna, sql in colunas_necessarias.items():
                    if coluna in colunas:
                        continue
                    try:
                        db.session.execute(text(sql))
                        db.session.commit()
                        print(f"[DB] Coluna '{coluna}' adicionada em 'leituras_contador'.")
                    except Exception as error:
                        db.session.rollback()
                        print(f"[DB] Falha ao adicionar coluna '{coluna}': {error}")

            # Adicionar coluna setor em funcionarios_tec_bag
            if inspector.has_table('funcionarios_tec_bag'):
                colunas_funcionarios = {col['name'] for col in inspector.get_columns('funcionarios_tec_bag')}

                if 'setor' not in colunas_funcionarios:
                    try:
                        db.session.execute(text("ALTER TABLE funcionarios_tec_bag ADD COLUMN setor VARCHAR(30) DEFAULT 'TECELAGEM BAG'"))
                        db.session.commit()
                        print("[DB] Coluna 'setor' adicionada em 'funcionarios_tec_bag'.")
                    except Exception as error:
                        db.session.rollback()
                        print(f"[DB] Falha ao adicionar coluna 'setor' em 'funcionarios_tec_bag': {error}")
                else:
                    # Apenas normalizar se a coluna já existir
                    try:
                        db.session.execute(text("UPDATE funcionarios_tec_bag SET setor = 'TECELAGEM BAG' WHERE setor IS NULL OR TRIM(setor) = ''"))
                        db.session.commit()
                    except Exception as error:
                        db.session.rollback()
                        print(f"[DB] Falha ao normalizar coluna 'setor' em 'funcionarios_tec_bag': {error}")
            
            # Garantir tabela e colunas de cadastro_epi
            try:
                from app.models.epi import CadastroEPI
                db.Model.metadata.create_all(db.engine, tables=[CadastroEPI.__table__])
                if inspector.has_table('cadastro_epi'):
                    cols_cepi = {c['name'] for c in inspector.get_columns('cadastro_epi')}
                    novas_cols_cepi = {
                        'marca': "ALTER TABLE cadastro_epi ADD COLUMN marca VARCHAR(150)",
                        'modelo': "ALTER TABLE cadastro_epi ADD COLUMN modelo VARCHAR(150)",
                        'tamanho': "ALTER TABLE cadastro_epi ADD COLUMN tamanho VARCHAR(50)",
                        'ca_validade': "ALTER TABLE cadastro_epi ADD COLUMN ca_validade DATE",
                        'codigo_interno': "ALTER TABLE cadastro_epi ADD COLUMN codigo_interno VARCHAR(100)",
                        'data_aquisicao': "ALTER TABLE cadastro_epi ADD COLUMN data_aquisicao DATE",
                        'vida_util': "ALTER TABLE cadastro_epi ADD COLUMN vida_util INTEGER",
                    }
                    for col, sql in novas_cols_cepi.items():
                        if col not in cols_cepi:
                            try:
                                db.session.execute(db.text(sql))
                                db.session.commit()
                                print(f"[DB] Coluna '{col}' adicionada em cadastro_epi")
                            except Exception as col_err:
                                db.session.rollback()
                                print(f"[DB] Falha ao adicionar '{col}' em cadastro_epi: {col_err}")
            except Exception as error:
                db.session.rollback()
                print(f"[DB] Falha ao garantir tabela cadastro_epi: {error}")

            # Garantir tabela e colunas de solicitacoes_epi
            try:
                from app.models.epi import SolicitacaoEPI
                db.Model.metadata.create_all(db.engine, tables=[SolicitacaoEPI.__table__])
                if inspector.has_table('solicitacoes_epi'):
                    cols_epi = {c['name'] for c in inspector.get_columns('solicitacoes_epi')}
                    novas_cols_epi = {
                        'colaborador': "ALTER TABLE solicitacoes_epi ADD COLUMN colaborador VARCHAR(150)",
                        'foto_liberacao': "ALTER TABLE solicitacoes_epi ADD COLUMN foto_liberacao TEXT",
                    }
                    for col, sql in novas_cols_epi.items():
                        if col not in cols_epi:
                            db.session.execute(text(sql))
                            db.session.commit()
                            print(f"[DB] Coluna '{col}' adicionada em 'solicitacoes_epi'.")
                    # Garantir que epi_descricao seja TEXT (suporta múltiplos EPIs em JSON)
                    try:
                        db.session.execute(text(
                            "ALTER TABLE solicitacoes_epi ALTER COLUMN epi_descricao TYPE TEXT"
                        ))
                        db.session.commit()
                    except Exception:
                        db.session.rollback()
            except Exception as error:
                db.session.rollback()
                print(f"[DB] Falha ao garantir tabela/colunas EPI: {error}")

            # Garantir tabela e colunas de checklist de expedição
            try:
                from app.models.expedicao import ExpedicaoChecklist
                db.Model.metadata.create_all(db.engine, tables=[ExpedicaoChecklist.__table__])
                if inspector.has_table('expedicao_checklists'):
                    cols_expedicao = {c['name'] for c in inspector.get_columns('expedicao_checklists')}
                    novas_cols_expedicao = {
                        'usuario_id': "ALTER TABLE expedicao_checklists ADD COLUMN usuario_id INTEGER",
                        'motorista_nome': "ALTER TABLE expedicao_checklists ADD COLUMN motorista_nome VARCHAR(250)",
                        'transportadora': "ALTER TABLE expedicao_checklists ADD COLUMN transportadora VARCHAR(250)",
                        'inicio_carregamento': "ALTER TABLE expedicao_checklists ADD COLUMN inicio_carregamento TIMESTAMP",
                        'lacres': "ALTER TABLE expedicao_checklists ADD COLUMN lacres BOOLEAN DEFAULT FALSE",
                        'peso': "ALTER TABLE expedicao_checklists ADD COLUMN peso BOOLEAN DEFAULT FALSE",
                        'etiqueta': "ALTER TABLE expedicao_checklists ADD COLUMN etiqueta BOOLEAN DEFAULT FALSE",
                        'documentos': "ALTER TABLE expedicao_checklists ADD COLUMN documentos BOOLEAN DEFAULT FALSE",
                        'paletizacao': "ALTER TABLE expedicao_checklists ADD COLUMN paletizacao BOOLEAN DEFAULT FALSE",
                        'carga_segura': "ALTER TABLE expedicao_checklists ADD COLUMN carga_segura BOOLEAN DEFAULT FALSE",
                        'etapa': "ALTER TABLE expedicao_checklists ADD COLUMN etapa VARCHAR(20) DEFAULT 'primeira'",
                        'itens': "ALTER TABLE expedicao_checklists ADD COLUMN itens TEXT",
                        'observacoes': "ALTER TABLE expedicao_checklists ADD COLUMN observacoes TEXT",
                        'criado_em': "ALTER TABLE expedicao_checklists ADD COLUMN criado_em TIMESTAMP",
                        'atualizado_em': "ALTER TABLE expedicao_checklists ADD COLUMN atualizado_em TIMESTAMP",
                    }
                    for col, sql in novas_cols_expedicao.items():
                        if col not in cols_expedicao:
                            try:
                                db.session.execute(text(sql))
                                db.session.commit()
                                print(f"[DB] Coluna '{col}' adicionada em 'expedicao_checklists'.")
                            except Exception as error:
                                db.session.rollback()
                                print(f"[DB] Falha ao adicionar coluna '{col}' em 'expedicao_checklists': {error}")
            except Exception as error:
                db.session.rollback()
                print(f"[DB] Falha ao garantir tabela/colunas de expedição: {error}")

            # Garantir tabelas de segurança
            try:
                from app.models.ata import AtaSeguranca, AtaSegurancaRafibag
                db.Model.metadata.create_all(db.engine, tables=[
                    AtaSeguranca.__table__,
                    AtaSegurancaRafibag.__table__,
                ])
            except Exception as error:
                db.session.rollback()
                print(f"[DB] Falha ao garantir tabelas de segurança: {error}")

            # Marcar como já verificado
            _SCHEMA_CHECKED = True
            print("[DB] Verificação de schema concluída com sucesso.")
            
        except Exception as error:
            print(f"[DB] Erro geral na verificação de schema: {error}")
            db.session.rollback()

    # Criar tabelas do banco de dados (inclui monitor_requests e monitor_slow_queries)
    with app.app_context():
        db.create_all()
        ensure_schema_compatibility()
    
    return app
