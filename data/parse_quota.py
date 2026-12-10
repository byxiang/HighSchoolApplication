# -*- coding: utf-8 -*-
"""解析官方《名额分配招生计划分配情况表（1）AC类》，得到每所初中 × 96 所高中 的名额"""
import io, re, json

t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()
lines = [x.strip() for x in t.split("\n")]

# ---------- 1) 找表头 ----------
hdr_start = None
for i, L in enumerate(lines):
    if "分配情况表（1）AC类" in L or "分配情况表(1)AC类" in L:
        hdr_start = i
        break
print("表头起始行:", hdr_start, "→", lines[hdr_start] if hdr_start else None)

# 表头从「县区名称」之后开始，收集到第一行数据之前
cols = []
j = hdr_start
while j < len(lines):
    L = lines[j]
    if L.startswith("分配情况表"):
        j += 1
        continue
    if re.fullmatch(r"\d+", L or ""):
        break
    if not L:
        j += 1
        continue
    parts = [p.strip() for p in L.split("|") if p.strip()]
    for p in parts:
        if p in ("县区名称",) or p.startswith("分配情况表"):
            continue
        cols.append(p)
    j += 1

# 合并被换行拆开的列名（以「（」开头的是上一列的续行）
merged = []
for c in cols:
    if c.startswith("（") and merged:
        merged[-1] += c
    else:
        merged.append(c)
cols = merged
print("解析到列数:", len(cols))
print("前 6 列:", cols[:6])
print("第 26 列:", cols[25] if len(cols) > 25 else "?")
print("第 47 列:", cols[46] if len(cols) > 46 else "?")

# ---------- 2) 逐行抓数据 ----------
NAME_RE = re.compile(r"^(宝安|南山|福田|罗湖|龙岗|龙华|盐田|光明|坪山|大鹏|深汕)[^\d]{2,40}$")
rows = {}
i = 0
while i < len(lines) - 97:
    L = lines[i]
    if NAME_RE.match(L):
        block = lines[i + 1:i + 97]
        if all(re.fullmatch(r"\d+", b or "") for b in block):
            vals = [int(b) for b in block]
            rows.setdefault(L, vals)
            i += 97
            continue
    i += 1

print()
print("抓到学校行:", len(rows))

# ---------- 3) 检查我们的 6 所 ----------
TARGET = {
    "海湾中学": "宝安区海湾中学",
    "宝安中学": "宝安中学（集团）初中部",
    "宝一外": "宝安第一外国语学校",
    "宝中外": "宝安中学（集团）外国语学校",
    "南外文华": "南山外国语学校（集团）文华学校",
    "南实南海": "南山实验教育集团南海中学",
}
KEY = {"深中": "深圳中学（一）", "深实验": "深圳实验学校（高中部）（一）",
       "深外": "深圳外国语学校（一）", "深高级": "深圳市高级中学中心校区（一）",
       "红岭中学": "红岭中学（一）", "宝安中学": "宝安中学（集团）高中部（一）",
       "新安中学": "新安中学（集团）高中部（一）"}
idx = {}
for k, v in KEY.items():
    idx[k] = next((n for n, c in enumerate(cols) if c.startswith(v) or v in c), None)
print("关键列定位:", idx)

print()
for short, full in TARGET.items():
    cand = [n for n in rows if full.replace("（集团）", "") in n.replace("（集团）", "")]
    if not cand:
        print(f"{short:6s} 未找到（期望 {full}）")
        continue
    name = cand[0]
    v = rows[name]
    total = sum(v)
    picks = {k: (v[idx[k]] if idx[k] is not None and idx[k] < len(v) else None) for k in KEY}
    print(f"{short:6s} {name}  总数={total}  " + "  ".join(f"{k}={picks[k]}" for k in KEY))

io.open("data/quota_ac.json", "w", encoding="utf-8").write(
    json.dumps({"cols": cols, "rows": rows}, ensure_ascii=False, indent=1))
print()
print("已写出 data/quota_ac.json")
