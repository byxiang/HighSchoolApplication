# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = {int(parts[k]): parts[k+2] for k in range(1, len(parts), 3)}
for n in (21, 27, 28, 35):
    b = pages.get(n, "")
    lines = [l.strip() for l in b.split("\n") if l.strip()]
    print("---- page", n, "lines", len(lines), "first10:", lines[:10])
    print("     last6:", lines[-6:])
