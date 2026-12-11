"""
Script para popular as tabelas de extrusão com dados iniciais
"""
import os
from dotenv import load_dotenv

# Carregar .env
load_dotenv()

# Corrigir DATABASE_URL se necessário
db_url = os.getenv('DATABASE_URL', '')
if db_url.startswith('jdbc:'):
    db_url = db_url.replace('jdbc:', '')
    os.environ['DATABASE_URL'] = db_url

from app import create_app
from app.models.user import db
from app.models.extrusao import MaterialExtrusao, MaquinaExtrusao

app = create_app()

with app.app_context():
    print("\n" + "="*60)
    print("INSERINDO DADOS INICIAIS - MÓDULO EXTRUSÃO")
    print("="*60)
    
    # Inserir materiais
    print("\n🔄 Inserindo materiais...")
    materiais_dados = [
        ('H 503', 'Resina H 503', 'PACOTE', 25.000, 'Resina'),
        ('H 503 BAG', 'Resina H 503 BAG', 'BAG', 1250.000, 'Resina'),
        ('ZARAPLAST', 'Resina ZARAPLAST', 'PACOTE', 25.000, 'Resina'),
        ('PG 480', 'Resina PG 480', 'PACOTE', 25.000, 'Resina'),
        ('PG 480 BAG', 'Resina PG 480 BAG', 'BAG', 1250.000, 'Resina'),
        ('COMPOSTO BSA', 'Composto BSA', 'PACOTE', 25.000, 'Composto'),
        ('CP 741', 'Composto CP 741', 'PACOTE', 25.000, 'Composto'),
        ('RECICLADO', 'Material Reciclado', 'PACOTE', 25.000, 'Reciclado'),
        ('RECICLADO BAG', 'Material Reciclado BAG', 'BAG', 1250.000, 'Reciclado'),
        ('ANTI-UV', 'Aditivo ANTI-UV', 'PACOTE', 25.000, 'Aditivo'),
        ('COMPOSTO BN', 'Composto BN', 'PACOTE', 25.000, 'Composto'),
        ('PIGMENTO COLORIDO', 'Pigmento Colorido', 'PACOTE', 25.000, 'Pigmento'),
    ]
    
    for codigo, nome, unidade, peso, tipo in materiais_dados:
        # Verificar se já existe
        existe = MaterialExtrusao.query.filter_by(codigo=codigo).first()
        if not existe:
            material = MaterialExtrusao(
                nome=nome,
                unidade_medida=unidade,
                peso_por_unidade=peso,
                tipo=tipo
            )
            db.session.add(material)
            print(f"   ✓ - {nome} ({unidade} = {peso} KG)")
        else:
            print(f"   ⊙ {codigo} já existe")
    
    db.session.commit()
    print(f"\n✅ {len(materiais_dados)} materiais processados!")
    
    # Inserir máquinas
    print("\n🔄 Inserindo máquinas...")
    maquinas_dados = [
        ('EXT-01', 'Máquina 1', 'Extrusora', 150.00),
        ('EXT-02', 'Máquina 2', 'Extrusora', 150.00),
        ('EXT-03', 'Máquina 3', 'Extrusora', 150.00),
        ('EXT-04', 'Máquina 4', 'Extrusora', 150.00),
        ('EXT-05', 'Máquina 5', 'Extrusora', 150.00),
        ('EXT-06', 'Máquina 6', 'Extrusora', 150.00),
    ]
    
    for codigo, nome, tipo, capacidade in maquinas_dados:
        # Verificar se já existe
        existe = MaquinaExtrusao.query.filter_by(codigo=codigo).first()
        if not existe:
            maquina = MaquinaExtrusao(
                codigo=codigo,
                nome=nome,
                tipo=tipo,
                capacidade_hora=capacidade
            )
            db.session.add(maquina)
            print(f"   ✓ {codigo} - {nome} (Cap: {capacidade} kg/h)")
        else:
            print(f"   ⊙ {codigo} já existe")
    
    db.session.commit()
    print(f"\n✅ {len(maquinas_dados)} máquinas processadas!")
    
    # Verificar contagens finais
    count_mat = MaterialExtrusao.query.filter_by(ativo=True).count()
    count_maq = MaquinaExtrusao.query.filter_by(ativo=True).count()
    
    print("\n" + "="*60)
    print("📊 RESUMO FINAL:")
    print(f"   • Total de materiais ativos: {count_mat}")
    print(f"   • Total de máquinas ativas: {count_maq}")
    print("="*60)
    print("\n✅ Dados iniciais inseridos com sucesso!")
    print("\n🚀 O módulo de Produção Extrusão está pronto para uso!")
    print("   Acesse: /producao-extrusao\n")
