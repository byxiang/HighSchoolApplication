# -*- coding: utf-8 -*-
import re, sys, json
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")

def idx_all(pat):
    return [i for i, l in enumerate(lines) if pat in l]

print("AC head idx:", idx_all("分配情况表（1）AC类"))
print("D  head idx:", idx_all("分配情况表（2）D类"))
print("ACD head idx:", idx_all("分配情况表（3）ACD类"))

AC_START = idx_all("分配情况表（1）AC类")[0]
D_START = idx_all("分配情况表（2）D类")[0]
NUM = re.compile(r"^\d+$")

def parse(t_start, t_end):
    # header
    i = t_start + 1
    header = []
    while i < t_end and not NUM.match(lines[i].strip()):
        t = lines[i].strip()
        if t and not t.startswith("====="):
            header.append(t)
        i += 1
    # rows
    rows = []
    cur = None
    skipped = 0
    while i < t_end:
        t = lines[i].strip()
        if NUM.match(t):
            if cur is None:
                skipped += 1
            else:
                cur[1].append(int(t))
        elif t and not t.startswith("====="):
            if cur is not None:
                rows.append(cur)
            cur = [t, []]
        i += 1
    if cur:
        rows.append(cur)
    print("  header cols:", len(header), "rows:", len(rows), "len dist:",
          Counter(len(r[1]) for r in rows).most_common(5), "orphan nums:", skipped)
    return header, rows

print("\n=== AC table ===")
h_ac, r_ac = parse(AC_START, D_START)
print("  header first3:", h_ac[:3], "last3:", h_ac[-3:])

targets = ["红岭中学（一）", "新安中学（集团）高中部（一）"]
for t in targets:
    print(f"  col index of {t}:", h_ac.index(t) if t in h_ac else "NOT FOUND")

print("\n=== D table ===")
h_d, r_d = parse(D_START, idx_all("分配情况表（3）ACD类")[0])
print("  header first3:", h_d[:3])

print("\n=== rows matching 文华 ===")
for label, h, rows in (("AC", h_ac, r_ac), ("D", h_d, r_d)):
    for name, nums in rows:
        if "文华" in name:
            print(f"[{label}] {name}  n_nums={len(nums)}  sum={sum(nums)}")
            for t in targets:
                if t in h:
                    k = h.index(t)
                    print(f"    {t} -> {nums[k] if k < len(nums) else 'NA'}")
