import openpyxl, json, sys

wb = openpyxl.load_workbook(r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx", data_only=True)
print("sheets:", wb.sheetnames)
for ws in wb.worksheets:
    print("---", ws.title, ws.max_row, ws.max_column)
    for r in ws.iter_rows(min_row=1, max_row=3, values_only=True):
        print(r)

targets = ["龙实高","深理工附中","罗湖外语","高级创新","松岗中学","福田中学",
           "深大附盐田","格致中学","宝一外","龙津中学","高级理慧","深二外"]
# fuller name fragments
frags = {
 "龙实高": ["龙华区实验","龙实高"],
 "深理工附中": ["深圳理工大学附属","深理工附"],
 "罗湖外语": ["罗湖外语"],
 "高级创新": ["高级中学创新","创新高中","创新学校"],
 "松岗中学": ["松岗"],
 "福田中学": ["福田中学"],
 "深大附盐田": ["盐田","深大附"],
 "格致中学": ["格致"],
 "宝一外": ["宝安第一外国语","宝一外"],
 "龙津中学": ["龙津"],
 "高级理慧": ["理慧"],
 "深二外": ["第二外国语"],
}

ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
hdr = rows[0]
print("HDR:", hdr)

out = {}
for key, fl in frags.items():
    hits = []
    for r in rows[1:]:
        s = " ".join(str(c) for c in r if c is not None)
        for f in fl:
            if f in s:
                hits.append(r)
                break
    out[key] = hits

for k, v in out.items():
    print("=====", k, len(v))
    for r in v[:40]:
        print("   ", r)
