# Sistema TEC.BAG - Sistema Integrado de Gestão Industrial

Sistema completo de gestão de produção industrial desenvolvido em Flask com PostgreSQL, gerenciando múltiplas unidades de negócio: **Polijuta (Tecelagem)**, **Rafibag**, **Supra** e **Acabamento**.

## Índice

- [Características](#-características)
- [Módulos do Sistema](#-módulos-do-sistema)
- [Requisitos](#-requisitos)
- [Instalação Rápida](#-instalação-rápida)
- [Documentação](#-documentação)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Tecnologias](#-tecnologias)
- [Funcionalidades Detalhadas](#-funcionalidades-detalhadas)
- [Segurança e Autenticação](#-segurança-e-autenticação)
- [Indicadores e KPIs](#-indicadores-e-kpis)
- [Próximos Passos](#-próximos-passos-roadmap)
- [Comandos Úteis](#-comandos-úteis)
- [Estrutura do Banco de Dados](#-estrutura-do-banco-de-dados)
- [Configuração](#-configuração)
- [Solução de Problemas](#-solução-de-problemas)
- [Documentação Adicional](#-documentação-adicional)
- [Suporte](#-suporte)
- [Histórico de Versões](#-histórico-de-versões)

## Características

### Dashboard e Relatórios
- **Dashboard em Tempo Real** - Métricas e indicadores de produção por unidade
- **Relatórios Avançados** - Análises de eficiência, produção e qualidade
- **Gráficos Interativos** - Visualização de dados com Chart.js
- **Exportação de Dados** - Relatórios em múltiplos formatos

### Gestão de Produção
- **Gestão de Máquinas** - Controle completo de teares e equipamentos
- **Gestão de Funcionários** - Controle de equipe, treinamentos e turno
- **Metas e Produção** - Acompanhamento de metas diárias por operador/máquina
- **Leituras de Produção** - Registro de contadores e produção em tempo real
- **Paradas de Máquina** - Controle de paradas programadas e não programadas

### Manutenção e Qualidade
- **Manutenção Preventiva/Corretiva** - Gestão completa de manutenções
- **MTBF & MTTR** - Indicadores de confiabilidade e disponibilidade
- **Controle de Não Conformidades** - Gestão de produtos não conformes
- **Refugos e Retrabalho** - Controle de qualidade e perdas

### Gestão de Recursos
- **Gestão de Produtos** - Catálogo completo de produtos e especificações
- **Tipos de Tecidos** - Classificação e propriedades técnicas
- **Atas e Reuniões** - Registro de atas Polijuta e Supra
- **Premiações** - Cálculo automático de bonificações por desempenho

## Módulos do Sistema

### 1. **Polijuta (Tecelagem)**
Módulo principal para gestão de teares e produção de tecidos.
- Controle de teares e operadores
- Leituras de produção em metros/kg
- Metas diárias por tear
- Paradas e manutenções
- Indicadores MTBF/MTTR
- Relatórios de eficiência
- Sistema de premiação

### 2. **Rafibag**
Gestão de produção de sacolas e produtos Rafibag.
- Máquinas específicas Rafibag
- Funcionários dedicados
- Produtos não conformes Rafibag
- Controle de qualidade específico

### 3. **Supra**
Controle de produção Supra.
- Máquinas Supra
- Atas Supra
- Produtos não conformes Supra
- Gestão independente de qualidade

### 4. **Acabamento** (NOVO - Mar/2026)
Módulo de acabamento e finalização de produtos.
- 5 Máquinas de acabamento (Cortadeira, Costura, Impressão, Solda, Rebobinadeira)
- Funcionários de acabamento com controle de treinamento
- Lançamentos de produção com métricas de qualidade
- Controle de refugo e retrabalho
- Cálculo automático de eficiência
- Rastreabilidade completa (lote, máquina, operador, turno)
- [Documentação completa](docs/MODULO_ACABAMENTO.md)

##  Requisitos

### Docker (Recomendado)
- Docker Desktop 20.10+
- Docker Compose 2.0+

### Local (Sem Docker)
- Python 3.11+
- PostgreSQL 15+

##  Instalação Rápida

### Usando Docker (Recomendado)

1. **Clone o repositório**:
   ```bash
   git clone <seu-repositorio>
   cd Sistema_TEC._BAG
   ```

2. **Execute o script de instalação**:
   ```powershell
   # Windows
   .\docker-manager.ps1
   
   # Ou manualmente:
   docker-compose up -d --build
   ```

3. **Inicialize o banco** (primeira vez):
   ```powershell
   docker-compose exec web python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
   ```

4. **Acesse o sistema**:
   - Sistema: http://localhost:5000
   - pgAdmin: http://localhost:8080

### Instalação Local (Sem Docker)

1. **Clone e configure**:
   ```bash
   git clone <seu-repositorio>
   cd Sistema_TEC._BAG
   pip install -r requirements.txt
   ```

2. **Configure o banco**:
   ```powershell
   $env:DATABASE_URL="postgresql://usuario:senha@localhost:5432/tecbag"
   ```

3. **Inicie o sistema**:
   ```bash
   python main.py
   ```

##  Documentação

### Documentação Técnica Completa
Toda a documentação técnica está organizada na pasta [`/docs/`](docs/):

- **[ Índice Completo](docs/README.md)** - Índice de toda a documentação
- **[ API Reference](docs/API_REFERENCE.md)** - **Referência completa da API REST** (100+ endpoints)
- **[ Guia Rápido](docs/GUIA_RAPIDO.md)** - Referência rápida para desenvolvedores
- **[ Módulo Leituras](docs/MODULO_LEITURAS_CONTADOR.md)** - Leituras do contador (Polijuta)
- **[ Módulo Acabamento](docs/MODULO_ACABAMENTO.md)** - Sistema de acabamento
- **[ Guia Otimização Rápido](docs/GUIA_OTIMIZACAO_RAPIDO.md)** - Como aplicar otimizações em produção
- **[ Otimizações Aplicadas](docs/APLICADO_OTIMIZACOES.md)** - Resumo de todas as otimizações
- **[ Otimizações do Banco](docs/OTIMIZACAO_BANCO.md)** - Pool de conexões e performance
- **[ Correção N+1 Queries](docs/OTIMIZACAO_N1_APLICADA.md)** - Correção de 26 problemas de performance
- **[ Correção Campo Coringa](docs/CORRECAO_CAMPO_CORINGA.md)** - Bugfix recente (16/03/2026)

### Guias de Instalação e Manutenção
- [QUICK_START.md](QUICK_START.md) - Início rápido
- [DOCKER_README.md](DOCKER_README.md) - Documentação completa do Docker
- [GUIA_MANUTENCAO.md](GUIA_MANUTENCAO.md) - Guia de manutenção
- [MTBF_MTTR_GUIA.md](MTBF_MTTR_GUIA.md) - Indicadores de confiabilidade

## Estrutura do Projeto

```
Sistema_TEC._BAG/
├── app/                             # Aplicação principal
│   ├── models/                      # Modelos de dados (SQLAlchemy)
│   │   ├── acabamento.py            # Modelos do módulo Acabamento
│   │   ├── ata.py                   # Atas Polijuta
│   │   ├── funcionario.py           # Funcionários
│   │   ├── tecelagem.py             # Modelos principais de tecelagem
│   │   └── user.py                  # Usuários e autenticação
│   ├── routes/                       # Rotas da API/Views
│   │   ├── atas.py                  # API de atas Polijuta
│   │   ├── atas_supra.py            # API de atas Supra
│   │   ├── funcionarios.py          # API de funcionários (todas unidades)
│   │   ├── metas.py                 # API de metas e produção
│   │   ├── nao_conforme.py          # API de não conformidades
│   │   ├── producao.py              # API de produção e leituras
│   │   ├── produtos.py              # API de produtos
│   │   ├── refugos.py               # API de refugos
│   │   ├── tipos_tecidos.py         # API de tipos de tecidos
│   │   └── user.py                  # API de autenticação
│   ├── static/                       # Arquivos estáticos
│   │   ├── css/                     # Estilos CSS
│   │   ├── js/                      # JavaScript
│   │   │   ├── acabamento.js        # Scripts do módulo Acabamento
│   │   │   ├── app-base.js          # Scripts base do sistema
│   │   │   ├── paradas.js           # Gestão de paradas
│   │   │   └── relatorios.js        # Relatórios e dashboards
│   │   └── uploads/                 # Arquivos enviados
│   ├── templates/                    # Templates HTML (Jinja2)
│   │   ├── acabamento/              # Templates do módulo Acabamento
│   │   │   ├── funcionarios_acabamento.html
│   │   │   ├── historico_acabamento.html
│   │   │   ├── lancamentos_acabamento.html
│   │   │   ├── maquinas_acabamento.html
│   │   │   ├── relatorios_acabamento.html
│   │   │   └── relatorio_premiacoes_acabamento.html
│   │   ├── ata.html                 # Atas Polijuta
│   │   ├── ata_supra.html           # Atas Supra
│   │   ├── base.html                # Template base
│   │   ├── funcionarios.html        # Gestão de funcionários
│   │   ├── funcionarios_rafibag.html
│   │   ├── leituras.html            # Leituras de produção
│   │   ├── login.html               # Autenticação
│   │   ├── manutencao.html          # Manutenções
│   │   ├── maquinas.html            # Gestão de máquinas
│   │   ├── maquinas_rafibag.html
│   │   ├── metas.html               # Metas de produção
│   │   ├── mtbf_mttr.html           # Indicadores de confiabilidade
│   │   ├── nao_conforme.html        # Não conformidades
│   │   ├── paradas.html             # Paradas de máquina
│   │   ├── produtos.html            # Catálogo de produtos
│   │   ├── refugos.html             # Controle de refugos
│   │   ├── relatorios.html          # Dashboard principal
│   │   ├── relatorio_premiacoes.html
│   │   ├── tipos_tecidos.html       # Tipos de tecidos
│   │   └── users.html               # Gestão de usuários
│   ├── database/                     # Arquivos auxiliares de banco
│   ├── access_control.py            # Controle de acesso
│   └── __init__.py                  # Inicialização da aplicação
├── config/                           # Configurações da aplicação
│   ├── config.py                    # Configurações principais
│   └── __init__.py
├── docs/                             # Documentação
│   └── MODULO_ACABAMENTO.md         # Documentação do módulo Acabamento
├── scripts/                          # Scripts de migração e utilitários
│   ├── create_acabamento_tables.py  # Criação de tabelas Acabamento
│   ├── seed_acabamento_dados.py     # Dados de exemplo Acabamento
│   ├── verificar_acabamento.py      # Verificação do módulo Acabamento
│   └── [+80 scripts de migração]   # Scripts históricos de migração
├── tests/                            # Testes automatizados
├── instance/                         # Dados de instância (gitignored)
├── .venv/                            # Ambiente virtual Python
├── docker-compose.yml                # Configuração Docker
├── Dockerfile                        # Imagem Docker
├── docker-manager.ps1               # Script de gerenciamento Docker
├── main.py                          # Arquivo principal
├── requirements.txt                 # Dependências Python
├── create_postgres_tables.py        # Criação inicial de tabelas
└── README.md                        # Este arquivo
```

##  Tecnologias

### Backend
- **Python 3.11+**
- **Flask 3.1** - Framework web
- **Flask-Login** - Autenticação e sessões
- **SQLAlchemy 2.0** - ORM (Object-Relational Mapping)
- **PostgreSQL 15+** - Banco de dados relacional
- **Psycopg2** - Driver PostgreSQL

### Frontend
- **HTML5/CSS3** - Interface responsiva
- **JavaScript (Vanilla)** - Sem frameworks pesados
- **Chart.js 3.x** - Gráficos interativos e dashboards
- **Font Awesome 6** - Biblioteca de ícones
- **Fetch API** - Comunicação assíncrona com backend

### DevOps
- **Docker 20.10+** - Containerização
- **Docker Compose 2.0+** - Orquestração de containers
- **pgAdmin 4** - Gerenciamento visual de PostgreSQL
- **Git** - Controle de versão

### Segurança
- Autenticação com Flask-Login
- Controle de sessão com timeout
- Hashing de senhas (Werkzeug)
- Proteção CSRF
- Validação de endpoints públicos/privados

##  Funcionalidades Detalhadas

### Dashboard e Relatórios
- **Dashboard Unificado** - Visão geral de todas as unidades
- **Gráficos de Produção** - Produção diária, semanal e mensal
- **Eficiência por Máquina** - Análise de performance individual
- **Eficiência por Operador** - Ranking e detalhamento
- **Indicadores em Tempo Real** - MTBF, MTTR, disponibilidade
- **Exportação de Relatórios** - Múltiplos formatos (CSV, PDF)

### Produção (Tecelagem)
- **Leituras de Contador** - Registro de metros produzidos
- **Conversão Automática** - Metros para quilogramas
- **Cálculo de Eficiência** - Produção real vs meta
- **Paradas de Tear** - Classificação por tipo (mecânica, elétrica, troca, etc.)
- **Tempo de Parada** - Controle preciso com início e fim
- **Observações e Anexos** - Documentação de ocorrências

### Metas e Premiação
- **Metas Diárias** - Por tear e por operador
- **Capacidade por Turno** - Ajuste conforme turno de trabalho
- **Tipos de Tecido** - Metas específicas por tipo de produto
- **Cálculo de Premiação** - Automático baseado em eficiência
- **Ranking de Operadores** - Comparação de desempenho
- **Histórico de Metas** - Acompanhamento temporal

### Manutenção
- **Manutenção Preventiva** - Agendamento e execução
- **Manutenção Corretiva** - Registro de falhas e reparos
- **MTBF (Mean Time Between Failures)** - Tempo médio entre falhas
- **MTTR (Mean Time To Repair)** - Tempo médio de reparo
- **Histórico de Manutenções** - Rastreabilidade completa
- **Disponibilidade de Máquina** - Indicador percentual

### Qualidade
- **Produtos Não Conformes** - Registro por unidade (Polijuta/Rafibag/Supra)
- **Tipos de Falha** - Classificação de defeitos
- **Setores Responsáveis** - Rastreamento de origem
- **Liberação de Produtos** - Workflow de aprovação
- **Refugos e Retrabalho** - Quantificação de perdas
- **Indicadores de Qualidade** - Taxa de conformidade

### Recursos Humanos
- **Cadastro de Funcionários** - Dados completos por unidade
- **Controle de Turno** - Manhã, Tarde, Noite
- **Status de Treinamento** - Em treinamento / Operacional
- **Vínculo com Usuário** - Integração com sistema de login
- **Histórico de Produção** - Performance individual
- **Gestão de Treinamentos** - Acompanhamento de desenvolvimento

### Gestão de Produtos
- **Catálogo de Produtos** - Código, descrição e especificações
- **Tipos de Tecido** - Propriedades técnicas (gramatura, largura)
- **Produtos por Unidade** - Classificação Polijuta/Rafibag/Supra
- **Largura e Gramatura** - Especificações técnicas
- **Status de Produção** - Ativo / Inativo

### Atas e Documentação
- **Atas Polijuta** - Registro de reuniões e decisões
- **Atas Supra** - Documentação específica Supra
- **Anexos** - Upload de arquivos relacionados
- **Histórico** - Consulta e auditoria
- **Edição e Exclusão** - Gestão completa

### Módulo Acabamento (Mar/2026)
- **5 Tipos de Máquinas**:
  - Cortadeira (600 un/h)
  - Costura (400 un/h)
  - Impressão (500 un/h)
  - Solda (350 un/h)
  - Rebobinadeira (300 un/h)
- **Lançamentos de Produção**:
  - Quantidade produzida
  - Tipo de produto e lote
  - Refugo e retrabalho
  - Observações detalhadas
- **Controle de Qualidade**:
  - Taxa de refugo por lançamento
  - Taxa de retrabalho
  - Eficiência vs meta
- **Rastreabilidade**:
  - Máquina utilizada
  - Operador responsável
  - Turno de produção
  - Data e hora de registro
  - Usuário do sistema

## Segurança e Autenticação

- **Sistema de Login** - Autenticação obrigatória para acesso
- **Controle de Sessão** - Timeout automático por inatividade
- **Níveis de Acesso** - Diferenciação entre usuários
- **Endpoints Públicos** - Login, logout e verificação de sessão
- **Validação Frontend** - Redirecionamento automático em 401
- **Proteção de API** - Todas as rotas protegidas por @login_required
- **Logout Automático** - Em caso de sessão expirada

## Indicadores e KPIs

### Produtividade
- Eficiência por máquina (%)
- Eficiência por operador (%)
- Produção diária total
- Meta vs Realizado
- Ranking de operadores

### Confiabilidade
- MTBF - Tempo médio entre falhas
- MTTR - Tempo médio de reparo
- Disponibilidade de máquinas (%)
- Taxa de paradas programadas vs não programadas

### Qualidade
- Taxa de produtos não conformes (%)
- Taxa de refugo (%)
- Taxa de retrabalho (%)
- Não conformidades por setor
- Não conformidades por tipo

### Financeiro
- Cálculo automático de premiação
- Bonificação por eficiência
- Análise de perdas (refugo)
- Custo de retrabalho

## Próximos Passos (Roadmap)

### Módulo Acabamento (Pendente)
- [ ] Criar rotas da API para CRUD de lançamentos
- [ ] Implementar interface web para entrada de dados
- [ ] Desenvolver relatórios específicos de acabamento
- [ ] Integrar métricas no dashboard principal
- [ ] Adicionar validações de capacidade vs produção

### Melhorias Gerais
- [ ] API REST completa para integração externa
- [ ] App mobile para lançamentos de produção
- [ ] Notificações push para eventos críticos
- [ ] Backup automático com agendamento
- [ ] Logs de auditoria detalhados
- [ ] Relatórios avançados com filtros personalizados
- [ ] Integração com ERP externo

### Performance
- [ ] Cache de consultas frequentes
- [ ] Otimização de queries complexas
- [ ] Índices adicionais no banco de dados
- [ ] Paginação em listagens grandes

## Comandos Úteis

### Docker
```powershell
# Iniciar sistema
docker-compose up -d

# Ver logs
docker-compose logs -f web

# Parar sistema
docker-compose down

# Backup do banco
docker-compose exec db pg_dump -U tecbag_user tecbag > backup_$(Get-Date -Format "yyyyMMdd_HHmmss").sql

# Acessar shell da aplicação
docker-compose exec web bash

# Acessar PostgreSQL
docker-compose exec db psql -U tecbag_user -d tecbag

# Reiniciar serviço específico
docker-compose restart web

# Rebuild completo
docker-compose down -v
docker-compose up -d --build
```

### Desenvolvimento Local (Windows PowerShell)
```powershell
# Ativar ambiente virtual
.\.venv\Scripts\Activate.ps1

# Instalar dependências
pip install -r requirements.txt

# Configurar variável de ambiente
$env:DATABASE_URL="postgresql://postgres:i7bu43@localhost:5432/TEC_BAG.PSQL"

# Executar aplicação
python main.py

# Ou usar a task do VS Code
# Terminal > Run Task > Run Flask App (venv)

# Criar tabelas do banco
python create_postgres_tables.py

# Executar script específico
python scripts\create_acabamento_tables.py
python scripts\seed_acabamento_dados.py
python scripts\verificar_acabamento.py

# Executar testes
python -m pytest tests/

# Verificar estrutura do banco
python scripts\check_db_structure.py
```

### Banco de Dados
```sql
-- Conectar via PostgreSQL client
psql -h localhost -U postgres -d TEC_BAG.PSQL

-- Listar tabelas
\dt

-- Verificar tabelas do módulo Acabamento
SELECT table_name FROM information_schema.tables 
WHERE table_name LIKE '%acabamento%';

-- Ver estrutura de uma tabela
\d maquinas_acabamento

-- Consultar dados
SELECT * FROM maquinas_acabamento;
SELECT * FROM funcionarios_acabamento;
SELECT * FROM lancamentos_acabamento;
```

##  Estrutura do Banco de Dados

### Tabelas Principais

#### Tecelagem (Polijuta)
- `teares` - Máquinas de tecelagem
- `leituras` - Leituras de produção
- `paradas` - Paradas de máquina
- `paradas_polijuta` - Paradas específicas Polijuta
- `metas` - Metas de produção
- `tipos_tecidos` - Tipos de tecidos e especificações
- `configuracoes_preventivas` - Manutenções preventivas

#### Rafibag
- `maquinas_rafibag` - Máquinas Rafibag
- `funcionarios_rafibag` - Funcionários Rafibag
- `nao_conforme_rafibag` - Produtos não conformes

#### Supra
- `atas_supra` - Atas de reunião Supra
- `nao_conforme_supra` - Produtos não conformes Supra

#### Acabamento
- `maquinas_acabamento` - Máquinas de acabamento (5 tipos)
- `funcionarios_acabamento` - Funcionários do acabamento
- `lancamentos_acabamento` - Lançamentos de produção

#### Sistema
- `user` - Usuários do sistema
- `funcionarios` - Funcionários gerais
- `produtos` - Catálogo de produtos
- `ata` - Atas Polijuta
- `refugos` - Controle de refugos

### Relacionamentos Principais
```
user (1) ─── (*) funcionarios (user_id)
user (1) ─── (*) funcionarios_acabamento (user_id)
user (1) ─── (*) lancamentos_acabamento (usuario_id)

maquinas_acabamento (1) ─── (*) lancamentos_acabamento (maquina_id)
funcionarios_acabamento (1) ─── (*) lancamentos_acabamento (funcionario_id)

teares (1) ─── (*) leituras (tear_id)
teares (1) ─── (*) paradas (tear_id)
teares (1) ─── (*) metas (tear_id)

funcionarios (1) ─── (*) metas (funcionario_id)
tipos_tecidos (1) ─── (*) metas (tipo_tecido_id)
```

## ⚙️ Configuração

### Variáveis de Ambiente (.env)
```env
# Flask
FLASK_APP=main.py
FLASK_ENV=production
SECRET_KEY=sua-chave-secreta-aqui

# Database
DATABASE_URL=postgresql://usuario:senha@localhost:5432/nome_banco

# Sessão
PERMANENT_SESSION_LIFETIME=3600
INACTIVITY_TIMEOUT_SECONDS=1800

# Upload
MAX_CONTENT_LENGTH=16777216  # 16MB
UPLOAD_FOLDER=app/static/uploads
```

### Configuração do PostgreSQL
- **Host**: localhost (ou IP do servidor)
- **Porta**: 5432 (padrão)
- **Banco**: TEC_BAG.PSQL
- **Usuário**: postgres (ou usuário específico)
- **Senha**: Configurar conforme ambiente

## Segurança

### Antes de usar em produção:

1. **Altere todas as senhas**
   - Senha do PostgreSQL
   - SECRET_KEY do Flask
   - Senhas de usuários do sistema

2. **Configure HTTPS**
   - Use certificado SSL/TLS
   - Redirecione HTTP para HTTPS
   - Configure HSTS headers

3. **Proteja o banco de dados**
   - Restrinja acesso ao PostgreSQL
   - Use firewall para porta 5432
   - Configure autenticação forte  
   - Faça backups regulares

4. **Configure o ambiente**
   - Nunca versione o arquivo `.env`
   - Use variáveis de ambiente seguras
   - Restrinja permissões de arquivos

5. **Monitore o sistema**
   - Configure logs adequados
   - Monitore tentativas de acesso
   - Revise logs regularmente

##  Solução de Problemas

### Docker não inicia
```powershell
# Ver logs detalhados
docker-compose logs

# Ver status dos containers
docker-compose ps

# Resetar tudo (CUIDADO: apaga volumes)
docker-compose down -v
docker-compose up -d --build
```

### Erro de conexão com banco de dados
```powershell
# Verificar se o PostgreSQL está rodando
Get-Process postgres

# Verificar se o banco está saudável (Docker)
docker-compose ps db

# Testar conexão direta
psql -h localhost -U postgres -d TEC_BAG.PSQL

# Reiniciar serviço PostgreSQL (Docker)
docker-compose restart db

# Verificar variável de ambiente
echo $env:DATABASE_URL
```

### Erro 401 / Sessão expirada
```
Solução: O sistema redireciona automaticamente para o login
- Verifique se o cookie de sessão está habilitado
- Verifique o timeout configurado em config/config.py
- Faça login novamente
```

### Porta 5000 em uso
```powershell
# Verificar o que está usando a porta
netstat -ano | findstr :5000

# Matar o processo (substitua PID)
taskkill /PID <PID> /F

# Ou altere a porta no main.py
# app.run(host='0.0.0.0', port=5001, debug=True)
```

### Tabelas não criadas
```powershell
# Criar todas as tabelas
python create_postgres_tables.py

# Ou criar módulo específico
python scripts\create_acabamento_tables.py

# Verificar estrutura
python scripts\check_db_structure.py
```

### JavaScript não carrega/funciona
```
- Limpe o cache do navegador (Ctrl + Shift + Delete)
- Verifique o console do navegador (F12)
- Verifique se os arquivos estão em app/static/js/
- Verifique se o base.html está carregando os scripts corretos
```

### Erro ao fazer upload de arquivos
```
- Verifique se a pasta app/static/uploads existe
- Verifique permissões de escrita na pasta
- Verifique MAX_CONTENT_LENGTH em config/config.py (padrão: 16MB)
```

##  Suporte

Para suporte técnico ou dúvidas:
- **Email**: suporte.ti@polijuta.com.br
- **Telefone**: (XX) XXXX-XXXX
- **Documentação Interna**: Consulte a pasta `/docs`

## Equipe de Desenvolvimento

- **Empresa**: TEC.BAG / Polijuta
- **Desenvolvedor Principal**: [Seu Nome]
- **Período**: 2024 - 2026
- **Versão Atual**: 2.0.0 (Mar/2026)

## Histórico de Versões

### v2.0.0 (Março 2026) 🆕
- Novo módulo de Acabamento completo
- 3 novas tabelas (maquinas, funcionarios, lancamentos)
- 5 tipos de máquinas de acabamento
- Controle de refugo e retrabalho
- Cálculo automático de eficiência
- Rastreabilidade completa de produção

### v1.5.0
- Módulo Rafibag completo
- Módulo Supra implementado
- Sistema de não conformidades por unidade
- Melhorias no dashboard

### v1.0.0 
- Módulo Polijuta (Tecelagem) base
- Sistema de autenticação
- Dashboard principal
- Gestão de metas e premiação
- MTBF/MTTR
- Controle de paradas

## Links Úteis

### Tecnologias
- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Chart.js Documentation](https://www.chartjs.org/docs/)
- [Docker Documentation](https://docs.docker.com/)

### Ferramentas
- [pgAdmin](https://www.pgadmin.org/) - Cliente PostgreSQL
- [DBeaver](https://dbeaver.io/) - Cliente de banco de dados universal
- [Postman](https://www.postman.com/) - Testar APIs
- [VS Code](https://code.visualstudio.com/) - Editor de código

## Licença

**Propriedade de TEC.BAG / Polijuta.** Todos os direitos reservados.

Este sistema é de uso exclusivo interno da empresa TEC.BAG e suas unidades (Polijuta, Rafibag, Supra, Acabamento).

---

<div align="center">

**Sistema TEC.BAG** v2.0.0  
Sistema Integrado de Gestão de Produção Industrial

Tecelagem | Rafibag | Supra | Acabamento

Última atualização: Março 2026

</div>
