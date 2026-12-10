# -*- coding: utf-8 -*-
import re, sys, json
from lxml import html
sys.stdout.reconfigure(encoding="utf-8")

doc = html.parse(r"C:\Cassie\HighSchoolExam\work\yixin.html")
rows = []
for tr in doc.xpath("//tr"):
    cells = [" ".join(td.itertext()).strip() for td in tr.xpath("./td|./th")]
    if len(cells) >= 2 and re.fullmatch(r"\d+", cells[1]):
        rows.append((cells[0].replace("\u00a0", " ").strip(), int(cells[1])))
print("parsed rows", len(rows), "sum", sum(v for _, v in rows))
print(rows[:5])
print(rows[-3:])

alloc = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))
cols = alloc["AC"]["cols"]
idx = {c: i for i, c in enumerate(cols)}
yi = idx["深圳益新中学（一）"]
print("益新 col index", yi, "colsum", sum(r[1][yi] for r in alloc["AC"]["rows"] if len(r[1]) == len(cols)))
mine = {n: nums[yi] for n, nums in alloc["AC"]["rows"] if len(nums) == len(cols)}

def norm(s):
    return re.sub(r"[\s（）()、．.]", "", s)

mm = {norm(k): v for k, v in mine.items()}
ok = diff = miss = 0
diffs = []
for name, v in rows:
    k = norm(name)
    if k in mm:
        if mm[k] == v: ok += 1
        else:
            diff += 1; diffs.append((name, v, mm[k]))
    else:
        miss += 1; diffs.append((name, v, None))
print("match", ok, "diff", diff, "missing", miss)
for d in diffs[:15]: print("   ", d)
json.dump(rows, open(r"C:\Cassie\HighSchoolExam\work\yixin_rows.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
