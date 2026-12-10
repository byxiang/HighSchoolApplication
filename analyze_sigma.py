# -*- coding: utf-8 -*-
"""计算各校录取线的年际波动 σ_L 与分数带内的校间距，用于推导分差规则"""
import json, statistics as st

R = json.load(open("lines_2022_2026.json", encoding="utf-8"))


def norm630(v, year):
    return v if year >= 2026 else v * 630 / 610


recs = []
for x in R:
    for k, yr in (("l22", 2022), ("l23", 2023), ("l24", 2024), ("l25", 2025), ("l26", 2026)):
        pass
    vals = []
    for key, yr in (("l22", 2022), ("l23", 2023), ("l24", 2024), ("l25", 2025), ("l26", 2026)):
        v = x.get(key)
        if v:
            vals.append(norm630(v, yr))
    if len(vals) >= 3:
        recs.append((x["name"], x["l26"], st.pstdev(vals), len(vals)))

recs.sort(key=lambda r: -r[1])
print("样本", len(recs), "  全部学校 σ_L 中位数 %.2f" % st.median([r[2] for r in recs]))

bands = [(585, 600, "585+"), (570, 585, "570-584"), (555, 570, "555-569"),
         (540, 555, "540-554"), (520, 540, "520-539"), (490, 520, "490-519")]
print("\n分数带 | 学校数 | σ_L 中位数 | 相邻校间距(中位) | 该带学校示例")
for lo, hi, lab in bands:
    sub = [r for r in recs if lo <= r[1] < hi]
    if not sub:
        continue
    sig = st.median([r[2] for r in sub])
    lines = sorted([r[1] for r in sub], reverse=True)
    gaps = [lines[i] - lines[i + 1] for i in range(len(lines) - 1)]
    mg = st.median(gaps) if gaps else 0
    print(f"{lab:>8} | {len(sub):3d} | {sig:9.2f} | {mg:14.1f} | {', '.join(r[0] for r in sub[:4])}")

print("\n头部 12 校：")
print("学校 | 2026线 | σ_L | 与前一名间距")
prev = None
for name, line, sig, n in recs[:12]:
    gap = "" if prev is None else f"{prev - line}"
    print(f"{name:10s} {line:4d}  {sig:5.2f}  {gap}")
    prev = line
