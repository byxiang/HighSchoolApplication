# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]

# 附件2 D 表
starts = idx_all("名额分配计划（人）")
print("附件2 表头出现次数:", len(starts), starts)
s0 = starts[1]
plansD, i = [], s0 + 1
while i < len(L) and len(plansD) < 200:
    t = L[i].strip()
    if NUM.match(t) and int(t) == len(plansD) + 1:
        plansD.append(L[i + 1].strip())
        i += 4
        continue
    if len(plansD) > 50 and not NUM.match(t) and "名额分配" not in t:
        break
    i += 1
print("附件2 D count:", len(plansD), "first:", plansD[:2], "last:", plansD[-2:])

# D 表头
s = idx_all("分配情况表（2）D类")[0]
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
print("D header merged:", len(merged))
print("equal to 附件2 D:", merged == plansD)
for k in range(max(len(merged), len(plansD))):
    a = merged[k] if k < len(merged) else "<none>"
    b = plansD[k] if k < len(plansD) else "<none>"
    if a != b:
        print("  diff at", k, a, "|", b)
