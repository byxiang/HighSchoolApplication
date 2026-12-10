# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")

def parse_table(title_pat, stop_pat):
    start = None
    for i, l in enumerate(lines):
        if title_pat in l:
            start = i; break
    stop = len(lines)
    if stop_pat:
        for i in range(start+1, len(lines)):
            if stop_pat in lines[i]:
                stop = i; break
    i = start
    raw = []
    while i < stop and not re.fullmatch(r"\d+", lines[i].strip()):
        t = lines[i].strip()
        if t and not t.startswith("====="):
            raw.append(t)
        i += 1
    raw[0] = re.sub(r".*类", "", raw[0])
    raw = [t for t in raw if t and "县区名称" not in t or True]
    # drop leading 县区名称 fragment
    raw = raw[1:]
    cols = []
    k = 0
    while k < len(raw):
        t = raw[k]
        if re.fullmatch(r"\d+", t):
            break
        if t.endswith("）"):
            cols.append(t); k += 1; continue
        if k + 1 < len(raw) and raw[k+1].startswith("（"):
            cols.append(t + raw[k+1]); k += 2; continue
        break
    i = i - (len(raw) - k)
    rows = []
    cur = None
    while i < stop:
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
    return cols, rows

for label, tp, sp in [("AC类", "分配情况表（1）AC类", "分配情况表（2）D类"),
                      ("D类", "分配情况表（2）D类", "===== PAGE 99")]:
    cols, rows = parse_table(tp, sp)
    good = [r for r in rows if len(r[1]) == len(cols)]
    print(label, "cols", len(cols), "rows", len(rows), "aligned", len(good))
    sums = [sum(r[1][k] for r in good) for k in range(len(cols))]
    print("  col sums first5", sums[:5], "红岭", sums[cols.index("红岭中学（二）" if label=="D类" else "红岭中学（一）")] if any("红岭中学" in c for c in cols) else None)
    for name, nums in rows:
        if "南山实验教育集团南海中学" in name:
            print("  ROW", name, "n", len(nums), "sum", sum(nums))
            for c, v in zip(cols, nums):
                if v:
                    print("     ", c, v)
