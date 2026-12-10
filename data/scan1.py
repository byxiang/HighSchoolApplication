# -*- coding: utf-8 -*-
import io, re
t = io.open("data/guide.txt", encoding="utf-8", errors="replace").read()

def show(title, kw, before=80, after=600, n=1):
    print("=" * 12, title)
    idx = 0
    for _ in range(n):
        i = t.find(kw, idx)
        if i < 0:
            print("  (未找到)", kw); return
        print(t[max(0, i - before):i + after].replace("\n", " "))
        print()
        idx = i + len(kw)

show("附件1 表头", "招生学校计划及代码表", 60, 300)
show("附件2 表头", "名额分配招生计划表", 60, 400)
show("同分比较", "同分", 120, 500, 2)
show("录取批次", "第一批", 100, 400, 2)
show("时间安排", "7 月", 150, 400, 2)
