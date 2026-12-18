#!/usr/bin/env python
# -*- coding: utf-8 -*-

import openpyxl
import sys

# Configurar encoding para Windows
if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

file_path = r"a:\01. Controle de Manutenção\01. Manutenção Elétrica\i. Manutenção Preventiva 2025\RQ10.004 - Controle de Execução - Botoeiras e motores 2025.xlsx"

try:
    wb = openpyxl.load_workbook(file_path, data_only=False)
    print('ABAS DISPONIVEIS:', wb.sheetnames)
    print('\n' + '='*120)
    
    # Primeira aba
    ws = wb[wb.sheetnames[0]]
    print(f'\nPRIMEIRA ABA: "{wb.sheetnames[0]}"')
    print(f'Dimensoes: {ws.dimensions}')
    print(f'Linhas: {ws.max_row}, Colunas: {ws.max_column}')
    print('\nPRIMEIRAS 25 LINHAS:')
    
    for idx in range(1, min(26, ws.max_row + 1)):
        row_data = []
        for col in range(1, min(12, ws.max_column + 1)):
            cell = ws.cell(row=idx, column=col)
            value = cell.value
            if value is not None:
                val_str = str(value)[:25]
                row_data.append(f"C{col}:{val_str}")
        if row_data or idx <= 5:
            line_str = " | ".join(row_data[:10])
            print(f'L{idx:2d}: {line_str}')
    
except Exception as e:
    print(f'ERRO: {e}')
    import traceback
    traceback.print_exc()

