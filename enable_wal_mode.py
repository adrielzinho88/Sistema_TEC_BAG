#!/usr/bin/env python3
"""
Script para ativar o modo WAL (Write-Ahead Logging) no SQLite
Melhora concorrência e desempenho em operações de escrita

Executar: python scripts/enable_wal_mode.py
"""

import sys
import os
import sqlite3
from pathlib import Path

# Caminho do banco SQLite
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / 'app' / 'database' / 'TEC_BAG.db'

def enable_wal_mode():
    """Ativa o modo WAL no banco SQLite"""
    
    print("\n" + "=" * 70)
    print("ATIVANDO MODO WAL (Write-Ahead Logging)")
    print("=" * 70 + "\n")
    
    if not DB_PATH.exists():
        print(f"  Banco de dados não encontrado: {DB_PATH}")
        print("   O modo WAL será ativado quando o banco for criado.\n")
        return True
    
    try:
        print(f" Banco: {DB_PATH}\n")
        
        # Conectar ao banco
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        
        # Verificar modo atual
        cursor.execute("PRAGMA journal_mode")
        current_mode = cursor.fetchone()[0]
        print(f" Modo atual: {current_mode}")
        
        if current_mode.upper() == 'WAL':
            print(" Modo WAL já está ativado!\n")
            conn.close()
            return True
        
        # Ativar WAL
        print("\n Ativando modo WAL...")
        cursor.execute("PRAGMA journal_mode=WAL")
        new_mode = cursor.fetchone()[0]
        print(f" Novo modo: {new_mode}")
        
        # Configurações adicionais para otimizar WAL
        print("\n Aplicando otimizações...")
        
        # Sincronização NORMAL é melhor que FULL para WAL
        cursor.execute("PRAGMA synchronous=NORMAL")
        print("    Sincronização: NORMAL")
        
        # Cache maior para melhor desempenho
        cursor.execute("PRAGMA cache_size=10000")
        print("    Cache size: 10000 páginas")
        
        # Timeout para evitar travamentos
        cursor.execute("PRAGMA busy_timeout=600")
        print("    Busy timeout: 600ms")
        
        # Validar integridade
        cursor.execute("PRAGMA integrity_check")
        integrity = cursor.fetchone()[0]
        
        if integrity == 'ok':
            print("    Integridade do banco: OK")
        else:
            print(f"  Problema na integridade: {integrity}")
        
        conn.commit()
        conn.close()
        
        print("\n Modo WAL ativado com sucesso!")
        print("\n Benefícios:")
        print("   - Melhor concorrência (leitura durante escrita)")
        print("   - Melhor desempenho em escrita")
        print("   - Checkpoint automático periodicamente\n")
        
        return True
        
    except Exception as e:
        print(f"\n Erro ao ativar WAL: {e}\n")
        return False

if __name__ == '__main__':
    success = enable_wal_mode()
    sys.exit(0 if success else 1)
