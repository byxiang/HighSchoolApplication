# -*- coding: utf-8 -*-
"""解析《名额分配招生计划分配情况表（2）D类》：行=区，列=96 所高中"""
import io, re, json

t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()
lines = [x.strip() for x in t.split("\n")]

hdr = next(i for i, L in enumerate(lines) if "分配情况表（2）D类" in L)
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
merged = []
for c in cols:
    if c.startswith("（") and merged:
        merged[-1] += c
    else:
        merged.append(c)
cols = merged[1:]          # 去掉首列标题
print("列数:", len(cols), "| 首列:", cols[0], "| 末列:", cols[-1])

DIST_RE = re.compile(r"^(宝安区|南山区|福田区|罗湖区|龙岗区|龙华区|盐田区|光明区|坪山区|大鹏新区|深汕特别合作区)$")
rows = {}
i = hdr
while i < len(lines) - 96:
    L = lines[i]
    if DIST_RE.match(L):
        block = lines[i + 1:i + 97]
        if all(re.fullmatch(r"\d+", b or "") for b in block):
            rows.setdefault(L, [int(b) for b in block])
            i += 97
            continue
    i += 1

print("抓到区数:", len(rows), list(rows.keys()))
print()

# 校验：深中（二）D 名额总应为 91
def col_idx(name):
    for n, c in enumerate(cols):
        if c.startswith(name):
            return n
    return None

for hs in ["深圳中学（二）", "深圳实验学校（高中部）（二）"]:
    ci = col_idx(hs)
    tot = sum(rows[d][ci] for d in rows) if ci is not None else None
    print(f"{hs}: 合计 {tot}  各区 " + (str({d[:2]: rows[d][ci] for d in rows}) if ci is not None else ""))

print()
for d in ["宝安区", "南山区"]:
    v = rows.get(d)
    if v:
        print(f"{d} 前 10 列:", v[:10], "... 合计", sum(v))

json.dump({"cols": cols, "rows": rows}, open("data/quota_d.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print()
print("已写出 data/quota_d.json")
