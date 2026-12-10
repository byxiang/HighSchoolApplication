# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))
cols = d["AC"]["cols"]
for i, c in enumerate(cols):
    print(i, c)
print("ncols", len(cols), "nrows", len(d["AC"]["rows"]))
lens = {}
for name, nums in d["AC"]["rows"]:
    lens[len(nums)] = lens.get(len(nums), 0) + 1
print("len dist", lens)
