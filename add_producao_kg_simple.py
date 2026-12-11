"""
Script simples para adicionar coluna producao_kg usando sqlite3
"""
import sqlite3
import os
from pathlib import Path

# Caminho do banco de dados
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / 'app' / 'database' / 'TEC_BAG.db'

print("\n" + "="*60)
print("ADICIONANDO COLUNA producao_kg")
print("="*60 + "\n")

print(f"Banco de dados: {DB_PATH}")

# Conectar ao banco
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

try:
    # Verificar se a coluna já existe
    cursor.execute("PRAGMA table_info(leituras_contador)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'producao_kg' in columns:
        print("✓ Coluna 'producao_kg' já existe na tabela")
    else:
        print("→ Adicionando coluna 'producao_kg'...")
        cursor.execute("""
            ALTER TABLE leituras_contador 
            ADD COLUMN producao_kg NUMERIC(12, 3)
        """)
        conn.commit()
        print("✓ Coluna adicionada com sucesso")
    
    # Calcular producao_kg para registros existentes
    print("\n→ Calculando producao_kg para registros existentes...")
    
    cursor.execute("""
        UPDATE leituras_contador
        SET producao_kg = (producao_metros * largura * gramatura / 1000.0)
        WHERE producao_metros IS NOT NULL
          AND largura IS NOT NULL
          AND gramatura IS NOT NULL
          AND (producao_kg IS NULL OR producao_kg = 0)
    """)
    
    rows_updated = cursor.rowcount
    conn.commit()
    
    print(f"✓ {rows_updated} registros atualizados com sucesso!")
    
    # Estatísticas
    cursor.execute("SELECT COUNT(*) FROM leituras_contador")
    total_leituras = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM leituras_contador WHERE producao_kg IS NOT NULL")
    leituras_com_kg = cursor.fetchone()[0]
    
    print("\n" + "="*60)
    print("ESTATÍSTICAS")
    print("="*60)
    print(f"Total de leituras no banco: {total_leituras}")
    print(f"Leituras com producao_kg: {leituras_com_kg}")
    print(f"Leituras sem producao_kg: {total_leituras - leituras_com_kg}")
    print("="*60 + "\n")
    
    # Mostrar alguns exemplos
    print("Exemplos de registros com producao_kg:")
    cursor.execute("""
        SELECT id, maquina_id, data_leitura, producao_metros, 
               largura, gramatura, producao_kg
        FROM leituras_contador
        WHERE producao_kg IS NOT NULL
        LIMIT 5
    """)
    
    for row in cursor.fetchall():
        print(f"  ID: {row[0]}, Máquina: {row[1]}, Data: {row[2]}, "
              f"Metros: {row[3]}, KG: {row[6]}")
    
    print("\n✓ Migração concluída com sucesso!\n")
    
except Exception as e:
    print(f"\n✗ Erro durante a migração: {str(e)}")
    conn.rollback()
    raise
finally:
    conn.close()
