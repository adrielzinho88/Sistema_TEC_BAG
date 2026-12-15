"""
Migração: move arquivos de manuais do banco (bytea) para o disco.

Execute ANTES de reiniciar o app com o novo código:
    python scripts/migrate_manuais_para_disco.py

O que faz:
  1. Cria a pasta uploads/manuais/
  2. Adiciona colunas arquivo_caminho e qr_caminho na tabela
  3. Para cada linha, grava o blob em disco e preenche as colunas
  4. Dropa as colunas arquivo_dados e qr_imagem
"""

import os
import sys
from pathlib import Path

# Garantir que o projeto está no path
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('FLASK_ENV', 'production')

from dotenv import load_dotenv
load_dotenv(BASE_DIR / '.env')

import psycopg2
from urllib.parse import urlparse

DATABASE_URL = os.environ.get('DATABASE_URL', '')
if not DATABASE_URL:
    print("ERRO: DATABASE_URL não definida.")
    sys.exit(1)

if DATABASE_URL.startswith('jdbc:'):
    DATABASE_URL = DATABASE_URL[len('jdbc:'):]
DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

UPLOAD_DIR = BASE_DIR / 'uploads' / 'manuais'
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
print(f"Pasta de uploads: {UPLOAD_DIR}")

conn = psycopg2.connect(DATABASE_URL)
conn.autocommit = False
cur = conn.cursor()

# ── 1. Adicionar colunas novas se não existirem ──────────────────────────────
print("Verificando colunas...")

cur.execute("""
    SELECT column_name
    FROM information_schema.columns
    WHERE table_name = 'manuais_manutencao'
""")
colunas = {row[0] for row in cur.fetchall()}

if 'arquivo_caminho' not in colunas:
    cur.execute("ALTER TABLE manuais_manutencao ADD COLUMN arquivo_caminho TEXT")
    print("  + coluna arquivo_caminho adicionada")

if 'qr_caminho' not in colunas:
    cur.execute("ALTER TABLE manuais_manutencao ADD COLUMN qr_caminho TEXT")
    print("  + coluna qr_caminho adicionada")

conn.commit()

# ── 2. Migrar blobs para disco ───────────────────────────────────────────────
tem_arquivo_dados = 'arquivo_dados' in colunas
tem_qr_imagem = 'qr_imagem' in colunas

if not tem_arquivo_dados and not tem_qr_imagem:
    print("Nenhum blob encontrado (arquivo_dados / qr_imagem ausentes). Nada a migrar.")
else:
    cols = ['id', 'arquivo_nome', 'arquivo_tipo']
    if tem_arquivo_dados:
        cols.append('arquivo_dados')
    if tem_qr_imagem:
        cols.append('qr_imagem')

    cur.execute(f"SELECT {', '.join(cols)} FROM manuais_manutencao WHERE arquivo_caminho IS NULL")
    rows = cur.fetchall()
    print(f"Migrando {len(rows)} manuais...")

    for row in rows:
        idx = 0
        manual_id = row[idx]; idx += 1
        arquivo_nome = row[idx]; idx += 1
        arquivo_tipo = row[idx]; idx += 1
        arquivo_dados = row[idx] if tem_arquivo_dados else None; idx += (1 if tem_arquivo_dados else 0)
        qr_imagem = row[idx] if tem_qr_imagem else None

        # Arquivo principal
        caminho_arquivo = None
        if arquivo_dados:
            ext = Path(arquivo_nome).suffix if arquivo_nome else '.bin'
            nome_disco = f"{manual_id}{ext}"
            caminho_arquivo = UPLOAD_DIR / nome_disco
            caminho_arquivo.write_bytes(bytes(arquivo_dados))

        # QR
        caminho_qr = None
        if qr_imagem:
            nome_qr = f"{manual_id}_qr.png"
            caminho_qr = UPLOAD_DIR / nome_qr
            caminho_qr.write_bytes(bytes(qr_imagem))

        cur.execute(
            "UPDATE manuais_manutencao SET arquivo_caminho = %s, qr_caminho = %s WHERE id = %s",
            (str(caminho_arquivo) if caminho_arquivo else None,
             str(caminho_qr) if caminho_qr else None,
             manual_id)
        )
        print(f"  ✓ {manual_id} — {arquivo_nome}")

    conn.commit()
    print("Migração de blobs concluída.")

# ── 3. Dropar colunas antigas ─────────────────────────────────────────────────
# Recarregar colunas atuais (podem ter sido adicionadas acima)
cur.execute("""
    SELECT column_name
    FROM information_schema.columns
    WHERE table_name = 'manuais_manutencao'
""")
colunas_atuais = {row[0] for row in cur.fetchall()}

for col in ('arquivo_dados', 'qr_imagem'):
    if col in colunas_atuais:
        cur.execute(f"ALTER TABLE manuais_manutencao DROP COLUMN {col}")
        print(f"  - coluna {col} removida do banco")

conn.commit()
cur.close()
conn.close()

print("\nMigração concluída com sucesso.")
print(f"Arquivos salvos em: {UPLOAD_DIR}")
print("Reinicie o app agora.")
