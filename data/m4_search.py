# -*- coding: utf-8 -*-
import io, json, re

rows = []
for line in io.open(r"C:\Cassie\HighSchoolExam\data\m4_all.txt", encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 6:
        rows.append({"seq": p[0], "unit": p[1], "cat": p[2], "addr": p[3], "qu": p[4], "t": p[5]})

QUERIES = {
 "龙实高(龙岗区实验高级中学)": ["实验高级中学", "龙岗区实验高中"],
 "深理工附中(深圳理工大学附属中学)": ["深圳理工大学附属中学", "理工大学附属中学"],
 "罗湖外语(罗湖外语学校)": ["罗湖外语"],
 "高级创新(深高创新高中)": ["创新高中"],
 "松岗中学": ["松岗中学"],
 "福田中学": ["福田中学"],
 "深大附盐田(深大附中盐田校区)": ["盐田校区", "深圳大学附属中学盐田"],
 "格致中学": ["格致中学"],
 "宝一外(宝安第一外国语)": ["宝安第一外国语"],
 "龙津中学": ["龙津中学"],
 "高级理慧(深高理慧高中)": ["理慧高中", "理慧"],
 "深二外(深圳第二外国语)": ["深圳市第二外国语学校"],
}

out = {}
for k, pats in QUERIES.items():
    hits = []
    for r in rows:
        s = r["unit"]
        for p in pats:
            if p in s:
                hits.append(r)
                break
    out[k] = hits

io.open(r"C:\Cassie\HighSchoolExam\data\m4_hits.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
for k, v in out.items():
    print(len(v), k)
