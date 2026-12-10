# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = {int(parts[k]): parts[k+2] for k in range(1, len(parts), 3)}
b = pages[20]
lines = [l.strip() for l in b.split("\n") if l.strip()]
print("page20 lines", len(lines))
print(lines[:8])
# pairs: 序号, 名称, 计划, 控制线
recs = []
i = 0
while i + 3 < len(lines):
    if re.fullmatch(r"\d+", lines[i]) and not re.fullmatch(r"\d+", lines[i+1]):
        recs.append((int(lines[i]), lines[i+1], lines[i+2], lines[i+3]))
        i += 4
    else:
        i += 1
print("recs", len(recs))
print(recs[:5])
print(recs[-3:])
print("sum plan", sum(int(r[2]) for r in recs if r[2].isdigit()))
