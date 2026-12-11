# Apresentação Técnica — Sistema TEC.BAG

> **Sistema Integrado de Gestão Industrial**
> Versão atual: Junho/2026

---

## 1. O Que é o Sistema

O **Sistema de Produção** é uma aplicação web para gestão de produção industrial.

O sistema substitui planilhas e controles manuais (papel), proporcionando rastreabilidade completa, indicadores em tempo real e histórico centralizado.

---

## 2. Arquitetura Geral

NAVEGADOR (Cliente)
HTML5 + CSS3 + JavaScript Vanilla
Chart.js (gráficos)
HTTP / JSON
SERVIDOR DE APLICAÇÃO
Python 3  ·  Flask 3.1
         
Blueprints (módulos independentes):
producao · metas · funcionarios · refugos
nao_conforme · acabamento · extrusao · user

Flask-Login (sessões)  ·  Jinja2 (templates)       
SQLAlchemy 2.0 ORM     ·  Waitress (produção)      

Connection Pool (psycopg2)

BANCO DE DADOS                         
PostgreSQL 15+                         

---

## 3. Stack Tecnológico

| Camada                  | Tecnologia      | Versão | Função                                |
|-------------------------|-----------------|--------|---------------------------------------|
| Linguagem               | Python          | 3.11+  | Backend e lógica de negócio           |
| Web Framework           | Flask           | 3.1.1  | Roteamento, request/response, sessões |
| ORM                     | SQLAlchemy      | 2.0.41 | Mapeamento objeto-relacional          |
| Banco de Dados          | PostgreSQL      | 15+    | Persistência de dados                 |
| Driver DB               | psycopg2-binary | 2.9.9  | Conexão Python → PostgreSQL           |
| Autenticação            | Flask-Login     | 0.6.3  | Gerenciamento de sessões de usuário   |
| Criptografia            | Werkzeug        | 3.1.3  | Hash de senhas (PBKDF2-SHA256)        |
| Templates               | Jinja2          | 3.1.6  | Renderização server-side de HTML      |
| Servidor HTTP           | Waitress        | 3.0.0  | Servidor WSGI para produção (Windows) |
| Gráficos                | Chart.js        | —      | Dashboards e relatórios visuais       |
| Exportação              | openpyxl        | 3.1.5  | Geração de planilhas Excel            |
| Variáveis de Ambiente   | python-dotenv   | 1.0.1  | Configuração via `.env`               |
| CORS                    | flask-cors      | 6.0.0  | Controle de origem de requisições     |

---

## 4. Módulos do Sistema
**Entidades principais:**


## Polijuta

# Qualidade
- `NaoConforme`            — registro de produtos não conformes, com fluxo de aprovação e liberação específico.
- `AtasPolijuta`           — atas de qualidade para registro de ocorrências dos setores.

# Tecelagem Bag
- `LeituraContadorTecBag`  — registro do contador físico da máquina por turno, calculando produção em metros e kg automaticamente.
- `MetaTecBag`             — metas diárias por máquina e operador com percentual de atingimento.
- `AparasTecBag`           — registro de aparas geradas durante a produção do turno.
- `MaquinasTecBag`         — cadastro de teares com parâmetros técnicos: velocidade operacional, largura útil, gramatura suportada e eficiência padrão.
- `ProdutosTecBag`         — catálogo de produtos com composição e tamanhos das bobinas.
- `TipoTecidoTecBag`       — classificação dos tipos de tecidos para controle de gramaturas e larguras.
- `FuncionarioTecBag`      — cadastro de colaboradores da tecelagem bag, com controle de turno e função.
- `DashboardsTecBag`       — dashboards visuais com indicadores de performance, análise de tendências e comparação entre máquinasXprodutos.
- `RelatoriosTecBag`       — relatórios personalizados para a linha de tecelagem bag, incluindo análise de performance individual e premiações.

# Tecelagem Leve (Escopo inicial)
- `LeituraContadorTecLeve` — registro do contador físico da máquina por turno, calculando produção em metros e kg automaticamente.
- `MetaTecLeve`            — metas diárias por máquina e operador com percentual de atingimento.
- `MaquinasTecLeve`        — cadastro de máquinas de tecelagem leve com parâmetros técnicos: largura útil, gramatura suportada e contador inicial.
- `ProdutosTecLeve`        — catálogo de produtos específicos para a linha leve, com composição detalhada e parâmetros técnicos.
- `TiposTecidoTecLeve`     — classificação de tecidos específicos para a linha leve, com análise de impacto na produção.
- `FuncionariosTecLeve`    — cadastro de colaboradores da linha de tecelagem leve, com controle de turno e função.
- `DashboardsTecLeve`      — dashboards visuais com indicadores de performance, análise de tendências e comparação entre máquinas/produtos.
- `RelatoriosTecLeve`      — relatórios personalizados para a linha de tecelagem leve, incluindo análise de performance e premiações.

# Manutenção
- `Paradas`                — registro de paradas (corretivas) de máquina, realizados pelo setor (cada setor tem o seu lançamento para a manutenção elétrica).
- `ManutencaoTecBag`       — histórico de manutenções corretivas com detalhes técnicos.
- `MTBF_MTTR`              — indicadores de confiabilidade, coletados a partir dos registros de paradas e manutenções.

# Acabamento (Escopo inicial)
- `LancamentosAcabamento`  — controle de produção diária no setor de acabamento.
- `MaquinasAcabamento`     — cadastro de máquinas de acabamento com parâmetros técnicos.
- `FuncionariosAcabamento` — operadores da linha de acabamento, com controle de turno e função.
- `DashboardsAcabamento`   — (somente o url).
- `PremiacoesAcabamento`   — (somente o url).

# Extrusão
- `ProducaoExtrusao`       — controle de produção diária por turno, com cálculo de consumo de matéria-prima.
- `ConversorExtrusao`      — conversão de metros produzidos em kg, considerando parâmetros técnicos da máquina e do produto.
- `ResiduoExtrusao`        — registro de resíduos gerados durante a extrusão.
- `GraficosExtrusao`       — dashboards visuais com indicadores de performance, para auxiliar no gerencial.


## Rafibag

# Célula corte
- `LancamentosRafibag`  — registro de produção diária na célula de corte.
- `RefugosRafibag`      — registro de refugos gerados durante a produção, com categorização de perdas.

# Manutenção
- `ParadasRafibag`      — registro de paradas de máquina por identificação da produção.
- `ManutencaoRafibag`   — histórico de manutenções corretivas com detalhes dos técnicos.
- `MTBF_MTTR_Rafibag`   — indicadores de confiabilidade calculados automaticamente a partir dos registros de paradas e manutenções.

# Qualidade
- `LiberacaoRafibag`    — fluxo de aprovação e liberação de produtos não conformes.
- `AtasRafibag`         — atas de qualidade para registro de ocorrências dos setores.

# Recursos
- `MaquinasRafibag`     — cadastro de máquinas da Rafibag com parâmetros técnicos e metas específicas.
- `FuncionariosRafibag` — cadastro de colaboradores da Rafibag, registro de turno, setor e função.


## Supra

# Tecelagem Bag
- `LeituraContadorTecBag`  — registro do contador físico da máquina por turno, calculando produção em metros e kg automaticamente.
- `MetaTecBag`             — metas diárias por máquina e operador com percentual de atingimento.
- `AparasTecBag`           — registro de aparas geradas durante a produção do turno.
- `MaquinasTecBag`         — cadastro de teares com parâmetros técnicos: velocidade operacional, largura útil, gramatura suportada e eficiência padrão.
- `ProdutosTecBag`         — catálogo de produtos com composição e tamanhos das bobinas.
- `TipoTecidoTecBag`       — classificação dos tipos de tecidos para controle de gramaturas e larguras.
- `FuncionarioTecBag`      — cadastro de colaboradores da tecelagem bag, com controle de turno e função.
- `DashboardsTecBag`       — dashboards visuais com indicadores de performance, análise de tendências e comparação entre máquinasXprodutos.
- `RelatoriosTecBag`       — relatórios personalizados para a linha de tecelagem bag, incluindo análise de performance individual e premiações.

# Qualidade
- `NaoConformeSupra` — produtos não conformes com fluxo de aprovação e liberação específico da Supra.
- `AtasSupra`        — atas de qualidade para registro de ocorrências, ações corretivas e decisões na Supra.

---

## 5. Modelo de Dados — Principais Tabelas

```
users                       # Usuários de login
funcionarios_tec_bag        # Operadores Polijuta
funcionarios_rafibag        # Operadores Rafibag
funcionarios_acabamento     # Operadores Acabamento

maquinas_tec_bag            # Teares e máquinas Polijuta/Supra/Tec.Leve
maquinas_rafibag            # Máquinas Rafibag
maquinas_acabamento         # Máquinas Acabamento

produtos                    # Catálogo de produtos (gramatura, largura, fio)
tipos_tecidos               # Classificação de tecidos

leituras_contador           # Produções diárias (contador físico → kg calculado)
metas                       # Metas por máquina/data
paradas_maquina             # Paradas de manutenções
nao_conformes               # Produtos não conformes (Polijuta)
nao_conformes_rafibag       # Produtos não conformes (Rafibag)
nao_conformes_supra         # Produtos não conformes (Supra)
refugos                     # Refugos Polijuta
refugos_rafibag             # Refugos Rafibag
lancamentos_acabamento      # Produção Acabamento
atas_polijuta               # Atas de reunião Polijuta
atas_supra                  # Atas de reunião Supra
atas_rafibag                # Atas de reunião Rafibag
```

---

## 6. Segurança e Controle de Acesso

### Autenticação
- Senhas armazenadas com hash **ABCDE-12345** via `werkzeug.security`.
- Sessões gerenciadas pelo **Flask-Login**.
- Backward-compatible: senhas legadas em texto plano são migradas automaticamente para hash no primeiro login.

### Autorização 
- Cada usuário possui um array JSON de `access_pages` persistido na tabela `users`
- Usuários `admin = True` têm acesso irrestrito a todas as páginas
- O dicionário `ACCESS_PAGES` em `access_control.py` é a fonte de verdade de todas as páginas do sistema
- Rotas protegidas verificam `current_user.can_access(page_key)` antes de renderizar

---

## 7. API REST

O sistema expõe mais de **100 endpoints** REST que alimentam o front-end via AJAX.

**Grupos de endpoints:**

| Prefixo                      | Descrição                     |
|------------------------------|-------------------------------|
| `GET/POST /api/leituras`     | Leituras de contador          |
| `GET/POST /api/metas`        | Metas de produção             |
| `GET/POST /api/maquinas`     | Gestão de máquinas            |
| `GET/POST /api/funcionarios` | Gestão de funcionários        |
| `GET/POST /api/nao-conforme` | Não conformidades             |
| `GET/POST /api/refugos`      | Refugos                       |
| `GET/POST /api/acabamento`   | Lançamentos Acabamento        |
| `GET /api/relatorios/*`      | Dados para dashboards         |
| `GET /api/mtbf-mttr`         | Indicadores de confiabilidade |
| `POST /login`                | Autenticação                  |

---

## 8. Performance e Otimizações Aplicadas

### Problema original identificado
O banco PostgreSQL registrava **1.100+ tuples returned** para apenas **15 fetched** — sinal claro de N+1 queries e queries desnecessárias.

### Soluções implementadas

**a) Cache de verificação de schema**

**b) Pool de conexões configurado**

**c) Eliminação de N+1 queries**

#  Depois: 1 query para todos

**d) Variável de ambiente para pular verificações em produção**

---

## 9. Configuração por Ambiente

Ambiente selecionado via `FLASK_ENV` no `.env` .

---

## 10. Estrutura de Pastas

```
Sistema_TEC._BAG/
├── main.py                     # Entry point — instancia e roda o Flask
├── requirements.txt            # Dependências Python
├── reiniciar_flask.bat         # Script de reinício do flask (Windows)
├── .env                        # Variáveis de ambiente (não versionado)
│
├── config/
│   └── config.py               # Classes de configuração por ambiente
│
├── app/
│   ├── __init__.py             # Factory function create_app(), registro de blueprints
│   ├── access_control.py       # Mapa ACCESS_PAGES — 58 páginas catalogadas
│   ├── models/                 # SQLAlchemy ORM models (1 arquivo por domínio)
│   ├── routes/                 # Blueprints Flask (1 arquivo por domínio)
│   ├── templates/              # Jinja2 — herdam de base.html
│   ├── static/                 # CSS, JS vanilla, imagens, fontes
│   └── utils/
│       ├── timezone.py         # agora() e hoje() — timezone-aware (Data e horário de Brasília)
│       └── query_monitor.py    # Monitor de queries para diagnóstico
│
├── scripts/                    # Migrações de banco (rodar manualmente)
├── docs/                       # Documentação técnica completa
└── tests/                      # Testes automatizados
```

---

## 11. Como Executar

### Requisitos
- Python 3.11+
- PostgreSQL 15+ acessível na rede
- Variável `DATABASE_URL` configurada

### Passo a passo (Windows)

```powershell
# 1. Ativar ambiente virtual
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependências (primeira vez)
pip install -r requirements.txt

# 3. Configurar .env
DATABASE_URL=postgresql://usuario:senha@host:1234/
FLASK_ENV=development

# 4. Iniciar o sistema
# → Servidor em "http://127.0.0.1:0000"
```

---

## 12. Decisões Técnicas Relevantes

| Decisão                                | Motivo                                                                   |
|----------------------------------------|--------------------------------------------------------------------------|
| **PostgreSQL obrigatório**             | Tipos e queries específicas (arrays, jsonb); sem suporte a SQLite        |
| **Waitress** em produção               | Servidor WSGI estável para Windows sem precisar de nginx                 |
| **JavaScript vanilla**                 | Reduz dependências, simplifica manutenção, carrega mais rápido           |
| **Templates server-side**              | Simples de manter; não requer build pipeline (sem Webpack/Vite)          |
| **Migrações manuais via scripts**      | Evita complexidade do Alembic para time não familiarizado com migrations |
| **`agora()` / `hoje()` centralizados** | Garante timezone consistente em todo o sistema                           |
| **Blueprints por domínio**             | Baixo acoplamento entre módulos; fácil de adicionar novas unidades       |

---

## 13. Pontos de Atenção / Débito Técnico

- Migrações de schema são scripts manuais — sem rollback automático
- Sem testes de integração abrangentes (testes unitários parciais em `tests/`)
- Alguns templates HTML são extensos — candidatos a componentização futura
- `access_pages` do usuário é armazenado como JSON serializado em coluna `Text` — considerar migrar para tabela de relacionamento N:M
