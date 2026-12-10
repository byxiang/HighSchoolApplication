# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")

def find(pat, start=0):
    for i in range(start, len(lines)):
        if pat in lines[i]:
            return i
    return -1

d_start = find("名额分配招生计划分配情况表（2）D类")
print("d_start", d_start, lines[d_start])
i = d_start
raw = []
while i < len(lines) and not re.fullmatch(r"\d+", lines[i].strip()):
    t = lines[i].strip()
    if t and not t.startswith("====="):
        raw.append(t)
    i += 1
print("RAW header lines:")
for r in raw[:12]:
    print("   ", r)
