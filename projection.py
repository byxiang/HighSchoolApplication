# -*- coding: utf-8 -*-
"""630分制下的成绩分析与中考预估"""
import json, statistics as st

with open("analysis.json", encoding="utf-8") as f:
    A = json.load(f)
recs = [r for r in A["records"] if r.get("core_total")]
recs = recs[:9]

PAPER = 560          # 纸笔七科（语120+数100+英100+史70+道法50+物70+化50）
EXP = 20             # 理化实验操作
PE = 50              # 体育与健康
TOTAL = PAPER + EXP + PE  # 630

rates = [r["core_total"] / r["max_core"] for r in recs]
ranks = [r["school_rank"] for r in recs]

# 线性趋势
def slope(ys):
    n = len(ys)
    xs = list(range(n))
    mx, my = sum(xs) / n, sum(ys) / n
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)

print(f"考试场次: {len(recs)}")
print(f"纸笔得分率: 均值 {st.mean(rates)*100:.2f}%  最新 {rates[-1]*100:.2f}%  最低 {min(rates)*100:.2f}%  最高 {max(rates)*100:.2f}%  σ {st.pstdev(rates)*100:.2f}pp")
print(f"得分率趋势斜率: {slope(rates)*100:+.3f} pp/场")
print(f"校排名: 均值 {st.mean(ranks):.1f}  σ {st.pstdev(ranks):.2f}  最好 {min(ranks):.0f}  最差 {max(ranks):.0f}  斜率 {slope(ranks):+.2f} 名/场")

sc = {}
for label, rr, ex, pe in [("保守", st.mean(rates) - st.pstdev(rates), 16, 45),
                          ("中性", rates[-1], 18, 47),
                          ("乐观", max(rates), 19, 49)]:
    paper = rr * PAPER
    sc[label] = dict(rate=rr, paper=paper, exp=ex, pe=pe, total=paper + ex + pe)
    print(f"{label}: 纸笔 {paper:.1f} + 实验 {ex} + 体育 {pe} = {paper+ex+pe:.1f}")

# 学科失分池（相对95%目标，用均值得分率）
subs = A["subject_stats"]
rows = []
for s, d in subs.items():
    full = {"语文": 120, "数学": 100, "英语": 100, "历史": 70, "道法": 50, "物理": 70, "化学": 50}[s]
    gap = (0.95 - d["mean_rate"]) * full
    rows.append((s, d["mean_rate"], d["min_rate"], d["max_rate"], full, gap))
rows.sort(key=lambda x: -x[5])
print("\n学科 | 均值率 | 最低 | 最高 | 满分 | 失分池(对95%)")
for s, mu, mn, mx, full, gap in rows:
    print(f"{s} | {mu*100:.2f}% | {mn*100:.2f}% | {mx*100:.2f}% | {full} | {gap:+.1f}")

# 提分路径：每科回到 自己历史最高得分率 的增益
print("\n回到个人历史最高的提分空间:")
gain_total = 0
for s, mu, mn, mx, full, gap in rows:
    gain = (mx - mu) * full
    gain_total += gain
    print(f"{s}: {(mx-mu)*100:+.2f}pp x {full} = {gain:+.1f}")
print(f"合计 {gain_total:+.1f} 分（纸笔）")

out = dict(paper=PAPER, exp=EXP, pe=PE, total=TOTAL,
           exams=[{"exam": r["exam"], "paper": r["core_total"], "max": r["max_core"],
                   "rate": r["core_total"] / r["max_core"],
                   "school_rank": r["school_rank"], "class_rank": r["class_rank"]} for r in recs],
           rate_mean=st.mean(rates), rate_sd=st.pstdev(rates), rate_slope=slope(rates),
           rank_mean=st.mean(ranks), rank_sd=st.pstdev(ranks), rank_slope=slope(ranks),
           scenarios=sc, subjects=[{"name": s, "mean": mu, "min": mn, "max": mx, "full": full,
                                    "gap": gap} for s, mu, mn, mx, full, gap in rows],
           gain_total=gain_total)
with open("projection.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("\nwritten projection.json")
