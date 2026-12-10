# -*- coding: utf-8 -*-
"""补齐别名并生成 JS：6 所初中 × 96 所高中的完整名额表"""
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
cols = merged[1:]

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

SCHOOLS = {
    "海湾中学": "宝安区海湾中学",
    "宝安中学": "宝安中学（集团）初中部",
    "宝一外": "宝安第一外国语学校初中部",
    "宝中外": "深圳市宝安中学外国语学校",
    "南外文华": "深圳市南山外国语学校（集团）文华学校",
    "南实南海": "深圳市南山实验教育集团南海中学",
}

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
    # 补充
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
    base = re.sub(r"（一）$", "", col).strip()
    if base in ALIAS: return ALIAS[base]
    if base in data_names: return base
    for n in data_names:
        if n and n in base: return n
    return None

mapping = {c: to_app(c) for c in cols}
unmatched = [c for c, a in mapping.items() if not a]
print("列数:", len(cols), "匹配:", len(cols) - len(unmatched))
print("仍未匹配:", unmatched)

result = {}
for short, full in SCHOOLS.items():
    v = rows[full]
    d = {}
    for ci, c in enumerate(cols):
        a = mapping.get(c)
        if a and ci < len(v) and v[ci] > 0: d[a] = v[ci]
    result[short] = {"total": sum(v), "detail": d}
    print("%-8s 总%-4d 高中 %d 所" % (short, sum(v), len(d)))

# 生成 JS
lines_out = ["const QI_FULL = {"]
for short, obj in result.items():
    pairs = ", ".join("'%s':%d" % (k, v) for k, v in obj["detail"].items())
    lines_out.append("  '%s': { total: %d, d: {%s} }," % (short, obj["total"], pairs))
lines_out.append("};")
js = "\n".join(lines_out)
io.open("data/quota_full.js", "w", encoding="utf-8").write(js)
print()
print("JS 大小:", len(js.encode("utf-8")), "字节")
