# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = {int(parts[k]): parts[k+2] for k in range(1, len(parts), 3)}
lines = [l.strip() for l in pages[20].split("\n") if l.strip()]

ac, dd = [], []
cur = None
for i, l in enumerate(lines):
    if l.endswith("（一）") and i + 2 < len(lines) and re.fullmatch(r"\d+", lines[i+1]) and re.fullmatch(r"\d+", lines[i+2]):
        ac.append((l, int(lines[i+1])))
    elif l.endswith("（二）") and i + 2 < len(lines) and re.fullmatch(r"\d+", lines[i+1]) and re.fullmatch(r"\d+", lines[i+2]):
        dd.append((l, int(lines[i+1])))
print("AC n", len(ac), "sum", sum(x[1] for x in ac))
print("D  n", len(dd), "sum", sum(x[1] for x in dd))

alloc = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))
colsA = alloc["AC"]["cols"]
rowsA = [n for n in alloc["AC"]["rows"] if len(n[1]) == len(colsA)]
colsD = alloc["D"]["cols"]
rowsD = [n for n in alloc["D"]["rows"] if len(n[1]) == len(colsD)]
print("extracted AC total", sum(sum(r[1]) for r in rowsA))
print("extracted D  total", sum(sum(r[1]) for r in rowsD))

mism = []
for k, (name, plan) in enumerate(ac):
    s = sum(r[1][k] for r in rowsA) if k < len(colsA) else -1
    if s != plan:
        mism.append((k, name, plan, s, s - plan))
print("AC mismatches", len(mism), "/", len(ac))
print(mism[:10])
print("AC name==col check:", sum(1 for k, (n, p) in enumerate(ac) if k < len(colsA) and colsA[k] == n), "of", min(len(ac), len(colsA)))
