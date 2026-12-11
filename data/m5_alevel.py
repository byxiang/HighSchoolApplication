# -*- coding: utf-8 -*-
import openpyxl, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

path = r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx"
wb = openpyxl.load_workbook(path, data_only=True)
for ws in wb.worksheets:
    print("SHEET:", ws.title, ws.max_row, ws.max_column)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
print("HDR:", rows[0])
print("NROWS:", len(rows))

frags = {
 "深技大附中": ["技术大学附属"],
 "罗湖高级": ["罗湖高级"],
 "燕川中学": ["燕川"],
 "高级有为": ["有为"],
 "深外弘知": ["弘知"],
 "三高": ["第三高级"],
 "西浦高中": ["西浦"],
 "平冈中学": ["平冈"],
 "二高宝安": ["第二高级"],
 "红岭大鹏": ["红岭"],
 "龙华外国语": ["龙华外国语"],
 "西乡中学": ["西乡"],
}

units = {}
for r in rows[1:]:
    name = r[1]
    if name is None:
        continue
    units.setdefault(str(name), []).append(r)

print("\n=== distinct units matching fragments ===")
for k, fl in frags.items():
    print("-----", k)
    for u in units:
        if any(f in u for f in fl):
            print("   UNIT:", u)
