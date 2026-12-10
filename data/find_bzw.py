# -*- coding: utf-8 -*-
import io, json, re

t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()
lines = [x.strip() for x in t.split("\n")]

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
merged = []
for c in cols:
    if c.startswith("（") and merged:
        merged[-1] += c
    else:
        merged.append(c)
cols = merged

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

print("=== 含「宝安中学（集团）外国语」的行 ===")
for n in rows:
    if "宝安中学" in n and "外国语" in n:
        print("  ", n, "总数", sum(rows[n]))
print()
print("=== 含「新安中学（集团）外国语」的行 ===")
for n in rows:
    if "新安中学" in n and "外国语" in n:
        print("  ", n, "总数", sum(rows[n]))
print()
print("=== 所有含「宝安中学（集团）」的行 ===")
for n in rows:
    if n.startswith("宝安中学（集团）"):
        print("  ", n, "总数", sum(rows[n]))
