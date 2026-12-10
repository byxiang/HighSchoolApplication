# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]

def header(t_start):
    i = t_start + 1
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
    if merged and not merged[-1].endswith("（一）") and not merged[-1].endswith("（二）"):
        merged = merged[:-1]  # drop trailing 区 label
    return merged

hac = header(idx_all("分配情况表（1）AC类")[0])
hd = header(idx_all("分配情况表（2）D类")[0])
print("AC cols:", len(hac), "D cols:", len(hd))

def rowof(name, lo, hi):
    out = []
    for j in range(lo, hi):
        if L[j].strip() == name:
            vals, m = [], j + 1
            while NUM.match(L[m].strip()):
                vals.append(int(L[m].strip())); m += 1
            out.append((j + 1, vals))
    return out

T = "深圳市南山外国语学校（集团）文华学校"
for label, h, lo, hi, suf in (("AC", hac, 8226, 49121, "（一）"), ("D", hd, 49122, 90600, "（二）")):
    rows = rowof(T, lo, hi)
    for line, vals in rows:
        print(f"[{label}] line {line} n={len(vals)} sum={sum(vals)}")
        assert len(vals) == len(h), (label, len(vals), len(h))
        for tgt in ("红岭中学", "新安中学（集团）高中部", "宝安中学（集团）高中部"):
            k = [x for x, nm in enumerate(h) if nm == tgt + suf][0]
            print(f"    {tgt}{suf}: idx{k} = {vals[k]}")

# 南山区共享 rows
for label, h, lo, hi, suf in (("AC", hac, 8226, 49121, "（一）"), ("D", hd, 49122, 90600, "（二）")):
    for j in range(lo, hi):
        if "南山区" in L[j] and "共享" in L[j]:
            vals, m = [], j + 1
            while NUM.match(L[m].strip()):
                vals.append(int(L[m].strip())); m += 1
            print(f"[{label}] 南山区共享 line {j+1} n={len(vals)} 红岭={vals[h.index('红岭中学'+suf)]} 新安={vals[h.index('新安中学（集团）高中部'+suf)]}")
