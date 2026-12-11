import openpyxl, io, re

path = r"C:\Cassie\HighSchoolExam\work\al\2025b.xlsx"
out = r"C:\Cassie\HighSchoolExam\work\al\check.txt"
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
names = ["平冈", "红岭教育集团大鹏华侨", "龙华外国语", "西乡中学", "文博", "福海中学", "北京大学附属中学深圳学校", "第二高级中学"]
buf = []
for ws in wb.worksheets:
    rows = list(ws.iter_rows(values_only=True))
    for r in rows:
        n = str(r[1]) if len(r) > 1 else ""
        a = str(r[3]) if len(r) > 3 else ""
        if any(k in n for k in names) and ("食堂" in n or "学校" in n):
            buf.append(f"{r[0]}\t{n}\t{r[2]}\t{a}\t{r[4]}")
io.open(out, "w", encoding="utf-8").write("\n".join(buf))
print(len(buf))
