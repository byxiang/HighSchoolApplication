# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = {int(parts[k]): parts[k+2] for k in range(1, len(parts), 3)}
lines = [l.strip() for l in pages[20].split("\n") if l.strip()]
recs, i = [], 0
while i + 3 < len(lines):
    if re.fullmatch(r"\d+", lines[i]) and not re.fullmatch(r"\d+", lines[i+1]):
        recs.append((int(lines[i]), lines[i+1], lines[i+2], lines[i+3]))
        i += 4
    else:
        i += 1
# split into blocks where 序号 resets to 1
blocks, cur = [], []
for r in recs:
    if r[0] == 1 and cur:
        blocks.append(cur); cur = []
    cur.append(r)
if cur: blocks.append(cur)
print([(len(b), b[0][1], b[0][2]) for b in blocks])
for b in blocks:
    print(len(b), "sum", sum(int(x[2]) for x in b), "first", b[0][1][:20], "last", b[-1][1][:20])
json.dump({str(k): b for k, b in enumerate(blocks)}, open(r"C:\Cassie\HighSchoolExam\work\annex2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
