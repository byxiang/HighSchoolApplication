# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
a = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))
cols = a["AC"]["cols"]
row = [n for n in a["AC"]["rows"] if n[0] == "宝安中学（集团）初中部"][0][1]
print("len", len(row), "sum", sum(row))
for c, v in zip(cols, row):
    if v:
        print(f"{c}\t{v}")
print("zeros:", sum(1 for v in row if v == 0))
