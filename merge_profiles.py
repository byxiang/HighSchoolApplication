# -*- coding: utf-8 -*-
"""把解析结果映射到工具里的学校名，生成 school_profiles.py"""
import json, io, re, sys
from school_profiles import PROFILES as MANUAL

P = json.load(io.open("parsed_profiles.json", encoding="utf-8"))
DATA = json.load(io.open("lines_2022_2026.json", encoding="utf-8"))
MY = [x["name"] for x in DATA]

def norm(s):
    s = re.sub(r'[🔥🚏🆕⭐▼▲\s]', '', s)
    s = re.sub(r'（[^）]*）|\([^)]*\)', '', s)
    s = s.replace("深圳市", "").replace("深圳", "")
    return s

# 手工别名（工具名 -> 站点名关键词）
ALIAS = {
 "深中":"深圳中学", "深实验":"深圳实验学校高中部", "深高级":"深圳高级中学（中心校区）",
 "深外":"深圳外国语学校（本部）", "红岭中学":"红岭中学", "宝安中学":"宝安中学",
 "育才中学":"育才中学（深云校区）", "深大附中":"深圳大学附属中学（中心校区）",
 "北师附中":"北京师范大学南山附属学校", "科学高中":"深圳科学高中",
 "南外":"南山外国语学校（集团）高级中学", "翠园中学":"翠园中学（爱国路校区）", "龙城高级":"龙城高级中学",
 "南科大附中":"南方科技大学附属中学", "深二高":"深圳市第二高级中学",
 "龙华高级":"龙华高级中学", "深二实":"深圳市第二实验学校", "人附深":"人大附中深圳学校",
 "深实验光明":"深实验光明部", "新安中学":"新安中学", "深外龙华":"深圳外国语学校龙华高中部",
 "南头中学":"南头中学", "科高龙岗":"深圳科学高中龙岗分校", "深高东":"深高东",
 "省实深圳":"广东实验中学深圳学校", "深大附实验":"深大附实验", "深北莫":"深北莫附中",
 "港中深明德":"香港中文大学", "华附龙岗":"华中师范大学龙岗附属中学", "盐田高级":"盐田高级中学",
 "侨高":"南山实验教育集团华侨城高级中学", "红山中学":"深圳市红山中学", "东师附深":"东师附深",
 "龙实高":"龙岗区实验高级中学", "深理工附中":"深理工附中", "罗湖外语":"罗湖外语学校",
 "高级创新":"高级创新", "松岗中学":"松岗中学", "福田中学":"福田中学",
 "格致中学":"深圳市格致中学", "宝一外":"宝安第一外国语学校", "龙津中学":"龙津中学",
 "高级理慧":"高级理慧", "深二外":"深圳第二外国语学校", "深技大附中":"深技大附中",
 "罗湖高级":"罗湖高级中学", "燕川中学":"燕川中学", "高级有为":"高级有为",
 "深外弘知":"深外弘知", "三高":"深圳市第三高级中学", "西浦高中":"西浦外国语高级中学",
 "平冈中学":"平冈中学", "二高宝安":"二高宝安高中部", "红岭大鹏":"红岭教育集团大鹏华侨中学",
 "龙华外国语":"深圳市龙华外国语高级中学", "西乡中学":"西乡中学", "高级文博":"高级文博",
 "福海中学":"福海中学", "北大附深":"北京大学附属中学深圳学校", "光明高级":"光明区高级中学",
 "致理中学":"深圳市致理中学", "七高":"第七高级中学", "石岩外国语":"石岩外国语学校",
 "龙科高":"深圳创新高级中学", "深外理工":"深外理工", "深外博雅":"深外博雅",
 "坪山高级":"坪山高级中学", "观澜中学":"观澜中学", "龙华中学":"龙华中学",
 "聚龙科中":"聚龙科学", "光明中学":"光明中学", "横岗高级":"横岗高级中学",
 "沙井中学":"沙井中学", "二实明远":"深圳市第二实验学校明远高中",
 "平湖外国语":"平湖外国语学校", "艺术高中":"深圳市艺术高中",
 "龙岗二高":"龙岗区第二高级中学", "深中科技":"深中科技", "深中实验":"深中实验",
 "美术学校":"深圳市美术学校", "布吉中学":"布吉中学", "深中数理":"深中数理",
 "二高深汕":"深圳市第二高级中学深汕实验学校", "翠园东门":"翠园中学（东门北路校区）",
 "育才一中":"育才一中", "深大附盐田":"深圳大学附属中学盐田校区",
 "中科附高":"中科附高", "益新中学":"深圳益新中学", "启元中学":"深圳启元中学",
 "盐港中学":"盐港中学", "曙光中学":"深圳市曙光中学", "创新高级":"深圳创新高级中学",
 "行知职校":"行知职业技术学校", "三高留学班":"深圳市第三高级中学",
 "深一职":"第一职业技术学校", "育才一中":"育才一中",
}

def find(site_name):
    if site_name in P:
        return P[site_name]
    ns = norm(site_name)
    for k in P:
        if norm(k) == ns:
            return P[k]
    # 包容：站点名里含有这个关键词
    cands = [k for k in P if ns and ns in norm(k)]
    if cands:
        return P[sorted(cands, key=len)[0]]
    return None

merged, hit, miss = {}, 0, []
for my in MY:
    key = ALIAS.get(my, my)
    rec = find(key)
    if rec is None:
        # 模糊：工具名是站点名的子串
        cands = [k for k in P if norm(my) and norm(my) in norm(k)]
        if cands:
            rec = P[sorted(cands, key=len)[0]]
    if rec:
        hit += 1
        merged[my] = rec
    else:
        miss.append(my)

# 合并手工年份
for my, p in MANUAL.items():
    if my in merged:
        if not merged[my].get("y"):
            merged[my]["y"] = str(p.get("y") or "")
    else:
        merged[my] = dict(y=str(p.get("y") or ""), addr=p.get("addr",""), dorm=p.get("dorm",""),
                          canteen=p.get("canteen",""), gk="", scale="", rank=0, ac=0, src="manual")

print("matched", hit, "/", len(MY))
print("missing:", " ".join(miss))

def esc(s):
    return (s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").strip()

def cut(s, n, seps="；;。|"):
    s = (s or "").strip()
    s = re.sub(r'^[房型办学规模：:\s]+', '', s)
    for sep in seps:
        p = s.find(sep)
        if 0 < p < n:
            s = s[:p]
    return s[:n].strip()

lines = ['# -*- coding: utf-8 -*-',
         '"""学校画像数据：地址/建校年份/宿舍/食堂/2026高考 由 pszhongkao.com 各区页面整理；',
         '   分数与排位由本项目数据计算。pszhongkao 明确声明内容未经授权不得转载，此处仅供个人使用。"""',
         '', 'PROFILES = {']
for my in MY:
    r = merged.get(my)
    if not r:
        continue
    fields = []
    if r.get("y"): fields.append(f'"y": {int(r["y"]) if str(r["y"]).isdigit() else "None"}')
    if r.get("addr"): fields.append(f'"addr": "{esc(cut(r["addr"], 56))}"')
    if r.get("dorm"): fields.append(f'"dorm": "{esc(cut(r["dorm"], 96))}"')
    if r.get("canteen"): fields.append(f'"canteen": "{esc(cut(r["canteen"], 96))}"')
    if r.get("gk"): fields.append(f'"gk": "{esc(cut(r["gk"], 88))}"')
    if r.get("scale"): fields.append(f'"scale": "{esc(cut(r["scale"], 56))}"')
    dm = re.search(r'(罗湖|福田|南山|盐田|宝安|龙岗|龙华|光明|坪山|大鹏|深汕)', (r.get("addr") or "") + (r.get("src") or ""))
    if dm: fields.append(f'"d": "{dm.group(1)}"')
    lines.append(f'    "{my}": {{{", ".join(fields)}}},')
lines.append("}")
io.open("school_profiles.py", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("wrote school_profiles.py with", len(merged), "schools")
