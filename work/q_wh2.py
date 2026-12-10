# -*- coding: utf-8 -*-
import re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
def idx_all(pat): return [i for i, l in enumerate(lines) if pat in l]
NUM = re.compile(r"^\d+$")
AC_START = idx_all("分配情况表（1）AC类")[0]
D_START = idx_all("分配情况表（2）D类")[0]
ACD_START = idx_all("分配情况表（3）ACD类")[0]

def build(t_start, t_end):
    i = t_start + 1
    header = []
    while i < t_end and not NUM.match(lines[i].strip()):
        t = lines[i].strip()
        if t and not t.startswith("====="):
            header.append(t)
        i += 1
    header = header[:-1]  # last entry is actually the first junior-high school name
    # merge wrapped header entries: a line starting with '（' continues previous
    merged = []
    for h in header:
        if h.startswith("（") and merged:
            merged[-1] += h
        else:
            merged.append(h)
    # rows
    rows = []
    cur = None
    while i < t_end:
        t = lines[i].strip()
        if NUM.match(t):
            if cur is not None:
                cur[1].append(int(t))
        elif t and not t.startswith("====="):
            if cur is not None:
                rows.append(cur)
            cur = [t, []]
        i += 1
    if cur: rows.append(cur)
    return merged, rows

for label, s, e in (("AC", AC_START, D_START), ("D", D_START, ACD_START)):
    h, rows = build(s, e)
    print(f"=== {label} === cols={len(h)} rows={len(rows)} len_dist={Counter(len(r[1]) for r in rows).most_common(4)}")
    good = [r for r in rows if len(r[1]) == len(h)]
    print("  usable rows:", len(good))
    wh = [r for r in rows if "文华" in r[0] and "南山外国语" in r[0]]
    for name, nums in wh:
        print("  school:", name, "n=", len(nums), "sum=", sum(nums))
        for t in ("红岭中学", "新安中学（集团）高中部", "深圳中学（", "深圳实验学校（高中部）", "深圳外国语学校（", "深圳市高级中学中心校区"):
            hits = [(k, x) for k, x in enumerate(h) if x.startswith(t)]
            print("   ", t, hits, [nums[k] for k, _ in hits])
    # column sum validation
    tot = [sum(r[1][k] for r in good) for k in range(len(h))]
    for t in ("红岭中学（一）", "新安中学（集团）高中部（一）", "红岭中学（二）", "新安中学（集团）高中部（二）"):
        if t in h:
            print("  colsum", t, tot[h.index(t)])
    # 南山区共享 row
    for name, nums in rows:
        if "共享" in name and "南山" in name:
            print("  SHARED:", name, len(nums), {t: nums[h.index(t)] for t in h if t in ("红岭中学（一）", "新安中学（集团）高中部（一）")} if len(nums) == len(h) else "len mismatch")
