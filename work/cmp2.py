# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
rows = json.load(open(r"C:\Cassie\HighSchoolExam\work\yixin_rows.json", encoding="utf-8"))
alloc = json.load(open(r"C:\Cassie\HighSchoolExam\work\alloc_raw.json", encoding="utf-8"))
cols = alloc["AC"]["cols"]
idx = {c: i for i, c in enumerate(cols)}
yi = idx["深圳益新中学（一）"]
mine = {n: nums[yi] for n, nums in alloc["AC"]["rows"] if len(nums) == len(cols)}
def norm(s):
    return re.sub(r"[\s（）()、．.·]", "", s)
mm = {norm(k): v for k, v in mine.items()}
print("ours: 宝安中学（集团）初中部 ->", mine.get("宝安中学（集团）初中部"))
print("official table total:", sum(v for n, v in rows if not re.fullmatch(r"\d{6,}", str(v))))
# value conflicts only
for name, v in rows:
    k = norm(name)
    if k in mm and mm[k] != v:
        print("CONFLICT", name, "official", v, "ours", mm[k])
