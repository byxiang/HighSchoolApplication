# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")

def find(pat, start=0):
    for i in range(start, len(lines)):
        if pat in lines[i]:
            return i
    return -1

ac_start = find("名额分配招生计划分配情况表（1）AC类")
d_start = find("名额分配招生计划分配情况表（2）D类")
i = ac_start
raw = []
while i < len(lines) and not re.fullmatch(r"\d+", lines[i].strip()):
    t = lines[i].strip()
    if t and not t.startswith("=====") and t != "21":
        raw.append(t)
    i += 1
raw[0] = re.sub(r".*AC类", "", raw[0])
raw = raw[1:]  # drop 县区名称
cols = []
k = 0
while k < len(raw):
    t = raw[k]
    if t.endswith("）"):
        cols.append(t); k += 1; continue
    if k + 1 < len(raw) and raw[k+1].startswith("（"):
        cols.append(t + raw[k+1]); k += 2; continue
    break
print("cols", len(cols), "consumed", k, "of", len(raw))

# rewind i to include the first row name we consumed
i = i - (len(raw) - k)
rows = []
cur = None
while i < d_start:
    t = lines[i].strip()
    if re.fullmatch(r"\d+", t):
        if cur is not None:
            cur[1].append(int(t))
    elif t and not t.startswith("====="):
        if cur is not None:
            rows.append(cur)
        cur = [t, []]
    i += 1
if cur: rows.append(cur)

good = [r for r in rows if len(r[1]) == len(cols)]
print("rows total", len(rows), "aligned", len(good))
sums = [sum(r[1][k] for r in good) for k in range(len(cols))]
for k in [0, 4, 10, 16, 45, 57, 62, 63]:
    print(k, cols[k], sums[k])

targets = ["深圳中学（一）", "深圳实验学校（高中部）（一）", "深圳外国语学校（一）",
           "深圳市高级中学中心校区（一）", "红岭中学（一）", "宝安中学（集团）高中部（一）",
           "新安中学（集团）高中部（一）"]
idx = {t: cols.index(t) for t in targets}
for name, nums in rows:
    if "南山实验教育集团南海中学" in name:
        print("\nROW:", name, "sum=", sum(nums), "n=", len(nums))
        for t in targets:
            print("  ", t, nums[idx[t]])
        json.dump({"name": name, "nums": nums, "cols": cols}, open(r"C:\Cassie\HighSchoolExam\data\nanhai_ac.json", "w", encoding="utf-8"), ensure_ascii=False)
