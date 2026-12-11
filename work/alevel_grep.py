import ssl, urllib.request, re, sys, os
import openpyxl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

FILES = {
    "2025b": "https://www.sz.gov.cn/attachment/1/1611/1611615/12297211.xlsx",
    "2025a": "https://www.sz.gov.cn/attachment/1/1573/1573409/12130039.xlsx",
}

os.makedirs(r"C:\Cassie\HighSchoolExam\work\al", exist_ok=True)

KEYS = ["平冈", "第二高级中学", "二高", "红岭", "大鹏华侨", "龙华外国语", "西乡", "文博", "高级中学", "福海", "北京大学附属中学", "北大附"]

for tag, url in FILES.items():
    path = rf"C:\Cassie\HighSchoolExam\work\al\{tag}.xlsx"
    if not os.path.exists(path):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, context=ctx, timeout=180) as r:
                data = r.read()
            open(path, "wb").write(data)
            print(tag, "downloaded", len(data), flush=True)
        except Exception as e:
            print(tag, "ERR", type(e).__name__, e, flush=True)
            continue
    try:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    except Exception as e:
        print(tag, "LOADERR", e, flush=True)
        continue
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        print(f"=== {tag} sheet={ws.title} rows={len(rows)}", flush=True)
        if rows:
            print("HEADER:", rows[0], flush=True)
        for r in rows:
            line = " | ".join("" if c is None else str(c) for c in r)
            if any(k in line for k in KEYS):
                print("HIT:", line[:300], flush=True)
