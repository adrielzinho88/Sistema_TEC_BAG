"""
Script para verificar e criar tabelas de extrusão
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
    print(f"✓ DATABASE_URL corrigida: {db_url.split('@')[1] if '@' in db_url else 'configurada'}")

from app import create_app
from app.models.user import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    # Verificar se as tabelas existem
    query = text("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_name IN ('materiais_extrusao', 'maquinas_extrusao', 'lancamentos_extrusao')
        ORDER BY table_name;
    """)
    
    try:
        result = db.session.execute(query)
        tabelas = [row[0] for row in result]
        
        print("\n" + "="*60)
        print("VERIFICAÇÃO DE TABELAS DE EXTRUSÃO")
        print("="*60)
        
        if len(tabelas) == 3:
            print("\n✅ TODAS AS TABELAS EXISTEM:")
            for tabela in tabelas:
                print(f"   • {tabela}")
            
            # Verificar dados
            count_mat = db.session.execute(text("SELECT COUNT(*) FROM materiais_extrusao")).scalar()
            count_maq = db.session.execute(text("SELECT COUNT(*) FROM maquinas_extrusao")).scalar()
            count_lanc = db.session.execute(text("SELECT COUNT(*) FROM lancamentos_extrusao")).scalar()
            
            print(f"\n📊 Estatísticas:")
            print(f"   • Materiais cadastrados: {count_mat}")
            print(f"   • Máquinas cadastradas: {count_maq}")
            print(f"   • Lançamentos registrados: {count_lanc}")
            
        elif len(tabelas) > 0:
            print(f"\n⚠️  APENAS {len(tabelas)} TABELA(S) ENCONTRADA(S):")
            for tabela in tabelas:
                print(f"   • {tabela}")
            print("\n❌ Tabelas faltando:")
            todas = ['lancamentos_extrusao', 'maquinas_extrusao', 'materiais_extrusao']
            for t in todas:
                if t not in tabelas:
                    print(f"   ✗ {t}")
        else:
            print("\n❌ NENHUMA TABELA DE EXTRUSÃO ENCONTRADA")
            print("\n🔧 As tabelas precisam ser criadas!")
            print("\nDeseja criar as tabelas agora? (s/n): ", end='')
            resposta = input().strip().lower()
            
            if resposta == 's':
                print("\n🔄 Criando tabelas...")
                from app.models.extrusao import MaterialExtrusao, MaquinaExtrusao, LancamentoExtrusao
                db.create_all()
                print("✅ Tabelas criadas com sucesso!")
                
                print("\n🔄 Inserindo dados iniciais...")
                # Inserir materiais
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
                    material = MaterialExtrusao(
                        codigo=codigo,
                        nome=nome,
                        unidade_medida=unidade,
                        peso_por_unidade=peso,
                        tipo=tipo
                    )
                    db.session.add(material)
                
                # Inserir máquinas
                maquinas_dados = [
                    ('EXT-01', 'Máquina 1', 'Extrusora', 150.00),
                    ('EXT-02', 'Máquina 2', 'Extrusora', 150.00),
                    ('EXT-03', 'Máquina 3', 'Extrusora', 150.00),
                    ('EXT-04', 'Máquina 4', 'Extrusora', 150.00),
                    ('EXT-05', 'Máquina 5', 'Extrusora', 150.00),
                    ('EXT-06', 'Máquina 6', 'Extrusora', 150.00),
                ]
                
                for codigo, nome, tipo, capacidade in maquinas_dados:
                    maquina = MaquinaExtrusao(
                        codigo=codigo,
                        nome=nome,
                        tipo=tipo,
                        capacidade_hora=capacidade
                    )
                    db.session.add(maquina)
                
                db.session.commit()
                print("✅ Dados iniciais inseridos!")
                print(f"   • {len(materiais_dados)} materiais")
                print(f"   • {len(maquinas_dados)} máquinas")
            else:
                print("\n⚠️  Operação cancelada")
        
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        print("\nVerifique:")
        print("1. Se o PostgreSQL está rodando")
        print("2. Se as credenciais no .env estão corretas")
        print("3. Se o banco de dados existe")
