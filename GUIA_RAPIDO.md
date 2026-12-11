# Guia Rápido - Sistema TEC.BAG

**Referência rápida para desenvolvedores**

---

## Estrutura do Projeto

```
Sistema_TEC._BAG/
├── app/                      # Aplicação Flask
│   ├── __init__.py          # Inicialização e configuração
│   ├── access_control.py    # Controle de acesso
│   ├── models/              # Modelos SQLAlchemy
│   │   ├── Tecelagem.py    # Máquinas, leituras, metas
│   │   ├── funcionario.py  # Funcionários
│   │   └── user.py         # Usuários
│   ├── routes/              # Rotas da API
│   │   ├── producao.py     # Leituras, relatórios
│   │   ├── acabamento.py   # Módulo acabamento
│   │   ├── metas.py        # Metas e ranking
│   │   └── ...
│   ├── static/              # Arquivos estáticos
│   │   ├── js/             # JavaScript
│   │   └── css/            # Estilos
│   └── templates/           # Templates HTML
├── config/                  # Configurações
│   └── config.py           # Config do Flask
├── docs/                    # 📚 DOCUMENTAÇÃO
│   ├── README.md           # Índice da documentação
│   ├── MODULO_LEITURAS_CONTADOR.md
│   ├── MODULO_ACABAMENTO.md
│   └── ...
├── scripts/                 # Scripts utilitários
├── main.py                 # Ponto de entrada
└── requirements.txt        # Dependências Python
```

---

## Comandos Úteis

### Executar Aplicação
```bash
# Com ambiente virtual ativado
python main.py

# OU usar task do VS Code
Ctrl+Shift+B → "Run Flask App (venv)"
```

### Instalar Dependências
```bash
pip install -r requirements.txt
```

### Migrations/Scripts
```bash
# Adicionar coluna coringa
python scripts/add_coringa_leituras.py

# Diagnóstico de performance
python scripts/diagnostico_n1_queries.py

# Análise estática
python scripts/analisar_n1_queries.py
```

---

## Módulos Principais

### Tecelagem/Polijuta
- **Leituras do Contador**: [docs/MODULO_LEITURAS_CONTADOR.md](MODULO_LEITURAS_CONTADOR.md)
- **Rota**: `/leituras`
- **API**: `app/routes/producao.py`
- **JS**: `app/static/js/leituras.js`

### Acabamento
- **Documentação**: [docs/MODULO_ACABAMENTO.md](MODULO_ACABAMENTO.md)
- **Rota**: `/acabamento`
- **API**: `app/routes/acabamento.py`
- **JS**: `app/static/js/acabamento.js`

### Metas e Ranking
- **API**: `app/routes/metas.py`
- **Otimizações**: [docs/OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md#4-approutesmetaspy-linhas-549-750---crítico---ranking-de-operadores)

---

## Debugging Comum

### Problema: Queries N+1
```python
#  ERRADO - Loop com query
for item in items:
    user = User.query.get(item.user_id)  # N queries!

#  CORRETO - Bulk load
user_ids = [item.user_id for item in items]
users = User.query.filter(User.id.in_(user_ids)).all()
users_dict = {u.id: u for u in users}  # 1 query

for item in items:
    user = users_dict.get(item.user_id)
```

**Ver mais**: [docs/OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md)

### Problema: Campo não salva no JS
1. Verificar se elemento é capturado:
   ```javascript
   const campo = row.querySelector('.seu-campo');
   const valor = campo?.value || '';
   ```

2. Verificar se vai no payload:
   ```javascript
   const payload = {
       campo_nome: valor || undefined
   };
   ```

3. Verificar se backend aceita:
   ```python
   campo_valor = data.get('campo_nome')
   ```

**Exemplo real**: [docs/CORRECAO_CAMPO_CORINGA.md](CORRECAO_CAMPO_CORINGA.md)

### Problema: Pool de conexões esgotado
```python
# Adicionar em config.py
'SQLALCHEMY_ENGINE_OPTIONS': {
    'pool_size': 5,
    'max_overflow': 10,
    'pool_timeout': 30,
    'pool_recycle': 3600,
    'pool_pre_ping': True
}
```

**Ver mais**: [docs/OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md#4-pool-de-conexões-otimizado)

---

## Padrões de Código

### Models (SQLAlchemy)
```python
class MinhaTabela(db.Model):
    __tablename__ = 'minha_tabela'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    ativo = db.Column(db.Boolean, default=True)
    criado_em = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'ativo': self.ativo
        }
```

### Routes (Flask)
```python
@bp.route('/recurso', methods=['GET'])
def listar_recurso():
    try:
        items = MinhaTabela.query.filter_by(ativo=True).all()
        return jsonify({
            'success': True,
            'data': [item.to_dict() for item in items]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@bp.route('/recurso', methods=['POST'])
def criar_recurso():
    try:
        data = request.get_json()
        
        # Validações
        if not data.get('nome'):
            return jsonify({
                'success': False,
                'error': 'Nome é obrigatório'
            }), 400
        
        # Criar
        item = MinhaTabela(nome=data['nome'])
        db.session.add(item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': item.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
```

### JavaScript (Frontend)
```javascript
// Fazer requisição
async function fazerRequisicao() {
    try {
        const response = await apiRequest('/recurso', {
            method: 'POST',
            body: JSON.stringify({
                nome: 'Valor'
            })
        });
        
        if (response.success) {
            showSuccess('Salvo com sucesso!');
        } else {
            showError(response.error || 'Erro desconhecido');
        }
    } catch (error) {
        showError(error.message);
    }
}
```

---

## Variáveis de Ambiente

Criar arquivo `.env` na raiz:

```env
# Database
DATABASE_URL=postgresql://usuario:senha@localhost/database_name

# Flask
FLASK_APP=main.py
FLASK_ENV=development
SECRET_KEY=sua-chave-secreta

# Otimizações
SKIP_SCHEMA_CHECK=1  # Em produção
```

---

## Convenções

### Nomenclatura
- **Tabelas**: `snake_case` (ex: `leituras_contador`)
- **Models**: `PascalCase` (ex: `LeituraContador`)
- **Funções**: `snake_case` (ex: `buscar_leituras`)
- **JS Funções**: `camelCase` (ex: `carregarLeituras`)
- **Constantes**: `UPPER_SNAKE_CASE` (ex: `MAX_RETRIES`)

### Comentários
```python
# Comentário óbvio
contador = 0  # inicializa contador

# Comentário útil
contador = 0  # Usado para evitar loop infinito em retry
```

### Git Commits
```bash
# Formato: tipo: descrição curta

 "feat: adiciona campo coringa em leituras"
 "fix: corrige salvamento do campo coringa"
 "perf: otimiza queries N+1 em ranking"
 "docs: adiciona documentação do módulo leituras"
 "alterações"
 "corrige bug"
```

---

## Testes Rápidos

### Testar Rota na API
```bash
# GET
curl http://localhost:5000/leituras?limit=5

# POST
curl -X POST http://localhost:5000/leituras \
  -H "Content-Type: application/json" \
  -d '{"maquina": 1, "leitura_atual": 12345, "turno": "1° Turno", "data_leitura": "2026-03-16"}'
```

### Testar Banco Diretamente
```sql
-- Ver últimas leituras
SELECT * FROM leituras_contador ORDER BY id DESC LIMIT 10;

-- Verificar campo coringa
SELECT coringa FROM leituras_contador WHERE coringa IS NOT NULL LIMIT 5;

-- Performance de query
EXPLAIN ANALYZE SELECT * FROM leituras_contador WHERE maquina_id = 1;
```

---

## Troubleshooting

### App não inicia
1. Verificar se `.env` existe
2. Verificar DATABASE_URL
3. Ver logs completos no terminal

### Erro de conexão com banco
1. PostgreSQL está rodando?
2. Credenciais corretas no `.env`?
3. Pool_size adequado?

### JavaScript não funciona
1. F12 → Console → Ver erros
2. Verificar se arquivo `.js` está carregando
3. Conferir seletores CSS (`querySelector`)

### Lentidão
1. Verificar queries N+1: [docs/OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md)
2. Ver pool de conexões: [docs/OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md)
3. Executar: `python scripts/diagnostico_n1_queries.py`

---

## Documentação Completa

Para documentação detalhada, consulte:
- **[docs/README.md](README.md)** - Índice completo
- **[docs/MODULO_LEITURAS_CONTADOR.md](MODULO_LEITURAS_CONTADOR.md)** - Leituras
- **[docs/MODULO_ACABAMENTO.md](MODULO_ACABAMENTO.md)** - Acabamento
- **[docs/OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md)** - Performance
- **[docs/OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md)** - N+1 Queries

---

## Recursos Externos

- [Flask Docs](https://flask.palletsprojects.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [MDN Web Docs](https://developer.mozilla.org/) - JavaScript/HTML/CSS

---

**Dica**: Mantenha este guia aberto em uma aba do navegador!
