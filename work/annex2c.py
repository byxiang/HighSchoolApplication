# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = {int(parts[k]): parts[k+2] for k in range(1, len(parts), 3)}
lines = [l.strip() for l in pages[20].split("\n") if l.strip()]
recs, i = [], 0
while i + 3 < len(lines):
    if re.fullmatch(r"\d+", lines[i]) and not re.fullmatch(r"\d+", lines[i+1]) and re.fullmatch(r"\d+", lines[i+2]):
        recs.append((int(lines[i]), lines[i+1], int(lines[i+2]), lines[i+3]))
        i += 4
    else:
        i += 1
blocks, cur = [], []
for r in recs:
    if r[0] == 1 and cur:
        blocks.append(cur); cur = []
    cur.append(r)
if cur: blocks.append(cur)
ac = [r for r in blocks[1] if r[1].endswith("（一）")]
d = [r for r in blocks[2] if r[1].endswith("（二）")]
print("AC n", len(ac), "sum", sum(r[2] for r in ac))
print("D  n", len(d), "sum", sum(r[2] for r in d))

alloc = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))
colsA = alloc["AC"]["cols"]
colsD = alloc["D"]["cols"]
rowsA = [n for n in alloc["AC"]["rows"] if len(n[1]) == len(colsA)]
rowsD = [n for n in alloc["D"]["rows"] if len(n[1]) == len(colsD)]
print("extracted AC total", sum(sum(r[1]) for r in rowsA))
print("extracted D  total", sum(sum(r[1]) for r in rowsD))
comp = []
for k, (idx, name, plan, ctl) in enumerate(ac):
    col = colsA[k] if k < len(colsA) else "?"
    s = sum(r[1][k] for r in rowsA) if k < len(colsA) else -1
    comp.append((k, name, plan, s, s - plan, col == name))
print("first 8:", comp[:8])
bad = [x for x in comp if x[4] != 0]
print("mismatch count", len(bad), "of", len(comp))
print(bad[:12])
