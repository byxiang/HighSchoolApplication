import openpyxl, json

SRC = r"C:\Onedrive\轩轩\海湾中学\初中期中和期末成绩统计.xlsx"
wb = openpyxl.load_workbook(SRC, data_only=True)
out = {"sheets": []}
for ws in wb.worksheets:
    rows = []
    for r in range(1, ws.max_row + 1):
        row = []
        for c in range(1, ws.max_column + 1):
            row.append(ws.cell(row=r, column=c).value)
        rows.append(row)
    out["sheets"].append({"title": ws.title, "dims": ws.dimensions, "rows": rows,
                          "merged": [str(m) for m in ws.merged_cells.ranges]})
with open("source_dump.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("ok")
