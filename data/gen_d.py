# -*- coding: utf-8 -*-
"""生成 D 类到区名额表：宝安区 / 南山区 各高中的 D 类名额"""
import io, json, re

t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()
lines = [x.strip() for x in t.split("\n")]

start = next(i for i, L in enumerate(lines) if "分配情况表（2）D类" in L)
end = next(i for i, L in enumerate(lines) if "分配情况表（3）ACD类" in L)

cols, j = [], start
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

pool_rows = {k: v for k, v in rows.items() if "共享" in k}
print("共享池行:", {k: sum(v) for k, v in pool_rows.items()})
total_pool = sum(sum(v) for v in pool_rows.values())
print("全市 D 池合计:", total_pool)

# 列名 → 程序校名（复用 AC 的别名表）
ALIAS = {
    "深圳中学": "深中", "深圳实验学校（高中部）": "深实验", "深圳外国语学校": "深外",
    "深圳市高级中学中心校区": "深高级", "红岭中学": "红岭中学",
    "宝安中学（集团）高中部": "宝安中学", "新安中学（集团）高中部": "新安中学",
    "深圳大学附属中学中心校区（深大附中中心校区）": "深大附中",
    "深圳大学附属实验中学": "深大附实验", "深圳市第二实验学校": "深二实",
    "深圳市第二高级中学": "深二高", "深圳第二外国语学校": "深二外",
    "深圳科学高中": "科学高中", "深圳科学高中龙岗分校": "科高龙岗",
    "南方科技大学附属中学": "南科大附中", "广东实验中学深圳学校": "省实深圳",
    "深圳技术大学附属中学": "深技大附中", "东北师范大学附属中学深圳学校": "东师附深",
    "深圳北理莫斯科大学附属实验中学": "深北莫", "深圳理工大学附属中学": "深理工附中",
    "深圳市第三高级中学（国内高考班）": "三高", "深圳启元中学": "启元中学",
    "深圳益新中学": "益新中学", "深圳市第七高级中学": "七高",
    "深圳市第二实验学校明远高中": "二实明远", "深圳市第二高级中学宝安高中部": "二高宝安",
    "深圳市第二高级中学深汕实验学校": "二高深汕",
    "深圳外国语学校龙华高中部": "深外龙华", "深圳外国语学校致远高中": "深外致远",
    "深圳外国语学校弘知高中": "深外弘知", "深圳外国语学校博雅高中": "深外博雅",
    "深圳外国语学校理工高中": "深外理工",
    "深圳市高级中学东校区": "深高东", "深圳市高级中学创新高中": "高级创新",
    "深圳市高级中学文博高中": "高级文博", "深圳市高级中学理慧高中": "高级理慧",
    "深圳市高级中学有为高中": "高级有为",
    "深圳市曙光中学（综合高中）": "曙光中学", "深圳创新高级中学（综合高中）": "创新高级",
    "深圳中学科技高中": "深中科技", "深圳中学数理高中": "深中数理",
    "深圳中学实验高中": "深中实验",
    "深圳实验学校（光明高中部）": "深实验光明", "深圳实验学校明理高中": "实验明理",
    "深圳实验学校崇文高中": "实验崇文", "深圳实验学校卓越高中": "实验卓越",
    "深圳实验学校至臻高中": "实验至臻",
    "北京大学附属中学深圳学校": "北大附深",
    "西交利物浦大学基础教育集团外国语高级中学": "西浦高中",
    "香港中文大学（深圳）附属明德高级中学": "港中深明德",
    "华侨城高级中学": "侨高", "北京师范大学南山附属学校": "北师附中",
    "南山外国语学校（集团）高级中学": "南外",
    "宝安第一外国语学校": "宝一外",
    "深圳市龙岗区第二高级中学": "龙岗二高", "华中师范大学龙岗附属中学": "华附龙岗",
    "龙岗区实验高级中学": "龙实高", "深圳市龙华科技实验高级中学": "龙科高",
    "深圳市聚龙科学中学": "聚龙科中", "光明区高级中学": "光明高级",
    "人大附中深圳学校": "人附深", "红岭教育集团大鹏华侨中学": "红岭大鹏",
}
app = io.open("app.html", encoding="utf-8").read()
DATA = json.loads(re.search(r"const DATA = (\[.*?\]);", app, re.S).group(1))
data_names = [r[0] for r in DATA]

def to_app(col):
    base = re.sub(r"（二）$", "", col).strip()
    if base in ALIAS: return ALIAS[base]
    if base in data_names: return base
    for n in data_names:
        if n and n in base: return n
    return None

out = {}
for dist in ["宝安区", "南山区"]:
    key = next((k for k in pool_rows if k.startswith(dist)), None)
    if not key:
        print("缺少", dist, "共享池"); continue
    v = pool_rows[key]
    d = {}
    for ci, c in enumerate(cols):
        a = to_app(c)
        if a and ci < len(v) and v[ci] > 0:
            d[a] = v[ci]
    out[dist] = {"total": sum(v), "share": round(sum(v) / total_pool, 4), "d": d}
    print("%s 池 %d 个，覆盖 %d 所高中，占全市池 %.1f%%" % (dist, sum(v), len(d), sum(v) / total_pool * 100))

js = "const QI_D_POOL = {\n"
for dist, obj in out.items():
    pairs = ", ".join("'%s':%d" % (k, v) for k, v in obj["d"].items())
    js += "  '%s': { total: %d, share: %s, d: {%s} },\n" % (dist, obj["total"], obj["share"], pairs)
js += "};\nconst D_POOL_TOTAL = %d;\n" % total_pool
io.open("data/quota_d.js", "w", encoding="utf-8").write(js)
print()
print("JS 大小:", len(js.encode("utf-8")), "字节")
print("样例（宝安区）：", {k: out['宝安区']['d'][k] for k in list(out['宝安区']['d'])[:6]})
