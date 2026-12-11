# -*- coding: utf-8 -*-
import openpyxl, json, io

wb = openpyxl.load_workbook(r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx", data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
hdr = rows[0]
data = []
for r in rows[1:]:
    if r[1] is None: continue
    data.append({"seq": r[0], "unit": str(r[1]), "cat": str(r[2] or ""), "addr": str(r[3] or ""), "qu": str(r[4] or ""), "t": str(r[5] or "")})

with io.open(r"C:\Cassie\HighSchoolExam\data\m4_all.txt","w",encoding="utf-8") as f:
    for i,d in enumerate(data):
        f.write("%s\t%s\t%s\t%s\t%s\t%s\n" % (d["seq"], d["unit"], d["cat"], d["addr"], d["qu"], d["t"]))

print("rows", len(data))
