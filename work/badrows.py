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
    while i < len(lines):
        t = lines[i]
        if re.fullmatch(r"\d+", t):
            if cur is not None: cur[1].append(int(t))
        elif t:
            if cur is not None: rows.append(cur)
            cur = [t, []]
        i += 1
    if cur: rows.append(cur)
    return cols, rows

for n in (22, 27):
    cols, rows = parse(pages[n], "AC")
    print("### page", n)
    for name, nums in rows:
        if len(nums) != 96:
            print(f"  {name!r} -> {len(nums)} nums, sum={sum(nums)}")
