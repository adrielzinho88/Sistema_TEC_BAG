# CLAUDE.md — Sistema TEC.BAG

## Visão Geral

Sistema Integrado de Gestão Industrial desenvolvido em Flask + PostgreSQL para controle de produção de múltiplas unidades de negócio: **Polijuta**, **Rafibag**, **Supra**.

Roda na porta ****. Acessado via rede interna.

---

## Tech Stack

| Camada | Tecnologia |
|-------------------|---------------------------------------|
| Backend           | Python 3, Flask 3.1, SQLAlchemy 2.0   |
| Banco de dados    | PostgreSQL (obrigatório — sem SQLite) |
| Autenticação      | Flask-Login                           |
| Frontend          | Jinja2, HTML, CSS, JavaScript vanilla |
| Gráficos          | Chart.js                              |
| Servidor produção | Waitress                              |
| Exportação        | openpyxl                              |

---

## Estrutura de Pastas

```
app/
  models/        # Modelos SQLAlchemy (um arquivo por domínio)
  routes/        # Blueprints Flask (um arquivo por domínio)
  templates/     # Jinja2 — todos na raiz (sem subpastas)
  static/        # css/, js/, img/, fonts/, icons/
  utils/         # timezone.py, query_monitor.py
  access_control.py  # Mapa de permissões por página
config/config.py     # DevelopmentConfig / ProductionConfig / TestingConfig
main.py              # Entry point
scripts/             # Migrações e utilitários de banco (rodar manualmente)
```

---

## Comandos Essenciais

```bash
# Ativar ambiente virtual (Windows)
.venv\Scripts\Activate.ps1

# Rodar em desenvolvimento
python main.py

# Reiniciar processo Flask (Windows)
reiniciar_flask.bat

# Instalar dependências
pip install -r requirements.txt
```

---

## Variáveis de Ambiente (.env)

```
DATABASE_URL=postgresql://user:password@host:5432/dbname
SECRET_KEY=...
FLASK_ENV=development   # ou production
SQLALCHEMY_ECHO=false   # true para logar queries SQL
```

`DATABASE_URL` é **obrigatório** — a aplicação levanta `RuntimeError` se não estiver definida.

---

## Regras de Codificação

- **Blueprints**: cada módulo tem seu próprio arquivo em `app/routes/`. Registrar o blueprint em `app/__init__.py`.
- **Modelos**: um arquivo por domínio em `app/models/`. Usar `db.Model` do Flask-SQLAlchemy.
- **Templates**: sempre herdar de `base.html`. Todos ficam direto em `app/templates/` (sem subpastas).
- **Datas/horas**: usar sempre `agora()` e `hoje()` de `app/utils/timezone.py` — nunca `datetime.now()` diretamente.
- **Controle de acesso**: páginas novas devem ser adicionadas ao dicionário `ACCESS_PAGES` em `app/access_control.py`.
- **JavaScript**: vanilla JS, sem frameworks. Utilitários globais ficam em `app/static/js/app-base.js`.
- **Datas no JS**: usar `dataLocalISO()` (definida em `app-base.js`) — nunca `new Date().toISOString()` (converte para UTC e quebra datas).
- **Pool de conexões**: configurado em `config.py` (`pool_size=10`, `pool_recycle=3600`). Não alterar sem necessidade.

---

## Módulos e Blueprints

| Módulo               | Blueprint / arquivo de rota                                       |
|----------------------|-------------------------------------------------------------------|
| Polijuta (Tecelagem) | `routes/producao.py`, `routes/metas.py`, `routes/funcionarios.py` |
| Rafibag              | `routes/refugos_rafibag.py`, `routes/nao_conforme.py`             |
| Supra                | `routes/atas_supra.py`                                            |
| Acabamento           | `routes/acabamento.py`                                            |
| Extrusão             | `routes/extrusao.py` (blueprint `extrusao`)                       |
| Célula de Corte      | `routes/celula_corte.py`                                          |
| Não Conformes        | `routes/nao_conforme.py`                                          |
| Usuários/Auth        | `routes/user.py`                                                  |

---

## Migrações de Banco

Não há Alembic. Migrações são scripts Python/SQL avulsos em `scripts/`. Para adicionar colunas ou tabelas:
1. Criar o script em `scripts/` somente se for útil mais tarde.
2. Rodar manualmente: `python scripts/nome_do_script.py`.
3. **Nunca** apagar colunas antigas sem confirmar que nenhum código as usa.

---

## Monitoramento de Queries

- Sempre que possivel utilizar índices para melhorar a performance das consultas, principalmente em tabelas grandes.

## Limitações / Não Fazer

- **Não trocar PostgreSQL por SQLite** — o sistema usa tipos e queries específicos de Postgres.
- **Não usar `datetime.now()`** diretamente — usar `agora()` / `hoje()` de `utils/timezone.py`.
- **Não criar subpastas em `templates/`** — todos os templates ficam na raiz.
- **Não remover campos do banco sem migração** — pode quebrar registros históricos.
- **Não alterar `ACCESS_PAGES`** sem atualizar também a lógica em `app/__init__.py` (`LEGACY_ACCESS_ALIASES`).
- **Não usar `new Date().toISOString()`** no JS — quebra datas ao cruzar meia-noite UTC.
