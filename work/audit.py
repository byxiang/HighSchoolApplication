# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = {int(parts[k]): parts[k+2] for k in range(1, len(parts), 3)}

HDR = re.compile(r"（[一二三四]）$")
def parse(body, kind):
    lines = [l.strip() for l in body.split("\n")]
    ti = next((i for i, l in enumerate(lines) if re.search(r"分配情况表（\d）" + kind + r"类", l)), None)
    if ti is None: return None
    i = ti + 1
    cols = []
    while i < len(lines):
        t = lines[i]
        if not t: i += 1; continue
        if HDR.search(t): cols.append(t); i += 1; continue
        if not re.search(r"[）)]$", t) and i+1 < len(lines) and lines[i+1].startswith("（"):
            cols.append(t + lines[i+1]); i += 2; continue
        break
    rows, cur = [], None
    nums_total = 0
    while i < len(lines):
        t = lines[i]
        if re.fullmatch(r"\d+", t):
            nums_total += 1
            if cur is not None: cur[1].append(int(t))
        elif t:
            if cur is not None: rows.append(cur)
            cur = [t, []]
        i += 1
    if cur: rows.append(cur)
    return cols, rows, nums_total

for kind in ("AC", "D"):
    print("====", kind)
    grand = 0
    for n in range(22, 35):
        if n not in pages: continue
        r = parse(pages[n], kind)
        if not r: continue
        cols, rows, ntot = r
        print(f"page {n}: cols={len(cols)} rows={len(rows)} numbers={ntot} expect={len(cols)*len(rows)}")
        grand += ntot
    print("total numbers", grand)
