# -*- coding: utf-8 -*-
import re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]
s = idx_all("分配情况表（1）AC类")[0]
e = idx_all("分配情况表（2）D类")[0]

# header school names (96) from 附件2 parse: reuse simple approach
names = []
for i in range(s, e):
    t = L[i].strip()
    if not t or NUM.match(t) or t.startswith("====="):
        continue
    names.append((i, t))
print("total non-numeric lines in AC region:", len(names))
c = Counter(t for _, t in names)
dups = [(k, v) for k, v in c.items() if v > 1]
print("distinct:", len(c), " duplicated labels:", len(dups))
print("top dups:", sorted(dups, key=lambda x: -x[1])[:8])

# window dump
print("\n--- window 8320..8420 ---")
for i in range(8319, 8420):
    print(i + 1, "|", L[i])
