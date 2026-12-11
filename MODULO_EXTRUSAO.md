# Módulo de Produção Extrusão

## Descrição

O módulo de **Produção Extrusão** permite o controle de consumo de materiais por máquina no setor de extrusão. Baseado em um conversor de materiais, o sistema calcula automaticamente o peso em KG com base na quantidade de embalagens lançadas.

## Funcionalidades

### 1. Controle de Consumo por Máquina
- Lançamento de consumo de materiais por máquina, turno e data
- Cálculo automático de peso em KG baseado no material e quantidade de embalagens
- Filtros por período, máquina, turno e material
- Visualização em tabela com todas as informações

### 2. Gerenciamento de Materiais
- Cadastro de materiais com código, nome e conversão para KG
- Definição de unidade de medida (PACOTE, BAG, etc.)
- Classificação por tipo (Resina, Composto, Pigmento, Reciclado, Aditivo)
- Tabela de conversão visual no estilo "1 PACOTE = 25 KG"

### 3. Estatísticas
- Total de lançamentos no período
- Total de consumo em KG
- Total de embalagens consumidas
- Consumo do dia atual

### 4. Turnos
- TURNO A
- TURNO B
- TURNO C


### Tabela: `materiais_extrusao`
- `id`: Identificador único
- `nome`: Nome do material
- `unidade_medida`: PACOTE, BAG, etc.
- `peso_por_unidade`: Peso em KG de cada unidade
- `tipo`: Tipo do material (Resina, Composto, etc.)
- `observacoes`: Observações adicionais
- `ativo`: Status do material

### Tabela: `maquinas_extrusao`
- `id`: Identificador único
- `codigo`: Código da máquina (EXT-01, EXT-02, etc.)
- `nome`: Nome da máquina (Máquina 1, Máquina 2, etc.)
- `tipo`: Tipo da máquina
- `capacidade_hora`: Capacidade por hora
- `status`: Status operacional
- `ativo`: Status da máquina

### Tabela: `lancamentos_extrusao`
- `id`: Identificador único
- `maquina_id`: Referência para máquina
- `material_id`: Referência para material
- `data`: Data do lançamento
- `turno`: Turno (TURNO A, B ou C)
- `quantidade_embalagens`: Quantidade de embalagens consumidas
- `peso_kg`: Peso total calculado em KG
- `observacoes`: Observações do lançamento
- `ativo`: Status do lançamento

## Instalação

### 1. Executar Script SQL
Execute o script SQL no PostgreSQL:
```bash
psql -U seu_usuario -d seu_banco -f scripts/create_extrusao_tables.sql
```

Ou copie e cole o conteúdo do arquivo `scripts/create_extrusao_tables.sql` diretamente no pgAdmin ou outro cliente PostgreSQL.

### 2. Configurar Permissões
No sistema de controle de acesso, adicione a permissão `producao_extrusao` para os usuários que devem ter acesso ao módulo.

### 3. Acessar o Módulo
O módulo estará disponível no menu lateral:
- **POLIJUTA** > **Produção Extrusão** > **Controle de Consumo**
- URL: `/producao-extrusao`

## Interface

### Tela Principal
A tela principal contém:

1. **Cards de Estatísticas**
   - Total Lançamentos
   - Total Consumo (kg)
   - Total Embalagens
   - Consumo Hoje

2. **Filtros de Consulta**
   - Data Início e Data Fim
   - Máquina
   - Turno
   - Material
   - Botão "Filtrar"

3. **Tabela de Lançamentos**
   - Colunas: Máquina, Turno, Data, Material, Qtd Embalagens, KG, Observações, Ações
   - Ações: Editar e Excluir

4. **Conversor de Consumo**
   - Tabela visual de materiais com conversões
   - Exemplo: H 503 | 1 PACOTE = 25 KG
   - Lista de turnos disponíveis

### Botões de Ação
- **Novo Lançamento**: Abre modal para criar lançamento
- **Gerenciar Materiais**: Abre modal para adicionar/editar materiais
- **Exportar**: Exporta dados para CSV

## Como Usar

### Cadastrar um Lançamento

1. Clique em **"Carregar"**
2. Preencha os campos:
   - **Data**: Data do consumo
   - **Turno**: Selecione TURNO A, B ou C
   - **Máquina**: Identifique a máquina a realizar o lançamento
   - **Material**: Selecione o material consumido
   - **Quantidade Embalagens**: Digite a quantidade
   - O **Peso Total (KG)** será calculado automaticamente
3. Se necessário adcione mais materiais clicando em ** "+ Adicionar" ** no topo do modal
4. Se necessário remova materiais clicando no ícone ** "X" ** ao lado do material
5. A pagina já salva automaticamente o lançamento a cada 1 segundo

### Filtrar Lançamentos

1. Defina os filtros desejados:
   - Período (data início e fim)
   - Máquina específica ou todas
   - Turno específico ou todos
   - Material específico ou todos
2. Clique em **"Filtrar"**

### Exportar Dados

1. Configure os filtros desejados
2. Clique em **"Exportar"**
3. O arquivo CSV será baixado automaticamente

## APIs Disponíveis

### Materiais
- `GET /api/extrusao/materiais` - Listar materiais
- `POST /api/extrusao/materiais` - Criar material
- `PUT /api/extrusao/materiais/<id>` - Atualizar material
- `DELETE /api/extrusao/materiais/<id>` - Excluir material (soft delete)

### Máquinas
- `GET /api/extrusao/maquinas` - Listar máquinas
- `POST /api/extrusao/maquinas` - Criar máquina

### Lançamentos
- `GET /api/extrusao/lancamentos` - Listar lançamentos (com filtros)
- `POST /api/extrusao/lancamentos` - Criar lançamento
- `PUT /api/extrusao/lancamentos/<id>` - Atualizar lançamento
- `DELETE /api/extrusao/lancamentos/<id>` - Excluir lançamento (soft delete)

### Relatórios
- `GET /api/extrusao/relatorio/consumo` - Relatório de consumo por material

## Materiais Pré-Cadastrados

Os seguintes materiais são cadastrados automaticamente:

| Nome                   | Unidade | Peso (KG) | Tipo      |
|------------------------|---------|-----------|-----------|
| Resina H 503           | PACOTE  | 25        | Resina    |
| Resina H 503 BAG       | BAG     | 1.250     | Resina    |
| Resina ZARAPLAST       | PACOTE  | 25        | Resina    |
| Resina PG 480          | PACOTE  | 25        | Resina    |
| Resina PG 480 BAG      | BAG     | 1.250     | Resina    |
| Composto BSA           | PACOTE  | 25        | Composto  |
| Composto CP 741        | PACOTE  | 25        | Composto  |
| Material Reciclado     | PACOTE  | 25        | Reciclado |
| Material Reciclado BAG | BAG     | 1.250     | Reciclado |
| Aditivo ANTI-UV        | PACOTE  | 25        | Aditivo   |
| Composto BN            | PACOTE  | 25        | Composto  |
| Pigmento Colorido      | PACOTE  | 25        | Pigmento  |

## Controle de Acesso

Para permitir acesso ao módulo, adicione a permissão `producao_extrusao` ao usuário na tabela `user_access_pages`.

## Arquivos do Módulo

- **Model**: `app/models/extrusao.py`
- **Routes**: `app/routes/extrusao.py`
- **Template**: `app/templates/producao_extrusao.html`
- **JavaScript**: `app/static/js/producao-extrusao.js`
- **Migração SQL**: `scripts/create_extrusao_tables.sql`
- **Documentação**: `docs/MODULO_EXTRUSAO.md` (este arquivo)

## Dicas

1. **Cálculo Automático**: O peso em KG é calculado automaticamente multiplicando a quantidade de embalagens pelo peso por unidade do material
2. **Conversões**: Materiais em BAG geralmente têm 1.250 KG (50 pacotes de 25 KG)
3. **Filtros**: Use os filtros para análises específicas por período, máquina ou turno
4. **Exportação**: Exporte os dados para análises externas em Excel ou Power BI

## Suporte
