import openpyxl, json, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

wb = openpyxl.load_workbook(r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx", data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
print("HDR:", rows[0], len(rows))

frags = {
 "深外理工": ["深圳外国语学校理工", "深外理工", "外国语学校理工"],
 "深外博雅": ["深圳外国语学校博雅", "深外博雅", "外国语学校博雅"],
 "坪山高级": ["坪山高级", "坪山中学"],
 "观澜中学": ["观澜"],
 "龙华中学": ["龙华中学"],
 "益新中学": ["益新"],
 "深一职": ["第一职业技术", "深一职"],
 "聚龙科中": ["聚龙"],
 "光明中学": ["光明中学"],
 "启元中学": ["启元"],
 "横岗高级": ["横岗"],
 "沙井中学": ["沙井"],
}

out = {}
for key, fl in frags.items():
    hits = []
    for r in rows[1:]:
        s = " ".join(str(c) for c in r if c is not None)
        for f in fl:
            if f in s:
                hits.append(list(r))
                break
    out[key] = hits

for k, v in out.items():
    print("=====", k, len(v))
    for r in v[:40]:
        print("   ", r)
