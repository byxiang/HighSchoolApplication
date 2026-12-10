# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]

# 附件2 AC order
a2 = idx_all("名额分配计划（人）")[0]
plans, i = [], a2 + 1
while i < len(L) and len(plans) < 96:
    t = L[i].strip()
    if NUM.match(t) and int(t) == len(plans) + 1:
        plans.append(L[i + 1].strip())
        i += 4
        continue
    i += 1

# header of 附件3 AC (first page)
s = idx_all("分配情况表（1）AC类")[0]
i = s + 1
raw = []
while not NUM.match(L[i].strip()):
    t = L[i].strip()
    if t and not t.startswith("====="):
        raw.append(t)
    i += 1
raw = raw[:-1]  # drop first junior-high name
merged = []
for h in raw:
    if h.startswith("（") and merged:
        merged[-1] += h
    else:
        merged.append(h)
print("raw header lines:", len(raw), "-> merged:", len(merged), "| 附件2 count:", len(plans))
same = all(a == b for a, b in zip(merged, plans))
print("header identical to 附件2 order:", same, "| equal length:", len(merged) == len(plans))
for k, (m, p) in enumerate(zip(merged, plans)):
    if m != p:
        print("  DIFF at", k, repr(m), repr(p))
print("idx45:", merged[45], "| idx63:", merged[63])
