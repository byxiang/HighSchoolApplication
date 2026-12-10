# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
alloc = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))
for kind in ("AC", "D"):
    cols = alloc[kind]["cols"]
    rows = alloc[kind]["rows"]
    print("====", kind, "rows", len(rows))
    for name, nums in rows:
        if "共享" in name or "区" == name.strip():
            print(f"  {name!r} len={len(nums)} sum={sum(nums)} 深中={nums[0] if nums else None}")
