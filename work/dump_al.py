import openpyxl, json, io
p=r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx"
wb=openpyxl.load_workbook(p, read_only=True, data_only=True)
for ws in wb.worksheets:
    print("SHEET:", ws.title, ws.max_row, ws.max_column)
ws=wb.worksheets[0]
rows=[]
for r in ws.iter_rows(values_only=True):
    rows.append(["" if c is None else str(c).strip() for c in r])
print("NROWS", len(rows))
for r in rows[:6]:
    print(r)
json.dump(rows, open(r"C:\Cassie\HighSchoolExam\work\al_rows.json","w",encoding="utf-8"), ensure_ascii=False)
