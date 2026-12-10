# -*- coding: utf-8 -*-
import io, re
t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()

def find_all(kw, n=3, span=260):
    print("=== " + kw)
    idx = 0
    for _ in range(n):
        i = t.find(kw, idx)
        if i < 0:
            print("  (无)"); break
        print("  ", t[max(0, i - 60):i + span].replace("\n", " ")[:span])
        idx = i + len(kw)
    print()

find_all("6月1日", 1, 200)
find_all("7月26日", 1, 220)
find_all("分值", 2, 300)
find_all("省一级", 1, 260)
find_all("综合高中", 1, 220)
find_all("中职", 1, 240)
