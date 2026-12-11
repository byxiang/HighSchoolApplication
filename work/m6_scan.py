# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding='utf-8')
import openpyxl

wb = openpyxl.load_workbook(r'C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx', read_only=True, data_only=True)
ws = wb['量化A级']
rows = []
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i < 3:
        continue
    if not row or not row[1]:
        continue
    name = str(row[1]).strip()
    if '食堂' in name or '餐厅' in name or '餐饮' in name:
        rows.append((row[0], name, row[2], row[3], row[4], row[5]))
print('TOTAL canteen rows:', len(rows))

pats = ['文博', '福海', '北大附', '光明', '致理', '第七高级', '至臻', '致远', '明理', '卓越', '石岩', '龙科', '科技高中', '龙岗区科技']
for p in pats:
    print('\n=== PAT', p)
    for r in rows:
        if p in r[1]:
            print(r)
