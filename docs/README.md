# Índice de Documentação - Sistema TEC.BAG

**Última atualização**: 16 de março de 2026

## Estrutura da Documentação

Esta pasta contém toda a documentação técnica do sistema TEC.BAG, organizada por tópicos.

---

## Índice de Documentos

### Correções e Bugfixes
| Documento | Descrição | Status |
|-----------|-----------|--------|
| [CORRECAO_CAMPO_CORINGA.md](CORRECAO_CAMPO_CORINGA.md) | Correção do campo coringa não salvando em leituras | Implementado |

### Otimizações de Performance
| Documento | Descrição | Impacto |
|-----------|-----------|---------|
| [OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md) | Otimizações gerais do banco de dados PostgreSQL | Alto |
| [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md) | Correção de problemas N+1 queries (26 casos) | Crítico |

### Módulos do Sistema
| Documento | Descrição | Módulo |
|-----------|-----------|--------|
| [MODULO_ACABAMENTO.md](MODULO_ACABAMENTO.md) | Documentação completa do módulo de Acabamento | Acabamento |
| [MODULO_LEITURAS_CONTADOR.md](MODULO_LEITURAS_CONTADOR.md) | Documentação do módulo de Leituras do Contador (Tecelagem/Polijuta) | Polijuta |

### API e Integração
| Documento | Descrição | Última Atualização |
|-----------|-----------|-------------------|
| [API_REFERENCE.md](API_REFERENCE.md) | 📖 **Referência completa da API REST** - Todos os endpoints, parâmetros, exemplos | 16/03/2026 |
| [GUIA_RAPIDO.md](GUIA_RAPIDO.md) | 🚀 Referência rápida para desenvolvedores - Estrutura, comandos, padrões | 16/03/2026 |

### Migrações de Banco de Dados
| Documento | Descrição | Localização |
|-----------|-----------|-------------|
| [COMO_EXECUTAR_MIGRACAO.md](migrations/COMO_EXECUTAR_MIGRACAO.md) | Como executar migrações de setor | migrations/ |
| [COMO_EXECUTAR_ADD_CORINGA.md](migrations/COMO_EXECUTAR_ADD_CORINGA.md) | Como adicionar coluna coringa | migrations/ |
| [README_MIGRACAO_SETOR.md](migrations/README_MIGRACAO_SETOR.md) | Documentação da migração de setor | migrations/ |

---

## Por Tipo de Problema

### Performance / Banco de Dados
- [OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md) - Pool de conexões, cache, teardown handlers
- [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md) - Correção de N+1 queries em 26 locais
- [GUIA_OTIMIZACAO_RAPIDO.md](GUIA_OTIMIZACAO_RAPIDO.md) - **Guia rápido** para aplicar otimizações de performance

### API e Desenvolvimento
- [API_REFERENCE.md](API_REFERENCE.md) - **Referência completa da API** - 100+ endpoints documentados
- [GUIA_RAPIDO.md](GUIA_RAPIDO.md) - Guia rápido para desenvolvedoresimizações em produção
- [APLICADO_OTIMIZACOES.md](APLICADO_OTIMIZACOES.md) - Resumo detalhado de todas as otimizações aplicadas

### Bugs e Correções
- [CORRECAO_CAMPO_CORINGA.md](CORRECAO_CAMPO_CORINGA.md) - Campo não salvando no JS

### Funcionalidades
- [MGUIA_RAPIDO.md](GUIA_RAPIDO.md) - Referência rápida
- [API_REFERENCE.md](API_REFERENCE.md) - Endpoints da API
- [MODULO_LEITURAS_CONTADOR.md](MODULO_LEITURAS_CONTADOR.md) - Módulo de leituras
- [MODULO_ACABAMENTO.md](MODULO_ACABAMENTO.md) - Módulo de acabamento

---

## Guias de Uso

### Para Desenvolvedores

#### 1. **Entendendo a Estrutura**
Comece lendo:
1. README.md (raiz do projeto)
2. [MODULO_LEITURAS_CONTADOR.md](MODULO_LEITURAS_CONTADOR.md)
3. [MODULO_ACABAMENTO.md](MODULO_ACABAMENTO.md)

#### 2. **Otimização e Performance**
Se está trabalhando com banco de dados:
1. [OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md) - Conceitos gerais
2. [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md) - Exemplos práticos

#### 3. **Debugging**
Se encontrou um bug similar:
1. [CORRECAO_CAMPO_CORINGA.md](CORRECAO_CAMPO_CORINGA.md) - Exemplo de investigação e correção

### Para Administradores

#### Configuração de Produção
- [OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md) -> Seção "Configuração de Produção"
- Variável `SKIP_SCHEMA_CHECK=1` no `.env`
- Pool de conexões otimizado

#### Monitoramento
- [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md) -> Ferramentas de diagnóstico
- Scripts: `scripts/diagnostico_n1_queries.py`

---

## Scripts e Ferramentas

### Diagnóstico
```bash
# Analisar queries N+1 (análise estática)
python scripts/analisar_n1_queries.py

# Monitorar em runtime
python scripts/diagnostico_n1_queries.py
```

### Migrações
```bash
# Ver /scripts/COMO_EXECUTAR_MIGRACAO.md
python scripts/add_coringa_leituras.py
```

---

## Métricas de Sucesso

### Antes das Otimizações
- 1.200+ tuples returned
- 15 fetched (ratio 80:1)
- Picos de carga sem usuários ativos
- Risco de travamento do banco

### Depois das Otimizações
- Pool controlado (5 conexões base)
- Bulk loading (1 query ao invés de N)
- Cache de schema
- Teardown automático

---

## Links Relacionados

### Documentação Externa
- [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/)
- [PostgreSQL Pool](https://www.postgresql.org/docs/current/runtime-config-connection.html)
- [SQLAlchemy N+1](https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html)

### Repositório
- README.md (raiz)
- requirements.txt
- config/config.py

---

## Como Contribuir com a Documentação

### Criar Nova Documentação
1. Crie arquivo em `/docs/`
2. Use formato: `CATEGORIA_NOME.md`
3. Adicione ao índice (este arquivo)
4. Siga o padrão de estrutura

### Padrão de Estrutura
```markdown
# Título do Documento

**Data**: DD/MM/AAAA
**Status**: Completo / Em andamento

## Visão Geral
[Descrição breve]

## Problema Identificado
[O que estava errado]

## Solução Implementada
[Como foi corrigido]

## Arquivos Modificados
[Lista de arquivos]

## Como Testar
[Passos para validar]
```

### Categorias
- **CORRECAO_** - Bugfixes
- **OTIMIZACAO_** - Performance
- **MODULO_** - Funcionalidades
- **ANALISE_** - Relatórios
- **GUIA_** - Tutoriais

---

## Contato e Suporte

Para dúvidas sobre a documentação:
- Consulte o documento específico
- Verifique os exemplos de código
- Execute os scripts de diagnóstico

---

**Legenda de Status**
- Implementado e testado
- Em desenvolvimento
- Planejado
- Depreciado
