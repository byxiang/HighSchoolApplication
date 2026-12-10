# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
L = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")
NUM = re.compile(r"^\d+$")
def idx_all(pat): return [i for i, l in enumerate(L) if pat in l]

# 附件2 AC list (authoritative column order)
a2 = idx_all("名额分配计划（人）")[0]
plans, i = [], a2 + 1
while i < len(L):
    t = L[i].strip()
    if NUM.match(t) and int(t) == len(plans) + 1:
        plans.append((int(t), L[i + 1].strip(), int(L[i + 2].strip())))
        i += 4
        continue
    if len(plans) >= 96:
        break
    i += 1
print("附件2 AC count:", len(plans))

# 文华 row in AC 附件3
row_start = None
for k, l in enumerate(L):
    if l.strip() == "深圳市南山外国语学校（集团）文华学校" and 8226 < k < 49121:
        row_start = k
        break
vals = []
j = row_start + 1
while NUM.match(L[j].strip()):
    vals.append(int(L[j].strip()))
    j += 1
print("文华 AC row at line", row_start + 1, "numbers:", len(vals), "sum:", sum(vals))
print("\nidx  high school (附件2 order)                        value  plan")
for k in range(len(vals)):
    name = plans[k][1] if k < len(plans) else "??"
    star = " <== TARGET" if ("红岭中学（一）" == name or "新安中学（集团）高中部（一）" == name) else ""
    if vals[k] or star:
        print(f"{k:3d}  {name:45s} {vals[k]:3d}   {plans[k][2] if k < len(plans) else ''}{star}")
