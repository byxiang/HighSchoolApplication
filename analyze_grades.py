import json

DUMP = "source_dump.json"
with open(DUMP, encoding="utf-8") as f:
    data = json.load(f)

ws = data["sheets"][0]
rows = ws["rows"][1:]

FULL_LA1 = {"语文": 120, "数学": 100, "英语": 100, "历史": 70, "道法": 50}
FULL_LA2 = dict(FULL_LA1, 物理=70)
FULL_LA3 = dict(FULL_LA2, 化学=50)
ORDER = ["语文", "数学", "英语", "历史", "道法", "物理", "化学"]

def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v))
    except ValueError:
        return None

records = []
for row in rows:
    name = row[0]
    if not name or "期中" not in str(name) and "期末" not in str(name):
        continue
    rec = {
        "exam": name,
        "class_rank": num(row[1]),
        "school_rank": num(row[2]),
        "core_total": num(row[3]),
        "grand_total": num(row[4]),
        "grades": {},
        "scores": {},
    }
    # subject columns: 语文=6, 数学=8, 英语=10, 历史=12, 道法=14, 物理=16, 化学=18, 生物=20, 地理=22
    colmap = {"语文": (6, 7), "数学": (8, 9), "英语": (10, 11), "历史": (12, 13),
              "道法": (14, 15), "物理": (16, 17), "化学": (18, 19), "生物": (20, 21), "地理": (22, 23)}
    for sub, (c, gc) in colmap.items():
        sc = num(row[c])
        if sc is not None and sc != 0:
            rec["scores"][sub] = sc
            rec["grades"][sub] = row[gc]
    full = FULL_LA1 if "初一" in name else (FULL_LA2 if "初二" in name else FULL_LA3)
    rec["full_marks"] = full
    rec["max_core"] = sum(full.values())
    if rec["core_total"]:
        rec["rate"] = rec["core_total"] / rec["max_core"]
    records.append(rec)

# per-subject rate series
subj_stats = {}
for sub in ORDER:
    vals = []
    for r in records:
        if sub in r["scores"]:
            vals.append((r["exam"], r["scores"][sub] / r["full_marks"][sub]))
    if vals:
        rs = [v for _, v in vals]
        subj_stats[sub] = {
            "points": [{"exam": e, "score": None, "rate": round(v, 4)} for e, v in vals],
            "mean_rate": round(sum(rs) / len(rs), 4),
            "min_rate": round(min(rs), 4),
            "max_rate": round(max(rs), 4),
            "n": len(rs),
        }
        # attach raw scores
        for p, (e, v) in zip(subj_stats[sub]["points"], vals):
            for r in records:
                if r["exam"] == e:
                    p["score"] = r["scores"][sub]
                    break

out = {"records": records, "subject_stats": subj_stats}
for r in records:
    if "rate" in r:
        r["rate"] = round(r["rate"], 4)

with open("analysis.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# console summary (ASCII-safe)
print("EXAM | class | school | core/max | rate | big_total")
for r in records:
    print(f"{r['exam']} | {r['class_rank']} | {r['school_rank']} | {r['core_total']}/{r['max_core']} | {r.get('rate', 0)*100:.2f}% | {r['grand_total']}")
print()
print("SUBJECT | mean_rate | min | max | n")
for sub, s in subj_stats.items():
    print(f"{sub} | {s['mean_rate']*100:.2f}% | {s['min_rate']*100:.2f}% | {s['max_rate']*100:.2f}% | {s['n']}")
