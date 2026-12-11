# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
import openpyxl

wb = openpyxl.load_workbook(r'C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx', read_only=True, data_only=True)
ws = wb['量化A级']
rows = []
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i < 3 or not row or not row[1]:
        continue
    rows.append((row[0], str(row[1]).strip(), row[2], row[3], row[4], row[5]))

targets = {
    '高级文博': ['文博'],
    '福海中学': ['福海中学', '福海学校'],
    '北大附深': ['北京大学附属', '北大附'],
    '光明高级': ['光明区高级中学', '光明新区高级中学'],
    '致理中学': ['致理'],
    '七高': ['第七高级中学', '第七高中'],
    '实验至臻': ['至臻'],
    '深外致远': ['致远'],
    '实验明理': ['明理'],
    '实验卓越': ['卓越高中', '实验卓越'],
    '石岩外国语': ['石岩外国语'],
    '龙科高': ['龙华科技实验', '科技实验高级中学'],
}
for k, pats in targets.items():
    print('\n===', k)
    hit = False
    for r in rows:
        for p in pats:
            if p in r[1]:
                print(r)
                hit = True
                break
    if not hit:
        print('  (no match)')
