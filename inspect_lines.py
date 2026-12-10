import openpyxl, json

SRC = r"C:\Onedrive\轩轩\海湾中学\中考相关\中考志愿\中考录取分数线_2022-2025已补全.xlsx"
wb = openpyxl.load_workbook(SRC, data_only=True)
print("SHEETS:", wb.sheetnames)
for ws in wb.worksheets:
    print("=" * 90)
    print(f"SHEET {ws.title!r} dims={ws.dimensions} rows={ws.max_row} cols={ws.max_column}")
    for r in range(1, min(ws.max_row, 14) + 1):
        vals = []
        for c in range(1, min(ws.max_column, 24) + 1):
            v = ws.cell(row=r, column=c).value
            if v is not None:
                vals.append(f"{openpyxl.utils.get_column_letter(c)}={v!r}")
        if vals:
            print(" | ".join(vals))
