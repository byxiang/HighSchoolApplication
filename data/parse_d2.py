# -*- coding: utf-8 -*-
import io, re, json

t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()
lines = [x.strip() for x in t.split("\n")]

# D 表范围
start = next(i for i, L in enumerate(lines) if "分配情况表（2）D类" in L)
end = next(i for i, L in enumerate(lines) if "分配情况表（3）ACD类" in L)
print("D 表行范围:", start, "-", end)

# 表头
cols, j, seen_first = [], start, False
while j < end:
    L = lines[j]
    if re.fullmatch(r"\d+", L or ""):
        break
    if L and not L.startswith("分配情况表"):
        for p in [x.strip() for x in L.split("|") if x.strip()]:
            if p != "县区名称":
                cols.append(p)
    j += 1
merged = []
for c in cols:
    if c.startswith("（") and merged:
        merged[-1] += c
    else:
        merged.append(c)
cols = merged[1:]
print("列数:", len(cols))

NAME_RE = re.compile(r"^(深圳市|宝安|南山|福田|罗湖|龙岗|龙华|盐田|光明|坪山|大鹏|深汕)[^\d]{2,60}$")
rows, i = {}, start
while i < end - 96:
    L = lines[i]
    if NAME_RE.match(L):
        block = lines[i + 1:i + 97]
        if all(re.fullmatch(r"\d+", b or "") for b in block):
            rows.setdefault(L, [int(b) for b in block])
            i += 97
            continue
    i += 1
print("抓到行:", len(rows))

# 各区「共享池」行 + 我们关心的学校
TARGET = ["宝安区海湾中学", "宝安中学（集团）初中部", "宝安第一外国语学校初中部",
          "深圳市宝安中学外国语学校", "深圳市南山外国语学校（集团）文华学校",
          "深圳市南山实验教育集团南海中学"]
print()
print("目标初中在 D 表的行：")
for n in TARGET:
    v = rows.get(n)
    print("  %-34s %s" % (n, ("合计 " + str(sum(v))) if v else "未找到"))

print()
print("各区共享池（部分）：")
for n in rows:
    if "共享" in n:
        print("  %-30s 合计 %d" % (n, sum(rows[n])))

json.dump({"cols": cols, "rows": rows}, open("data/quota_d.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print()
print("已写出 data/quota_d.json")
