# -*- coding: utf-8 -*-
import openpyxl, json

SRC = r"C:\Onedrive\轩轩\海湾中学\中考相关\中考志愿\中考录取分数线_2022-2025已补全.xlsx"
wb = openpyxl.load_workbook(SRC, data_only=True)
ws = wb["Sheet1"]

rows = []
for r in range(3, ws.max_row + 1):
    name = ws.cell(row=r, column=1).value
    if not name or not str(name).strip():
        continue
    def n(c):
        v = ws.cell(row=r, column=c).value
        if v is None or v == "" or v == "—":
            return None
        try:
            return int(float(v))
        except Exception:
            return None
    rows.append(dict(name=str(name).strip(), rank=n(2),
                     l26=n(3), w26=n(4), l25=n(5), w25=n(6),
                     l24=n(7), l23=n(8), l22=n(9), seq=n(10)))

json.dump(rows, open("lines_2022_2026.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rows", len(rows))
print("with 26", sum(1 for x in rows if x["l26"]), "with walk26", sum(1 for x in rows if x["w26"]))
gaps = [x["l26"] - x["w26"] for x in rows if x["l26"] and x["w26"]]
gaps.sort()
print("走读价差 n=%d  min=%d  median=%d  max=%d" % (len(gaps), gaps[0], gaps[len(gaps)//2], gaps[-1]))
# 关键 12 校
for nm in ["深中", "深实验", "深外", "红岭中学", "宝安中学", "深大附中", "南外",
           "深二高", "深实验光明", "新安中学", "省实深圳", "西乡中学"]:
    hit = [x for x in rows if nm in x["name"] or x["name"] in nm]
    print(nm, "->", hit[:2])
