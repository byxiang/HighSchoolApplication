# -*- coding: utf-8 -*-
import io, re, json

t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()
app = io.open("app.html", encoding="utf-8").read()
DATA = json.loads(re.search(r"const DATA = (\[.*?\]);", app, re.S).group(1))
names = [r[0] for r in DATA]

# 附件1 行：序号 / 代码 / 校名 / 等级 / 性质 / 类型 / 总计划 / 住宿 / 走读 / 范围 / 备注
rows = re.findall(
    r"\n(\d{1,3})\n(8310\d{3})\n([^\n]{2,40})\n(省一级|市一级|区一级|公办|民办)?\n?", t)
# 用更宽松的方式：抓 代码+下一行校名
pairs = re.findall(r"\n(8310\d{3})\n([^\n]{2,40})\n", t)
print("抓到 代码→校名 对:", len(pairs))

# 去掉 (一)/(二) 后缀
def base(n):
    return re.sub(r"（[一二]）$", "", n).strip()

code_map = {}
for code, nm in pairs:
    b = base(nm)
    if b not in code_map:
        code_map[b] = code

print("去重校名:", len(code_map))
print()
hit, miss = [], []
for n in names:
    if n in code_map: hit.append(n)
    else:
        # 模糊
        cand = [k for k in code_map if n in k or k in n]
        if cand: hit.append(n + "≈" + cand[0])
        else: miss.append(n)
print("能对上代码:", len(hit), "/", len(names))
print("对不上的:", miss)
print()
print("样例:", [(n, code_map.get(n)) for n in names[:8]])
