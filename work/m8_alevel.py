# -*- coding: utf-8 -*-
import openpyxl, json, sys, io
sys.stdout.reconfigure(encoding='utf-8')

wb = openpyxl.load_workbook(r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx", data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
hdr = rows[0]
print("SHEETS:", wb.sheetnames, "HDR:", hdr, "N:", len(rows))

def s(r):
    return " | ".join("" if c is None else str(c).strip() for c in r)

with open(r"C:\Cassie\HighSchoolExam\work\m8_alevel_all.txt", "w", encoding="utf-8") as f:
    for i, r in enumerate(rows):
        f.write("%d\t%s\n" % (i, s(r)))

# canteen rows
cant = [r for r in rows[1:] if r and any(c and ("食堂" in str(c) or "餐厅" in str(c)) for c in r)]
print("CANTEEN ROWS:", len(cant))

frags = {
 "盐港中学": ["盐港"],
 "二实明远": ["明远"],
 "平湖外国语": ["平湖外国语", "平湖外国语学校"],
 "实验崇文": ["崇文"],
 "龙岗二高": ["龙岗区第二高级", "龙岗第二高级", "龙岗二高", "布吉高级"],
 "艺术高中": ["艺术高中", "美术学校", "艺术学校"],
 "二高深汕": ["深汕", "第二高级中学深汕"],
 "深中科技": ["深中科技", "深圳中学科技"],
 "深中实验": ["深中实验", "深圳中学实验"],
 "曙光中学": ["曙光"],
 "美术学校": ["美术学校", "美术"],
 "布吉中学": ["布吉"],
 "深中数理": ["深中数理", "数理"],
 "创新高级": ["创新高级", "创新"],
 "行知职校": ["行知"],
 "三高留学班": ["第三高级中学", "三高"],
}
out = {}
for k, fl in frags.items():
    hits = [r for r in cant if any(f in (" ".join(str(c) for c in r if c is not None)) for f in fl)]
    out[k] = hits
    print("=====", k, len(hits))
    for r in hits[:25]:
        print("   ", s(r))

with open(r"C:\Cassie\HighSchoolExam\work\m8_alevel_hits.json", "w", encoding="utf-8") as f:
    json.dump({k: [[("" if c is None else str(c)) for c in r] for r in v] for k, v in out.items()}, f, ensure_ascii=False, indent=1)
