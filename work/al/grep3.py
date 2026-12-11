import openpyxl, io

path = r"C:\Cassie\HighSchoolExam\work\al\2025b.xlsx"
out = r"C:\Cassie\HighSchoolExam\work\al\hits_2025b.txt"
KEYS = ["平冈", "第二高级中学", "红岭", "大鹏华侨", "龙华外国语", "西乡中学", "文博", "福海中学", "北京大学附属中学", "北大附"]
lines = []
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
for ws in wb.worksheets:
    for r in ws.iter_rows(values_only=True):
        line = " | ".join("" if c is None else str(c) for c in r)
        if any(k in line for k in KEYS):
            lines.append(line)
io.open(out, "w", encoding="utf-8").write("\n".join(lines))
print("hits", len(lines))
