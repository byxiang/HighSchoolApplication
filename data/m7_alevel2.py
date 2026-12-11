import openpyxl, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

wb = openpyxl.load_workbook(r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx", data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))[1:]

print("=== rows containing 益新 ===")
for r in rows:
    s = " ".join(str(c) for c in r if c is not None)
    if "益新" in s:
        print(r)

print("=== rows containing 启元 ===")
for r in rows:
    s = " ".join(str(c) for c in r if c is not None)
    if "启元" in s:
        print(r)

print("=== canteen rows for target full names (school canteen only) ===")
targets = ["深圳外国语学校理工高中","深圳外国语学校博雅高中","坪山高级中学",
           "观澜中学","龙华中学","益新","第一职业技术学校","聚龙科学中学",
           "光明中学","启元","横岗高级中学","沙井中学"]
for t in targets:
    print("--", t)
    for r in rows:
        name = str(r[1]) if r[1] else ""
        cat = str(r[2]) if r[2] else ""
        if t in name and ("食堂" in cat or "餐厅" in cat or "食堂" in name or "餐厅" in name):
            print("   ", r)
