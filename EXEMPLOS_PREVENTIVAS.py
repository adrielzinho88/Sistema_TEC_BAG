"""
Exemplo: Como adicionar mais preventivas (Mecânica, Hidráulica, etc)

Este é um exemplo de como estruturar e adicionar novas preventivas ao sistema.
Cada preventiva segue o mesmo padrão.
"""

# EXEMPLO 1: Adicionar tipo Mecânica (se não existir)
# ===================================================

from app.models.preventivas import TipoManutencao, ModeloPreventiva, ItemPreventiva

# 1. Criar tipo de manutencao
tipo_mecanica = TipoManutencao(
    nome='Mecanica',
    descricao='Manutencao Mecanica',
    setor='Sala de Maquinas',
    ativo=True
)
db.session.add(tipo_mecanica)
db.session.commit()

# 2. Criar modelo preventiva
modelo = ModeloPreventiva(
    codigo='RQ10.005',
    titulo='Controle de Rolamentos e Lubrificacao',
    descricao='Preventiva de manutencao mecanica para rolamentos e lubrificacao',
    tipo_manutencao_id=tipo_mecanica.id,
    setor='Sala de Maquinas',
    intervalo_dias=14,  # A cada 14 dias
    duracao_estimada_minutos=45,
    ativo=True
)
db.session.add(modelo)
db.session.flush()

# 3. Adicionar itens (checklist)
itens = [
    ItemPreventiva(
        modelo_id=modelo.id,
        numero_item='1',
        descricao='Verificar folga de rolamentos',
        tipo_resposta='SIM_NAO',
        valor_esperado='Sem folga excessiva',
        ordem=1
    ),
    ItemPreventiva(
        modelo_id=modelo.id,
        numero_item='2',
        descricao='Lubrificacao rolamento principal',
        tipo_resposta='SIM_NAO',
        valor_esperado='Lubrificado',
        ordem=2
    ),
    ItemPreventiva(
        modelo_id=modelo.id,
        numero_item='3',
        descricao='Temperatura rolamento (C)',
        tipo_resposta='TEMPERATURA',
        valor_minimo=30,
        valor_maximo=70,
        valor_nominal=50,
        unidade='C',
        ordem=3
    ),
    ItemPreventiva(
        modelo_id=modelo.id,
        numero_item='4',
        descricao='Vibração em rpm',
        tipo_resposta='VALOR_NUMERICO',
        valor_minimo=0,
        valor_maximo=100,
        valor_nominal=50,
        unidade='rpm',
        ordem=4
    ),
    ItemPreventiva(
        modelo_id=modelo.id,
        numero_item='5',
        descricao='Observacoes adicionais',
        tipo_resposta='TEXTO_LIVRE',
        ordem=5
    )
]

for item in itens:
    db.session.add(item)

db.session.commit()

print("✅ Preventiva RQ10.005 (Mecanica) criada com sucesso!")
print("   - 5 itens adicionados")
print("   - Pronta para usar no sistema")


# EXEMPLO 2: Via planilha Excel
# ==============================

# Se você tem uma planilha em Excel, pode fazer assim:

import openpyxl
from datetime import datetime

file_path = r'planilha_preventiva.xlsx'
wb = openpyxl.load_workbook(file_path)
ws = wb.active

# Ler dados da planilha:
# Linha 1: Titulo
# Linha 2: Codigo/RQ
# Linha 3: Tipo
# Linha 4+: Items do checklist

titulo = ws['A1'].value  # Ex: Controle de Hidraulica
codigo = ws['A2'].value  # Ex: RQ10.006
tipo_nome = ws['A3'].value  # Ex: Hidraulica

# Criar tipo se não existir
tipo = TipoManutencao.query.filter_by(nome=tipo_nome).first()
if not tipo:
    tipo = TipoManutencao(nome=tipo_nome, ativo=True)
    db.session.add(tipo)
    db.session.commit()

# Criar modelo
modelo = ModeloPreventiva(
    codigo=codigo,
    titulo=titulo,
    tipo_manutencao_id=tipo.id,
    setor='Sala de Maquinas',
    intervalo_dias=7,
    duracao_estimada_minutos=60,
    ativo=True
)
db.session.add(modelo)
db.session.flush()

# Ler items da planilha (a partir de linha 4)
ordem = 1
for row in ws.iter_rows(min_row=4, max_col=5):
    descricao = row[0].value
    tipo_resposta = row[1].value or 'TEXTO_LIVRE'
    valor_min = row[2].value
    valor_max = row[3].value
    
    if descricao:
        item = ItemPreventiva(
            modelo_id=modelo.id,
            numero_item=str(ordem),
            descricao=descricao,
            tipo_resposta=tipo_resposta,
            valor_minimo=valor_min,
            valor_maximo=valor_max,
            ordem=ordem
        )
        db.session.add(item)
        ordem += 1

db.session.commit()
print(f"✅ Preventiva {codigo} ({tipo_nome}) criada via Excel!")


# EXEMPLO 3: Registrar uma Execução
# ==================================

from datetime import datetime
from app.utils.timezone import agora

execucao = ExecutaoPreventiva(
    modelo_id=modelo.id,
    ordem_servico='OS-002',
    tecnico='Fabricio Camargo',
    data_planejada=datetime.now(),
    setor='Sala de Maquinas',
    responsavel_id=1,  # ID do usuario admin
    status='Em Andamento'
)
db.session.add(execucao)
db.session.flush()

# Registrar respostas para cada item
itens = ItemPreventiva.query.filter_by(modelo_id=modelo.id).all()
for item in itens:
    resposta = RespostaItemPreventiva(
        execucao_id=execucao.id,
        item_id=item.id,
        valor_resposta='SIM' if item.tipo_resposta == 'SIM_NAO' else '55',  # Exemplo
        conformidade_ok=True
    )
    db.session.add(resposta)

db.session.commit()
print(f"✅ Execução registrada! Conformidade: {execucao.calcular_conformidade()}%")


# EXEMPLO 4: Consultar todas as preventivas
# ==========================================

# Listar todos os modelos
modelos = ModeloPreventiva.query.all()
for modelo in modelos:
    print(f"\n📋 {modelo.codigo} - {modelo.titulo}")
    print(f"   Tipo: {modelo.tipo_manutencao.nome}")
    print(f"   Itens: {len(modelo.itens)}")
    for item in modelo.itens:
        print(f"     {item.numero_item}. {item.descricao} ({item.tipo_resposta})")

# Listar execuções de um modelo
execucoes = ExecutaoPreventiva.query.filter_by(modelo_id=modelo.id).all()
for execucao in execucoes:
    conformidade = execucao.calcular_conformidade()
    print(f"\n✅ {execucao.ordem_servico} - {conformidade}% conforme")


# ESTRUTURA DE TIPOS DE RESPOSTA
# ==============================

"""
1. SIM_NAO
   - Resposta: SIM ou NAO
   - Validação: Resposta == Esperado
   - Exemplo: "Verificar funcionamento" → Esperado: SIM

2. VALOR_NUMERICO
   - Resposta: Número
   - Validação: valor_min <= Resposta <= valor_max
   - Exemplo: "Tensão da rede (V)" → Min: 220, Max: 240

3. TEMPERATURA
   - Resposta: Número com unidade °C
   - Validação: valor_min <= Resposta <= valor_max
   - Exemplo: "Temperatura motor (C)" → Min: 50, Max: 80

4. TEXTO_LIVRE
   - Resposta: Texto
   - Validação: Campo preenchido (não vazio)
   - Exemplo: "Observações adicionais"

5. N_A (Não Aplicável)
   - Resposta: N/A
   - Validação: Sempre conforme (pula item)
   - Exemplo: "Item opcional quando máquina desligada"
"""

# PERMISSÕES NO SISTEMA
# =====================

"""
Adicionar usuário com acesso a preventivas:

ACCESS_PAGES = {
    'preventiva_modelos': 'Listar Modelos',
    'preventiva_novo_modelo': 'Criar Modelo',
    'preventiva_execucoes': 'Listar Execuções',
    'preventiva_nova_execucao': 'Criar Execução',
    'preventiva_relatorio': 'Relatórios',
}

# No controlador de acesso:
def has_page_access(pagina):
    if current_user.admin:
        return True
    return pagina in ACCESS_PAGES  # Simplificado
"""

print("""
═══════════════════════════════════════════════════════════════════
 COMO USAR ESTE ARQUIVO
═══════════════════════════════════════════════════════════════════

1. ADICIONAR NOVA PREVENTIVA:
   - Copie o EXEMPLO 1 ou 2
   - Adapte os valores
   - Execute em um terminal Python com Flask

2. REGISTRAR EXECUÇÃO:
   - Use EXEMPLO 3
   - Sistema valida automaticamente

3. CONSULTAR:
   - Use EXEMPLO 4
   - Veja modelos, itens, execuções

4. IMPORT VIA EXCEL:
   - Prepare planilha com formato especificado
   - Execute EXEMPLO 2 (adaptado ao seu arquivo)

═══════════════════════════════════════════════════════════════════
""")
