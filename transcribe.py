"""Transcribe Table S1 (supplementary file CAM4-15-e71822-s004.xlsx, sheet 'Sheet2') to CSV.

Needs openpyxl and the xlsx in sources/ (not committed; it is the paper's open-access
supplementary file, https://pmc-oa-opendata.s3.amazonaws.com/PMC13083603.1/...). Keeps every row
and the paper's own column names; the empty last column (Q) is dropped.
"""
import csv
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
src = HERE / 'sources' / 'CAM4-15-e71822-s004.xlsx'
ws = openpyxl.load_workbook(src, data_only=True)['Sheet2']
rows = [[c.value for c in r][:16] for r in ws.iter_rows(min_row=2, max_row=63)]
with open(HERE / 'table_S1.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sheet_row'] + rows[0])
    for i, r in enumerate(rows[1:], start=3):
        w.writerow([i] + r)
print('wrote', len(rows) - 1, 'rows')
