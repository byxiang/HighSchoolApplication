# -*- coding: utf-8 -*-
import openpyxl, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
path = r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx"
wb = openpyxl.load_workbook(path, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
targets = ["深圳技术大学附属中学", "深圳市罗湖高级中学", "深圳市燕川中学",
           "深圳外国语学校弘知高中", "深圳市第三高级中学", "龙岗街道平冈中学",
           "深圳市龙华外国语高级中学", "深圳市西乡中学", "深圳市第二高级中学",
           "深圳市红岭教育集团大鹏华侨中学"]
for r in rows[1:]:
    s = " ".join(str(c) for c in r if c is not None)
    for t in targets:
        if t in s:
            print(" | ".join("" if c is None else str(c) for c in r))
            break
