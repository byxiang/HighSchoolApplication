# -*- coding: utf-8 -*-
import re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")

def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]

# ---- 附件2 AC 计划表 ----
a2 = idx_all("名额分配计划（人）")[0]
i = a2 + 1
plans = []  # (seq, name, plan, ctrl)
while i < len(L):
    t = L[i].strip()
    if re.match(r"^名额分配和录取|^（2）|D类", t) and len(plans) > 50:
        break
    if NUM.match(t) and int(t) == len(plans) + 1:
        seq = int(t)
        name = L[i + 1].strip()
        plan = int(L[i + 2].strip())
        ctrl = int(L[i + 3].strip())
        plans.append((seq, name, plan, ctrl))
        i += 4
        continue
    i += 1
print("附件2 AC entries:", len(plans))
print("  first:", plans[:2])
print("  红岭:", [p for p in plans if "红岭" in p[1]])
print("  新安:", [p for p in plans if "新安" in p[1]])

# ---- 附件3 AC 表 ----
def build(t_start, t_end):
    i = t_start + 1
    header = []
    while i < t_end and not NUM.match(L[i].strip()):
        t = L[i].strip()
        if t and not t.startswith("====="):
            header.append(t)
        i += 1
    header = header[:-1]
    merged = []
    for h in header:
        if h.startswith("（") and merged:
            merged[-1] += h
        else:
            merged.append(h)
    rows, cur = [], None
    while i < t_end:
        t = L[i].strip()
        if NUM.match(t):
            if cur is not None: cur[1].append(int(t))
        elif t and not t.startswith("====="):
            if cur is not None: rows.append(cur)
            cur = [t, []]
        i += 1
    if cur: rows.append(cur)
    return merged, rows

h, rows = build(idx_all("分配情况表（1）AC类")[0], idx_all("分配情况表（2）D类")[0])
print("附件3 AC cols:", len(h), "rows:", len(rows))
good = [r for r in rows if len(r[1]) == len(h)]
print("usable:", len(good))
tot = [sum(r[1][k] for r in good) for k in range(len(h))]
print("grand total cells:", sum(tot), " sum(附件2 plans):", sum(p[2] for p in plans))
print("max colsum:", max(tot), "at", h[tot.index(max(tot))])
print("\ncol idx name colsum 附件2plan")
for k in range(len(h)):
    p = plans[k][2] if k < len(plans) else None
    flag = "" if p == tot[k] else "  <<<"
    print(k, h[k], tot[k], p, flag)
