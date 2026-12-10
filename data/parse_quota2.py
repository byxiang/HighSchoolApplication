# -*- coding: utf-8 -*-
"""官方《名额分配招生计划分配情况表（1）AC类》完整解析"""
import io, re, json

t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()
lines = [x.strip() for x in t.split("\n")]

# ---------- 表头 ----------
hdr = next(i for i, L in enumerate(lines) if "分配情况表（1）AC类" in L)
cols, j = [], hdr
while j < len(lines):
    L = lines[j]
    if re.fullmatch(r"\d+", L or ""):
        break
    if L and not L.startswith("分配情况表"):
        for p in [x.strip() for x in L.split("|") if x.strip()]:
            if p != "县区名称":
                cols.append(p)
    j += 1
# 合并被拆行的列名
merged = []
for c in cols:
    if c.startswith("（") and merged:
        merged[-1] += c
    else:
        merged.append(c)
cols = merged

# ---------- 数据行 ----------
NAME_RE = re.compile(r"^(深圳市|宝安|南山|福田|罗湖|龙岗|龙华|盐田|光明|坪山|大鹏|深汕)[^\d]{2,45}$")
rows = {}
i = 0
while i < len(lines) - 96:
    L = lines[i]
    if NAME_RE.match(L):
        block = lines[i + 1:i + 97]
        if all(re.fullmatch(r"\d+", b or "") for b in block):
            rows.setdefault(L, [int(b) for b in block])
            i += 97
            continue
    i += 1

print("列数:", len(cols), "（应≈96）")
print("学校行:", len(rows))
print()

# ---------- 关键列（值数组下标 = 列名下标 - 1，因为 cols[0] 是表头首列）----------
def col_idx(name):
    for n, c in enumerate(cols):
        if c.startswith(name):
            return n - 1
    return None

KEY = {"深中": "深圳中学（一）", "深实验": "深圳实验学校（高中部）（一）",
       "深外": "深圳外国语学校（一）", "深高级": "深圳市高级中学中心校区（一）",
       "红岭": "红岭中学（一）", "宝中": "宝安中学（集团）高中部（一）",
       "新安": "新安中学（集团）高中部（一）"}
IDX = {k: col_idx(v) for k, v in KEY.items()}
print("关键列索引:", IDX)
print()

TARGET = {
    "海湾中学": "宝安区海湾中学",
    "宝安中学": "宝安中学（集团）初中部",
    "宝一外": "宝安第一外国语学校初中部",
    "宝中外": "宝安中学（集团）外国语学校",
    "南外文华": "深圳市南山外国语学校（集团）文华学校",
    "南实南海": "深圳市南山实验教育集团南海中学",
}

out = {}
print("%-8s %-38s %-6s %s" % ("简称", "官方校名", "总数", " ".join("%-4s" % k for k in KEY)))
for short, full in TARGET.items():
    if full not in rows:
        cand = [n for n in rows if full[-6:] in n]
        full = cand[0] if cand else None
    if not full:
        print("%-8s 未找到" % short)
        continue
    v = rows[full]
    out[short] = {"name": full, "total": sum(v), "detail": {k: v[IDX[k]] for k in KEY}, "all": v}
    print("%-8s %-38s %-6d %s" % (short, full, sum(v), " ".join("%-4s" % v[IDX[k]] for k in KEY)))

json.dump({"cols": cols, "picked": out}, open("data/quota_final.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print()
print("已写出 data/quota_final.json")
