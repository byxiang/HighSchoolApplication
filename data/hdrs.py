# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
lines = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read().split("\n")

def find(pat, start=0):
    for i in range(start, len(lines)):
        if pat in lines[i]:
            return i
    return -1

ac_start = find("名额分配招生计划分配情况表（1）AC类")
d_start = find("名额分配招生计划分配情况表（2）D类")
i = ac_start
header = []
while i < len(lines) and not re.fullmatch(r"\d+", lines[i].strip()):
    t = lines[i].strip()
    if t and not t.startswith("=====") and t != "21":
        header.append(t)
    i += 1
header[0] = re.sub(r".*AC类", "", header[0])
for k, h in enumerate(header):
    print(k, h)
