import os
from pathlib import Path

# Diretório base do projeto
BASE_DIR = Path(__file__).parent.parent

# Pasta de uploads (fora de static para não ser servida publicamente)
UPLOAD_FOLDER = BASE_DIR / 'uploads'

class Config:
    """Configurações base da aplicação"""
    SECRET_KEY = os.environ.get("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY must be configured in the environment")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = str(UPLOAD_FOLDER)

    # Configuração do banco de dados (PostgreSQL obrigatório)
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if not DATABASE_URL:
        raise RuntimeError('DATABASE_URL é obrigatório. Configure um banco PostgreSQL para executar o sistema.')

    if DATABASE_URL.startswith('jdbc:'):
        DATABASE_URL = DATABASE_URL[len('jdbc:'):]

    SQLALCHEMY_DATABASE_URI = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
    }

class DevelopmentConfig(Config):
    """Configurações para ambiente de desenvolvimento"""
    DEBUG = True
    SQLALCHEMY_ECHO = os.environ.get('SQLALCHEMY_ECHO', 'false').lower() == 'true'

class ProductionConfig(Config):
    """Configurações para ambiente de produção"""
    DEBUG = False

class TestingConfig(Config):
    """Configurações para ambiente de teste"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_TEST_URL', Config.SQLALCHEMY_DATABASE_URI)

# Dicionário com as configurações disponíveis
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}