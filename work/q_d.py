# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]
s = idx_all("分配情况表（2）D类")[0]
e = idx_all("分配情况表（3）ACD类")[0]

i = s + 1
raw = []
while not NUM.match(L[i].strip()):
    t = L[i].strip()
    if t and not t.startswith("====="):
        raw.append(t)
    i += 1
raw = raw[:-1]
merged = []
for h in raw:
    if h.startswith("（") and merged:
        merged[-1] += h
    else:
        merged.append(h)
print("D raw:", len(raw), "merged:", len(merged))
for t in ("红岭中学（二）", "新安中学（集团）高中部（二）"):
    print("  idx", merged.index(t) if t in merged else None, t)

# 文华 D row
k = [j for j, l in enumerate(L) if l.strip() == "深圳市南山外国语学校（集团）文华学校" and s < j < e]
print("文华 D row lines:", [x + 1 for x in k])
for j in k:
    vals = []
    m = j + 1
    while NUM.match(L[m].strip()):
        vals.append(int(L[m].strip()))
        m += 1
    print("  n=", len(vals), "sum=", sum(vals), "nonzero=", [(ix, v) for ix, v in enumerate(vals) if v])

# 南山区 rows in D table
print("\n南山区 labels in D table:")
for j in range(s, e):
    if "南山区" in L[j]:
        print("  line", j + 1, "|", L[j].strip()[:80])
