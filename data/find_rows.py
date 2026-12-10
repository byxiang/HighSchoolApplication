# -*- coding: utf-8 -*-
import io, json, re

d = json.load(open("data/quota_ac.json", encoding="utf-8"))
cols, rows = d["cols"], d["rows"]

print("列数:", len(cols), "行数:", len(rows))
print()
print("=== 名字含「文华 / 南海 / 外国语」的行 ===")
for n in rows:
    if any(k in n for k in ("文华", "南海", "外国语")):
        print("  ", n, "总数", sum(rows[n]))
print()
print("=== 南山区所有行 ===")
ns = [n for n in rows if n.startswith("南山")]
print("  共", len(ns), "所")
for n in ns[:40]:
    print("   ", n)
