# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")

lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")

# locate AC table start and D table start
def find(pat, start=0):
    for i in range(start, len(lines)):
        if pat in lines[i]:
            return i
    return -1

ac_start = find("名额分配招生计划分配情况表（1）AC类")
d_start = find("名额分配招生计划分配情况表（2）D类")

# header: from ac_start line to first numeric line
i = ac_start
header = []
while i < len(lines) and not re.fullmatch(r"\d+", lines[i].strip()):
    t = lines[i].strip()
    if t and not t.startswith("=====") and t != "21":
        header.append(t)
    i += 1
# drop the title fragment from first header element
header[0] = re.sub(r".*AC类", "", header[0])
print("header cols:", len(header))
print(header[:5], "...", header[-5:])

# rows
rows = []
cur = None
while i < d_start:
    t = lines[i].strip()
    if re.fullmatch(r"\d+", t):
        if cur is not None:
            cur[1].append(int(t))
    elif t and not t.startswith("=====") and not re.fullmatch(r"\d+", t):
        if cur is not None:
            rows.append(cur)
        cur = [t, []]
    i += 1
if cur: rows.append(cur)

print("rows:", len(rows))
from collections import Counter
print(Counter(len(r[1]) for r in rows).most_common(6))
for name, nums in rows[:3]:
    print(name, len(nums), nums[:8])

# find target
for name, nums in rows:
    if "南海中学" in name:
        print("MATCH", name, len(nums))
