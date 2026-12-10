# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))

for kind in ("AC", "D"):
    cols = d[kind]["cols"]
    good = [nums for n, nums in d[kind]["rows"] if len(nums) == len(cols)]
    print("====", kind, "aligned rows", len(good))
    for i, c in enumerate(cols):
        if any(k in c for k in ["深圳中学（", "深圳实验学校（高中部", "深圳外国语学校（", "高级中学中心校区", "红岭中学（", "宝安中学（集团）高中部", "新安中学（集团）高中部"]):
            tot = sum(r[i] for r in good)
            print(f"  {i:2d} {c}  colsum={tot}")
