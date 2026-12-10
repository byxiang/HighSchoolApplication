# -*- coding: utf-8 -*-
import io, re
t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()

# 学校代码（7 位，以 8310 开头）
codes = re.findall(r"\b(8310\d{3})\b", t)
print("7 位学校代码出现次数:", len(codes), "去重:", len(set(codes)))
print("样例:", sorted(set(codes))[:8])

# 附件1 的行式样：序号 代码 校名 等级 公办/民办 普高 计划 住宿 走读 招生范围
pat = re.compile(r"\n(\d{1,3})\n(8310\d{3})\n([^\n]{2,40})\n((?:省一级|市一级|区一级|公办|民办)[^\n]*)\n")
sample = pat.findall(t)[:8]
print()
print("=== 附件1 行样例 ===")
for s in sample:
    print("  ", s)

i = t.find("面向全市招收AC类考生")
print()
print("=== 完整一行上下文 ===")
print(repr(t[max(0, i - 200):i + 200]))

# 附件2
j = t.find("名额分配招生计划表", 3000)
print()
print("=== 附件2 附近 ===")
print(repr(t[j:j + 700]))
