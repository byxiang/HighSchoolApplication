# -*- coding: utf-8 -*-
import re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]
s = idx_all("分配情况表（1）AC类")[0]
e = idx_all("分配情况表（2）D类")[0]

runs, i = [], s
while i < e:
    if NUM.match(L[i].strip()):
        j = i
        while j < e and NUM.match(L[j].strip()): j += 1
        runs.append((i, [int(L[k].strip()) for k in range(i, j)]))
        i = j
    else:
        i += 1

print("runs:", len(runs))
sums = [(p, sum(v), len(v)) for p, v in runs]
print("run-sum stats: min", min(x[1] for x in sums), "max", max(x[1] for x in sums),
      "mean", round(sum(x[1] for x in sums) / len(sums), 1), "total", sum(x[1] for x in sums))
print("len dist:", Counter(x[2] for x in sums))
for p, sm, n in sorted(sums, key=lambda x: -x[2])[:6]:
    print("  big run at line", p + 1, "len", n, "sum", sm)
for p, sm, n in sorted(sums, key=lambda x: -x[1])[:6]:
    print("  high sum at line", p + 1, "len", n, "sum", sm)
# name preceding each run
print("\nfirst 12 runs: prev label / len / sum")
for p, v in runs[:12]:
    print("  line", p, "prev:", L[p - 1].strip()[:40], "| len", len(v), "sum", sum(v))
