import openpyxl, re

path = r"C:\Cassie\HighSchoolExam\work\al\2025b.xlsx"
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
KEYS = ["平冈", "红岭", "大鹏华侨", "龙华外国语", "龙外", "西乡", "文博", "福海", "北京大学附属", "北大附", "第二高级中学", "二高"]
for ws in wb.worksheets:
    rows = list(ws.iter_rows(values_only=True))
    print("SHEET", ws.title, "rows", len(rows))
    for i, r in enumerate(rows[:6]):
        print("HDR", i, r)
    for r in rows:
        line = " | ".join("" if c is None else str(c) for c in r)
        if any(k in line for k in KEYS):
            print("HIT:", line[:400])
