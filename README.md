# Sistema TEC BAG

Sistema de Gestão Integrado para Tecelagem, Extrusão, Acabamento e Refugos - TEC BAG

## Descrição

Este é um sistema web completo desenvolvido com Flask para gerenciar:
- **Tecelagem**: Controle de produção, metas e leituras
- **Extrusão**: Gestão de máquinas e produção  
- **Acabamento**: Processamento pós-produção
- **Refugos**: Controle de refugos e reaproveitamento

## Estrutura do Projeto

\\\
Sistema_TEC_BAG/
├── app/                      # Aplicação Flask
│   ├── __init__.py
│   ├── routes/              # Rotas da aplicação
│   ├── models/              # Modelos de dados
│   ├── templates/           # Templates HTML
│   ├── static/              # Arquivos estáticos (CSS, JS)
│   └── database/            # Configurações de banco de dados
├── config/                   # Configurações
├── scripts/                  # Scripts de migração e setup
├── docs/                     # Documentação
├── requirements.txt          # Dependências Python
└── main.py                   # Aplicação principal
\\\

## Instalação

1. Clonar o repositório
\\\ash
git clone https://github.com/adrielzinho88/Sistema_TEC_BAG.git
cd Sistema_TEC_BAG
\\\

2. Instalar dependências
\\\ash
pip install -r requirements.txt
\\\

3. Configurar banco de dados
\\\ash
python scripts/migrate_db.py
\\\

4. Executar a aplicação
\\\ash
python main.py
\\\

## Documentação

Consulte a pasta \docs/\ para documentação detalhada sobre:
- Módulos do sistema
- Guias de otimização
- Referência de API

## Autor

Desenvolvido para TEC BAG
