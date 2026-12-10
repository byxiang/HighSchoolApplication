# -*- coding: utf-8 -*-
"""Robust parse of 附件3 (AC / D / ACD) allocation tables from guide.txt."""
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")

txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = [(int(parts[k]), parts[k+2]) for k in range(1, len(parts), 3)]

HDR = re.compile(r"（[一二三四]）$")

def parse_page(body, kind):
    lines = [l.strip() for l in body.split("\n")]
    ti = None
    for i, l in enumerate(lines):
        if re.search(r"分配情况表（\d）" + kind + r"类", l):
            ti = i; break
    if ti is None:
        return None
    i = ti + 1
    cols = []
    while i < len(lines):
        t = lines[i]
        if not t:
            i += 1; continue
        if HDR.search(t):
            cols.append(t); i += 1; continue
        # wrapped header: this line is incomplete, continuation on next line
        if not re.search(r"[）)]$", t) and i + 1 < len(lines) and lines[i+1].startswith("（"):
            cols.append(t + lines[i+1]); i += 2; continue
        break
    rows, cur = [], None
    while i < len(lines):
        t = lines[i]
        if re.fullmatch(r"\d+", t):
            if cur is not None:
                cur[1].append(int(t))
        elif t:
            if cur is not None:
                rows.append(cur)
            cur = [t, []]
        i += 1
    if cur: rows.append(cur)
    return cols, rows

out = {}
for kind in ("AC", "D", "ACD"):
    pl = [(n, b) for n, b in pages if re.search(r"分配情况表（\d）" + kind + r"类", b[:200])]
    rows_all, cols_ref, stats = [], None, []
    for n, b in pl:
        r = parse_page(b, kind)
        if not r: continue
        cols, rows = r
        if cols_ref is None: cols_ref = cols
        same = (cols == cols_ref)
        aligned = [x for x in rows if len(x[1]) == len(cols)]
        stats.append((n, len(cols), len(rows), len(aligned), same,
                      [(x[0], len(x[1])) for x in rows if len(x[1]) != len(cols)][:4]))
        for name, nums in aligned:
            rows_all.append([name, nums])
    out[kind] = {"cols": cols_ref, "rows": rows_all}
    print(kind, "cols", len(cols_ref) if cols_ref else None)
    for s in stats: print("   ", s)

json.dump(out, open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("saved rows:", {k: len(v["rows"]) for k, v in out.items()})
