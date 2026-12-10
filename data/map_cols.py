# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")

def find(pat, start=0):
    for i in range(start, len(lines)):
        if pat in lines[i]:
            return i
    return -1

ac_start = find("名额分配招生计划分配情况表（1）AC类")
d_start = find("名额分配招生计划分配情况表（2）D类")
i = ac_start
raw = []
while i < len(lines) and not re.fullmatch(r"\d+", lines[i].strip()):
    t = lines[i].strip()
    if t and not t.startswith("=====") and t != "21":
        raw.append(t)
    i += 1
raw[0] = re.sub(r".*AC类", "", raw[0])
raw = raw[1:]  # drop 县区名称
# merge wrapped header lines: a column header ends with '）' or '）' variants
cols = []
for t in raw:
    if cols and not cols[-1].endswith("）") and not cols[-1].endswith(")"):
        cols[-1] = cols[-1] + t
    else:
        cols.append(t)
print("cols", len(cols))

rows = []
cur = None
while i < d_start:
    t = lines[i].strip()
    if re.fullmatch(r"\d+", t):
        if cur is not None:
            cur[1].append(int(t))
    elif t and not t.startswith("====="):
        if cur is not None:
            rows.append(cur)
        cur = [t, []]
    i += 1
if cur: rows.append(cur)

good = [r for r in rows if len(r[1]) == len(cols)]
print("rows total", len(rows), "aligned", len(good))

# column sums
sums = [sum(r[1][k] for r in good) for k in range(len(cols))]
for k in range(len(cols)):
    print(k, cols[k], sums[k])
