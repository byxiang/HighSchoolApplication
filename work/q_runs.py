# -*- coding: utf-8 -*-
import re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]
s = idx_all("分配情况表（1）AC类")[0]
e = idx_all("分配情况表（2）D类")[0]
runs = []
i = s
while i < e:
    if NUM.match(L[i].strip()):
        j = i
        while j < e and NUM.match(L[j].strip()): j += 1
        runs.append((i, j - i))
        i = j
    else:
        i += 1
print("numeric runs:", len(runs))
print("len dist:", Counter(n for _, n in runs).most_common(12))
print("total nums:", sum(n for _, n in runs))
# runs not multiple of 96
odd = [(p, n) for p, n in runs if n % 96 != 0]
print("runs not multiple of 96:", len(odd))
for p, n in odd[:25]:
    print("  at line", p + 1, "len", n)
