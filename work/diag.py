# -*- coding: utf-8 -*-
"""Diagnostic: locate 附件3 pages and inspect layout."""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")

txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
parts = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
pages = []
for k in range(1, len(parts), 3):
    pages.append((int(parts[k]), parts[k+2]))

for num, body in pages:
    if "分配情况表（1）AC类" in body or "分配情况表（2）D类" in body or "分配情况表（3）ACD类" in body:
        lines = [l.strip() for l in body.split("\n")]
        first = [l for l in lines[:3]]
        print(num, "| lines:", len(lines), "| first:", first)
