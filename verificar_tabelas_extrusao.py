"""
Script para verificar se as tabelas de extrusão existem no banco
"""
from app import create_app, db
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
    
    result = db.session.execute(query)
    tabelas = [row[0] for row in result]
    
    print("\n" + "="*60)
    print("VERIFICAÇÃO DE TABELAS DE EXTRUSÃO")
    print("="*60)
    
    if len(tabelas) == 3:
        print("\n✅ TODAS AS TABELAS EXISTEM:")
        for tabela in tabelas:
            print(f"   • {tabela}")
    elif len(tabelas) > 0:
        print(f"\n⚠️  APENAS {len(tabelas)} TABELA(S) ENCONTRADA(S):")
        for tabela in tabelas:
            print(f"   • {tabela}")
        print("\nTabelas faltando:")
        todas = ['lancamentos_extrusao', 'maquinas_extrusao', 'materiais_extrusao']
        for t in todas:
            if t not in tabelas:
                print(f"   ✗ {t}")
    else:
        print("\n❌ NENHUMA TABELA DE EXTRUSÃO ENCONTRADA")
        print("\nÉ necessário executar a migração!")
    
    # Verificar se há dados nas tabelas (se existirem)
    if 'materiais_extrusao' in tabelas:
        count_mat = db.session.execute(text("SELECT COUNT(*) FROM materiais_extrusao")).scalar()
        print(f"\n📊 Materiais cadastrados: {count_mat}")
    
    if 'maquinas_extrusao' in tabelas:
        count_maq = db.session.execute(text("SELECT COUNT(*) FROM maquinas_extrusao")).scalar()
        print(f"📊 Máquinas cadastradas: {count_maq}")
    
    if 'lancamentos_extrusao' in tabelas:
        count_lanc = db.session.execute(text("SELECT COUNT(*) FROM lancamentos_extrusao")).scalar()
        print(f"📊 Lançamentos registrados: {count_lanc}")
    
    print("\n" + "="*60)
