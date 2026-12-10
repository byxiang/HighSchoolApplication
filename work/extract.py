# -*- coding: utf-8 -*-
import json, sys, re
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))

targets = {
    "深圳中学（一）": None,
    "深圳实验学校（高中部）（一）": None,
    "深圳外国语学校（一）": None,
    "深圳市高级中学中心校区（一）": None,
    "红岭中学（一）": None,
    "宝安中学（集团）高中部（一）": None,
    "新安中学（集团）高中部（一）": None,
}

for kind in ("AC", "D"):
    cols = d[kind]["cols"]
    idx = {c: i for i, c in enumerate(cols)}
    print("=== ", kind, "===")
    # locate target row
    hits = [(n, nums) for n, nums in d[kind]["rows"] if n.replace(" ", "") in ("宝安中学（集团）初中部", "宝安中学(集团)初中部")]
    print("row hits:", [(h[0], len(h[1]), sum(h[1])) for h in hits])
    for name, nums in hits:
        print(" sum =", sum(nums), "len =", len(nums))
        for t in targets:
            if t in idx:
                print("   ", t, "->", nums[idx[t]] if idx[t] < len(nums) else "OOR")
    # column sums as sanity check
    good = [nums for n, nums in d[kind]["rows"] if len(nums) == len(cols)]
    print("aligned rows", len(good))
    for t in targets:
        if t in idx:
            print("   COLSUM", t, sum(r[idx[t]] for r in good), "colidx", idx[t])
