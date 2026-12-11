# API Reference - Sistema TEC.BAG

> Documentação completa de todos os endpoints da API REST
> 
> **Última atualização:** 16/03/2026

---

## Índice

- [Autenticação](#-autenticação)
- [Produção](#-produção)
- [Leituras do Contador](#-leituras-do-contador)
- [Máquinas](#-máquinas)
- [Metas](#-metas)
- [Acabamento](#-acabamento)
- [Não Conformes](#-não-conformes)
- [Funcionários](#-funcionários)
- [Produtos](#-produtos)
- [Refugos](#-refugos)
- [Tipos de Tecidos](#-tipos-de-tecidos)
- [ATAs](#-atas)
- [Usuários](#-usuários)

---

## Autenticação

### Login
```http
POST /login
```
**Autenticação:** Não requerida

**Body:**
```json
{
  "username": "joao.silva",
  "password": "senha123"
}
```

**Resposta:**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "username": "joao.silva",
    "nome_completo": "João Silva",
    "admin": false
  }
}
```

### Perfil do Usuário Atual
```http
GET /me
```
**Autenticação:** Requerida

**Resposta:**
```json
{
  "authenticated": true,
  "id": 1,
  "username": "joao.silva",
  "nome_completo": "João Silva",
  "admin": false,
  "access_pages": ["polijuta", "rafibag", "supra"]
}
```

---

## Produção

### Listagem de Produção Diária
```http
GET /producao/diaria?data=2026-03-16&setor=Polijuta
```
**Autenticação:** Requerida

**Parâmetros:**
- `data` (string, opcional): Data no formato YYYY-MM-DD
- `setor` (string, opcional): Filtro por empresa (Polijuta, Rafibag, Supra)

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "maquina": "Tear 01",
      "producao_metros": 1250.5,
      "producao_kg": 543.7,
      "turno": "1° Turno",
      "data": "2026-03-16"
    }
  ]
}
```

### Relatório de Produção por Máquina
```http
GET /relatorios/producao-maquina?maquina_id=1&data_inicio=2026-03-01&data_fim=2026-03-15
```
**Autenticação:** Requerida

**Parâmetros:**
- `maquina_id` (int, obrigatório): ID da máquina
- `data_inicio` (string, obrigatório): Data inicial (YYYY-MM-DD)
- `data_fim` (string, obrigatório): Data final (YYYY-MM-DD)

**Resposta:**
```json
{
  "success": true,
  "maquina": "Tear 01",
  "periodo": {
    "inicio": "2026-03-01",
    "fim": "2026-03-15"
  },
  "totais": {
    "producao_metros": 18750.5,
    "producao_kg": 8142.3,
    "leituras": 45
  },
  "por_turno": {
    "1° Turno": 6500.0,
    "2° Turno": 6250.5,
    "3° Turno": 6000.0
  }
}
```

---

## Leituras do Contador

### Listar Leituras
```http
GET /leituras-contador?maquina_id=1&data_inicio=2026-03-01&data_fim=2026-03-15&turno=1° Turno
```
**Autenticação:** Requerida

**Parâmetros:**
- `maquina_id` (int, opcional): ID da máquina
- `data_inicio` (string, opcional): Data inicial (YYYY-MM-DD)
- `data_fim` (string, opcional): Data final (YYYY-MM-DD)
- `turno` (string, opcional): Filtro por turno
- `limit` (int, opcional): Limite de resultados (padrão: 50)

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 123,
      "maquina_id": 1,
      "maquina_nome": "Tear 01",
      "leitura_atual": 156789.0,
      "leitura_anterior": 156500.0,
      "producao_metros": 289.0,
      "producao_kg": 125.4,
      "turno": "1° Turno",
      "data_leitura": "2026-03-16",
      "hora_leitura": "14:30:00",
      "funcionario": "45",
      "urdumeiro": "23",
      "coringa": "67",
      "gramatura": 0.16,
      "largura": 2.1,
      "tipo_tecido": "CORPO 90",
      "em_treinamento": false,
      "observacoes": "Produção normal"
    }
  ]
}
```

### Registrar Leitura
```http
POST /leituras
```
**Autenticação:** Requerida

**Body:**
```json
{
  "maquina": 1,
  "leitura_atual": 156789,
  "turno": "1° Turno",
  "data_leitura": "2026-03-16",
  "hora_leitura": "14:30",
  "funcionario": "45",
  "urdumeiro": "23",
  "coringa": "67",
  "gramatura": 0.16,
  "largura": 2.1,
  "tipo_tecido": "CORPO 90",
  "em_treinamento": false,
  "observacoes": "Produção normal"
}
```

**Validações:**
- Produção por lançamento: > 0 metros e ≤ 800 metros
- Gramatura deve estar na lista suportada pela máquina
- Contador não pode ser menor que leitura anterior

**Resposta:**
```json
{
  "success": true,
  "message": "Leitura registrada com sucesso",
  "data": {
    "id": 123,
    "producao_metros": 289.0,
    "producao_kg": 125.4
  }
}
```

**Erros:**
```json
{
  "success": false,
  "error": "Não é permitido lançar mais de 800 metros por turno. Valor informado: 850 metros."
}
```

---

## Máquinas

### Listar Máquinas
```http
GET /maquinas?setor=Polijuta&ativo=true
```
**Autenticação:** Requerida

**Parâmetros:**
- `setor` (string, opcional): Filtro por setor
- `ativo` (boolean, opcional): Filtrar por status ativo/inativo

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "nome": "Tear 01",
      "setor": "Polijuta",
      "tipo_maquina": "Big Bag",
      "ativo": true,
      "contador_inicial": 150000.0,
      "gramaturas_suportadas": [435, 450, 465],
      "created_at": "2025-01-15T10:30:00"
    }
  ]
}
```

### Obter Máquina por ID
```http
GET /maquinas/<maquina_id>
```

### Criar Máquina
```http
POST /maquinas
```
**Autenticação:** Requerida (admin)

**Body:**
```json
{
  "nome": "Tear 10",
  "setor": "Polijuta",
  "tipo_maquina": "Big Bag",
  "ativo": true,
  "contador_inicial": 0,
  "gramaturas_suportadas": [435, 450, 465]
}
```

### Atualizar Máquina
```http
PUT /maquinas/<maquina_id>
```
**Autenticação:** Requerida (admin)

### Excluir Máquina
```http
DELETE /maquinas/<maquina_id>
```
**Autenticação:** Requerida (admin)

### Atualizar Status da Máquina
```http
PUT /maquinas/<id>/status
```
**Body:**
```json
{
  "status": "Em Produção"
}
```

---

## Metas

### Listar Metas
```http
GET /metas?mes=3&ano=2026&setor=Polijuta
```
**Autenticação:** Requerida

**Parâmetros:**
- `mes` (int, opcional): Mês (1-12)
- `ano` (int, opcional): Ano
- `setor` (string, opcional): Filtro por setor

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "mes": 3,
      "ano": 2026,
      "tipo_tecido": "Big Bag",
      "gramatura": "435",
      "largura": 2.1,
      "meta_metros": 50000,
      "premio_metros": 100.0,
      "setor": "Polijuta",
      "ativo": true
    }
  ]
}
```

### Criar Meta
```http
POST /metas
```
**Autenticação:** Requerida (admin)

**Body:**
```json
{
  "mes": 3,
  "ano": 2026,
  "tipo_tecido": "Big Bag",
  "gramatura": "435",
  "largura": 2.1,
  "meta_metros": 50000,
  "premio_metros": 100.0,
  "setor": "Polijuta",
  "ativo": true
}
```

### Atualizar Meta
```http
PUT /metas/<meta_id>
```

### Excluir Meta
```http
DELETE /metas/<meta_id>
```

### Ranking de Operadores
```http
GET /metas/ranking?mes=3&ano=2026&setor=Polijuta&turno=1° Turno
```
**Autenticação:** Requerida

**Parâmetros:**
- `mes` (int, obrigatório): Mês (1-12)
- `ano` (int, obrigatório): Ano
- `setor` (string, opcional): Filtro por setor
- `turno` (string, opcional): Filtro por turno

**Otimizado:** Esta rota foi otimizada para evitar N+1 queries. Ver [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md#4-approutesmetaspy-linhas-549-750---crítico---ranking-de-operadores)

**Resposta:**
```json
{
  "success": true,
  "ranking": [
    {
      "funcionario_id": "45",
      "nome": "João Silva",
      "producao_total": 5250.5,
      "meta_cumprida": true,
      "percentual": 105.0,
      "premio": 525.05,
      "leituras": 15,
      "dias_trabalhados": 20
    }
  ]
}
```

### Relatório de Premiação
```http
GET /metas/relatorio-premiacao?mes=3&ano=2026&setor=Polijuta
```
**Autenticação:** Requerida

### Buscar Metas
```http
GET /metas/buscar?tipo_tecido=Big Bag&gramatura=435&mes=3&ano=2026
```

### Detalhes do Funcionário
```http
GET /metas/funcionario/<funcionario_id>/detalhes?mes=3&ano=2026
```

---

## Acabamento

### Listar Máquinas de Acabamento
```http
GET /acabamento/maquinas
```
**Autenticação:** Requerida

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "nome": "Cortadeira 01",
      "setor": "Acabamento",
      "tipo": "Corte",
      "ativo": true
    }
  ]
}
```

### Criar Máquina de Acabamento
```http
POST /acabamento/maquinas
```

### Atualizar Máquina de Acabamento
```http
PUT /acabamento/maquinas/<id>
```

### Excluir Máquina de Acabamento
```http
DELETE /acabamento/maquinas/<id>
```

### Listar Funcionários do Acabamento
```http
GET /acabamento/funcionarios
```

### Criar Funcionário do Acabamento
```http
POST /acabamento/funcionarios
```

### Atualizar Funcionário do Acabamento
```http
PUT /acabamento/funcionarios/<id>
```

### Excluir Funcionário do Acabamento
```http
DELETE /acabamento/funcionarios/<id>
```

### Listar Lançamentos do Acabamento
```http
GET /acabamento/lancamentos?data_inicio=2026-03-01&data_fim=2026-03-15&maquina_id=1
```
**Autenticação:** Requerida

**Parâmetros:**
- `data_inicio` (string, opcional): Data inicial (YYYY-MM-DD)
- `data_fim` (string, opcional): Data final (YYYY-MM-DD)
- `maquina_id` (int, opcional): Filtro por máquina

**Otimizado:** Esta rota usa batch loading para evitar N+1 queries. Ver [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md#3-approutesacabamentopy-linha-89---batch-lancamentos)

### Criar Lançamento do Acabamento
```http
POST /acabamento/lancamentos
```
**Body:**
```json
{
  "maquina_id": 1,
  "funcionario_id": 5,
  "data": "2026-03-16",
  "turno": "1° Turno",
  "quantidade": 500,
  "tipo_operacao": "Corte",
  "observacoes": "Corte normal"
}
```

### Obter Lançamento por ID
```http
GET /acabamento/lancamentos/<id>
```

### Atualizar Lançamento
```http
PUT /acabamento/lancamentos/<id>
```

### Excluir Lançamento
```http
DELETE /acabamento/lancamentos/<id>
```

---

## Não Conformes

### Sistema Multi-Setor
O sistema possui três módulos independentes de Não Conformes:
- **Polijuta** (`/nao-conforme`)
- **Rafibag** (`/nao-conforme-rafibag`)
- **SUPRA** (`/nao-conforme-supra`)

Todos compartilham a mesma estrutura de endpoints.

### Listar Não Conformes (Polijuta)
```http
GET /nao-conforme?setor=Tecelagem&status=Pendente&data_inicio=2026-03-01
```
**Autenticação:** Requerida

**Parâmetros:**
- `setor` (string, opcional): Filtro por setor
- `status` (string, opcional): Pendente, Liberado, Rejeitado
- `data_inicio` (string, opcional): Data inicial (YYYY-MM-DD)
- `data_fim` (string, opcional): Data final (YYYY-MM-DD)

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "numero_nc": "NC-2026-001",
      "data_abertura": "2026-03-16",
      "produto": "Big Bag Branco",
      "quantidade": 100,
      "tipo_falha": "Defeito de Costura",
      "setor_origem": "Tecelagem",
      "status": "Pendente",
      "responsavel": "João Silva",
      "observacoes": "Análise em andamento"
    }
  ]
}
```

### Criar Não Conforme
```http
POST /nao-conforme
```
**Body:**
```json
{
  "produto": "Big Bag Branco",
  "quantidade": 100,
  "tipo_falha": "Defeito de Costura",
  "setor_origem": "Tecelagem",
  "descricao": "Costura fraca detectada",
  "responsavel": "João Silva"
}
```

### Atualizar Não Conforme
```http
PUT /nao-conforme/<nc_id>
```

### Liberar Não Conforme
```http
PUT /nao-conforme/<nc_id>/liberar
```
**Body:**
```json
{
  "parecer": "Aprovado para uso",
  "responsavel_liberacao": "Maria Santos"
}
```

### Excluir Não Conforme
```http
DELETE /nao-conforme/<nc_id>
```

### Listar Tipos de Falha
```http
GET /nao-conforme/tipos-falha
```

### Listar Setores
```http
GET /nao-conforme/setores
```

### Endpoints Rafibag
- `GET /nao-conforme-rafibag`
- `POST /nao-conforme-rafibag`
- `PUT /nao-conforme-rafibag/<nc_id>`
- `PUT /nao-conforme-rafibag/<nc_id>/liberar`
- `DELETE /nao-conforme-rafibag/<nc_id>`
- `GET /nao-conforme-rafibag/tipos-falha`
- `GET /nao-conforme-rafibag/setores`

### Endpoints SUPRA
- `GET /nao-conforme-supra`
- `POST /nao-conforme-supra`
- `PUT /nao-conforme-supra/<nc_id>`
- `PUT /nao-conforme-supra/<nc_id>/liberar`
- `DELETE /nao-conforme-supra/<nc_id>`
- `GET /nao-conforme-supra/tipos-falha`
- `GET /nao-conforme-supra/setores`

---

## Funcionários

### Listar Funcionários (Polijuta)
```http
GET /funcionarios?setor=Tecelagem&ativo=true
```
**Autenticação:** Requerida

**Parâmetros:**
- `setor` (string, opcional): Filtro por setor
- `ativo` (boolean, opcional): Filtrar por status ativo/inativo

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 45,
      "nome": "João Silva",
      "matricula": "45",
      "setor": "Tecelagem",
      "turno": "1° Turno",
      "funcao": "Operador de Tear",
      "ativo": true,
      "em_treinamento": false
    }
  ]
}
```

### Criar Funcionário
```http
POST /funcionarios
```
**Body:**
```json
{
  "nome": "Maria Santos",
  "matricula": "123",
  "setor": "Tecelagem",
  "turno": "1° Turno",
  "funcao": "Operador de Tear",
  "ativo": true,
  "em_treinamento": false
}
```

### Obter Funcionário por ID
```http
GET /funcionarios/<funcionario_id>
```

### Atualizar Funcionário
```http
PUT /funcionarios/<funcionario_id>
```

### Excluir Funcionário
```http
DELETE /funcionarios/<funcionario_id>
```

### Endpoints Rafibag
- `GET /funcionarios-rafibag`
- `POST /funcionarios-rafibag`
- `GET /funcionarios-rafibag/<funcionario_id>`
- `PUT /funcionarios-rafibag/<funcionario_id>`
- `DELETE /funcionarios-rafibag/<funcionario_id>`

---

## Produtos

### Listar Produtos
```http
GET /produtos?tipo=Big Bag&ativo=true
```
**Autenticação:** Requerida

**Parâmetros:**
- `tipo` (string, opcional): Filtro por tipo de produto
- `ativo` (boolean, opcional): Filtrar por status ativo/inativo

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "nome": "Big Bag Branco 1000kg",
      "tipo": "Big Bag",
      "codigo": "BB-1000-BR",
      "gramatura": 435,
      "largura": 2.1,
      "ativo": true,
      "descricao": "Big Bag padrão 1000kg"
    }
  ]
}
```

### Obter Produto por ID
```http
GET /produtos/<produto_id>
```

### Criar Produto
```http
POST /produtos
```
**Autenticação:** Requerida (admin)

**Body:**
```json
{
  "nome": "Big Bag Preto 1000kg",
  "tipo": "Big Bag",
  "codigo": "BB-1000-PT",
  "gramatura": 435,
  "largura": 2.1,
  "ativo": true,
  "descricao": "Big Bag preto 1000kg"
}
```

### Atualizar Produto
```http
PUT /produtos/<produto_id>
```

### Excluir Produto
```http
DELETE /produtos/<produto_id>
```

### Listar Tipos de Produtos
```http
GET /produtos/tipos
```
**Resposta:**
```json
{
  "success": true,
  "tipos": ["Big Bag", "Rafia", "Sling Bag", "BOPP"]
}
```

---

## Aparas

### Listar Aparas
```http
GET /aparas?data_inicio=2026-03-01&data_fim=2026-03-15&setor=Polijuta
```
**Autenticação:** Requerida

**Parâmetros:**
- `data_inicio` (string, opcional): Data inicial (YYYY-MM-DD)
- `data_fim` (string, opcional): Data final (YYYY-MM-DD)
- `setor` (string, opcional): Filtro por setor

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "data": "2026-03-16",
      "turno": "1° Turno",
      "maquina": "Tear 01",
      "tipo_apara": "Tecido com defeito",
      "quantidade_kg": 15.5,
      "motivo": "Fio rompido durante produção",
      "responsavel": "João Silva",
      "setor": "Polijuta"
    }
  ]
}
```

### Lançar Aparas
```http
POST /aparas
```
**Body:**
```json
{
  "data": "2026-03-16",
  "turno": "1° Turno",
  "maquina_id": 1,
  "tipo_apara": "Tecido com defeito",
  "quantidade_kg": 15.5,
  "motivo": "Fio rompido durante produção",
  "responsavel": "João Silva",
  "setor": "Polijuta"
}
```

### Excluir Aparas
```http
DELETE /aparas/<apara_id>
```

### Estatísticas de Aparas
```http
GET /aparas/estatisticas?mes=3&ano=2026&setor=Polijuta
```
**Resposta:**
```json
{
  "success": true,
  "periodo": {
    "mes": 3,
    "ano": 2026
  },
  "totais": {
    "quantidade_kg": 125.5,
    "registros": 15
  },
  "por_tipo": {
    "Tecido com defeito": 85.5,
    "Aparas": 40.0
  },
  "por_turno": {
    "1° Turno": 50.0,
    "2° Turno": 45.5,
    "3° Turno": 30.0
  }
}
```

---

## Tipos de Tecidos

### Listar Tipos de Tecidos
```http
GET /tipos-tecidos?ativo=true
```
**Autenticação:** Requerida

**Parâmetros:**
- `ativo` (boolean, opcional): Filtrar por status ativo/inativo

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "nome": "Big Bag",
      "codigo": "BB",
      "gramaturas_padrao": [435, 450, 465],
      "larguras_padrao": [2.1, 2.4],
      "ativo": true,
      "descricao": "Tecido para Big Bags"
    }
  ]
}
```

### Listar Tipos Ativos
```http
GET /tipos-tecidos/ativos
```

### Obter Tipo por ID
```http
GET /tipos-tecidos/<tipo_id>
```

### Criar Tipo de Tecido
```http
POST /tipos-tecidos
```
**Autenticação:** Requerida (admin)

**Body:**
```json
{
  "nome": "BOPP",
  "codigo": "BP",
  "gramaturas_padrao": [400, 420],
  "larguras_padrao": [2.0],
  "ativo": true,
  "descricao": "Tecido BOPP"
}
```

### Atualizar Tipo de Tecido
```http
PUT /tipos-tecidos/<tipo_id>
```

### Excluir Tipo de Tecido
```http
DELETE /tipos-tecidos/<tipo_id>
```

### Inicializar Tipos Padrão
```http
POST /tipos-tecidos/inicializar
```
**Autenticação:** Requerida (admin)

Cria automaticamente os tipos padrão: Big Bag, Rafia, Sling Bag, BOPP

---

## ATAs

### Listar ATAs (Polijuta)
```http
GET /api/atas?data_inicio=2026-03-01&data_fim=2026-03-15&setor=Tecelagem
```
**Autenticação:** Requerida

**Parâmetros:**
- `data_inicio` (string, opcional): Data inicial (YYYY-MM-DD)
- `data_fim` (string, opcional): Data final (YYYY-MM-DD)
- `setor` (string, opcional): Filtro por setor

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "numero": "ATA-2026-001",
      "data": "2026-03-16",
      "tipo": "Manutenção Preventiva",
      "descricao": "Troca de correia transportadora",
      "setor": "Tecelagem",
      "responsavel": "João Silva",
      "status": "Concluído",
      "prazo": "2026-03-20",
      "observacoes": "Manutenção realizada conforme cronograma"
    }
  ]
}
```

### Obter ATA por ID
```http
GET /api/atas/<id>
```

### Criar ATA
```http
POST /api/atas
```
**Body:**
```json
{
  "numero": "ATA-2026-002",
  "data": "2026-03-16",
  "tipo": "Manutenção Corretiva",
  "descricao": "Reparo na máquina 03",
  "setor": "Tecelagem",
  "responsavel": "Maria Santos",
  "prazo": "2026-03-18"
}
```

### Atualizar ATA
```http
PUT /api/atas/<id>
```

### Excluir ATA
```http
DELETE /api/atas/<id>
```

### Endpoints SUPRA
- `GET /api/atas-supra`
- `GET /api/atas-supra/<id>`
- `POST /api/atas-supra`
- `PUT /api/atas-supra/<id>`
- `DELETE /api/atas-supra/<id>`

---

## Usuários

### Listar Usuários
```http
GET /users
```
**Autenticação:** Requerida (admin)

**Resposta:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "username": "joao.silva",
      "email": "joao@polijuta.com.br",
      "nome_completo": "João Silva",
      "turno": "1° Turno",
      "funcao": "Supervisor",
      "ativo": true,
      "admin": false,
      "access_pages": ["polijuta", "metas"]
    }
  ]
}
```

### Criar Usuário
```http
POST /users
```
**Autenticação:** Requerida (admin)

**Body:**
```json
{
  "username": "maria.santos",
  "email": "maria@polijuta.com.br",
  "password": "senha123",
  "nome_completo": "Maria Santos",
  "turno": "2° Turno",
  "funcao": "Operador",
  "ativo": true,
  "admin": false,
  "access_pages": ["polijuta"]
}
```

---

## Setores do Sistema

### Listar Setores
```http
GET /setores
```
**Resposta:**
```json
{
  "success": true,
  "setores": [
    {
      "id": "Polijuta",
      "nome": "Polijuta",
      "descricao": "Produção de Big Bags"
    },
    {
      "id": "Rafibag",
      "nome": "Rafibag",
      "descricao": "Produção de Rafia"
    },
    {
      "id": "SUPRA",
      "nome": "SUPRA",
      "descricao": "Produção SUPRA"
    }
  ]
}
```

---

## Tipos de Máquina

### Listar Tipos de Tecido Suportados
```http
GET /maquinas/tipos-tecido
```
**Resposta:**
```json
{
  "success": true,
  "tipos": [
    "CORPO 90",
    "CORPO 100",
    "CORPO 110",
    "FUNDO 100",
    "PAINEL"
  ]
}
```

---

## Otimizações de Performance

### Rotas Otimizadas para N+1 Queries

As seguintes rotas foram otimizadas para evitar problemas de **N+1 queries**:

| Rota | Arquivo | Otimização | Documentação |
|-------------------------------|-----------------|---------------------------|-----------------------------------------------------------------------------|
| `GET /leituras-contador`      | `producao.py`   | Bulk load de funcionários | [Ver detalhes](OTIMIZACAO_N1_APLICADA.md#2-approutesproducaopy-linha-1220)  |
| `GET /acabamento/lancamentos` | `acabamento.py` | Batch loading             | [Ver detalhes](OTIMIZACAO_N1_APLICADA.md#3-approutesacabamentopy-linha-89)  |
| `GET /metas/ranking`          | `metas.py`      | Query única para ranking  | [Ver detalhes](OTIMIZACAO_N1_APLICADA.md#4-approutesmetaspy-linhas-549-750) |

Para mais informações sobre otimizações, consulte:
- [OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md) - Pool de conexões e configurações
- [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md) - Detalhes das 26 correções de N+1 queries
- [GUIA_OTIMIZACAO_RAPIDO.md](GUIA_OTIMIZACAO_RAPIDO.md) - Como aplicar otimizações em produção

---

## Controle de Acesso

### Níveis de Permissão

1. **Usuário Normal**: Acesso aos módulos configurados em `access_pages`
2. **Admin**: Acesso completo a todas as funcionalidades

### Páginas/Módulos Disponíveis
- `polijuta` - Módulo Polijuta (Leituras, Metas)
- `rafibag` - Módulo Rafibag
- `supra` - Módulo SUPRA
- `acabamento` - Módulo de Acabamento
- `nao_conforme` - Não Conformes
- `metas` - Sistema de Metas e Prêmios
- `admin` - Painel Administrativo

---

## Padrões de Resposta

### Sucesso
```json
{
  "success": true,
  "data": { /* dados */ },
  "message": "Operação realizada com sucesso"
}
```

### Erro de Validação
```json
{
  "success": false,
  "error": "Descrição do erro",
  "field": "campo_com_erro"
}
```

### Erro de Autenticação
```json
{
  "authenticated": false,
  "error": "Autenticação necessária"
}
```
**Status:** 401 Unauthorized

### Erro de Permissão
```json
{
  "success": false,
  "error": "Permissão negada"
}
```
**Status:** 403 Forbidden

### Erro de Recurso Não Encontrado
```json
{
  "success": false,
  "error": "Recurso não encontrado"
}
```
**Status:** 404 Not Found

### Erro de Servidor
```json
{
  "success": false,
  "error": "Erro interno do servidor",
  "details": "Detalhes técnicos do erro"
}
```
**Status:** 500 Internal Server Error

---

## Documentação Relacionada

- [GUIA_RAPIDO.md](GUIA_RAPIDO.md) - Referência rápida para desenvolvedores
- [MODULO_LEITURAS_CONTADOR.md](MODULO_LEITURAS_CONTADOR.md) - Documentação detalhada do módulo de leituras
- [MODULO_ACABAMENTO.md](MODULO_ACABAMENTO.md) - Documentação do módulo de acabamento
- [OTIMIZACAO_BANCO.md](OTIMIZACAO_BANCO.md) - Otimizações de banco de dados
- [OTIMIZACAO_N1_APLICADA.md](OTIMIZACAO_N1_APLICADA.md) - Correções de N+1 queries

---

## Changelog da API

### 16/03/2026
- Adicionado suporte ao campo `coringa` em leituras do contador
- Otimizadas 26 queries (N+1 problem) em várias rotas
- Melhorado ranking de operadores com query única
- Adicionadas validações de gramatura suportada por máquina
- Adicionada tela de Lançamentos do Setor Célula Corte Rafibag
- 
---

**Suporte Técnico**
- Documentação: `/docs/API_REFERENCE`
- Reportar bugs: Consultar equipe de TI
