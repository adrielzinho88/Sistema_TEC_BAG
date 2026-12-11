    #!/usr/bin/env python3

import os
from dotenv import load_dotenv
    #from waitress import serve

load_dotenv()
from app import create_app

    # Determinar ambiente de execução
config_name = os.getenv('FLASK_ENV', 'development')

    # Criar aplicação
app = create_app(config_name)

if __name__ == '__main__':
        # Configurações para execução
        print(f"Iniciando Sistema TEC BAG em modo {config_name.upper()}")
        
        # Usar 0.0.0.0 para Docker, senão 127.0.0.1
        host = '0.0.0.0' if os.getenv('DATABASE_URL') else '127.0.0.1'
        debug = config_name == 'development'
        
        print(f"Servidor rodando em http://{host}:9000")
        app.run(host=host, port=9000, debug=True)