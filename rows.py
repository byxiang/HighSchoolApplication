import sys
from collections import defaultdict

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader


def fix(s):
    try:
        return s.encode("gbk").decode("utf-8")
    except Exception:
        out = []
        for ch in s:
            try:
                out.append(ch.encode("gbk").decode("utf-8"))
            except Exception:
                out.append(ch)
        return "".join(out)


reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")

rows = []
for idx in range(20, 27):
    page = reader.pages[idx]
    pieces = []

    def visitor(text, cm, tm, font_dict, font_size):
        if text.strip():
            pieces.append((round(tm[5], 1), round(tm[4], 1), fix(text)))

    page.extract_text(visitor_text=visitor)
    by_y = defaultdict(list)
    for y, x, t in pieces:
        by_y[y].append((x, t))
    for y in sorted(by_y, reverse=True):
        parts = sorted(by_y[y])
        line = "".join(t for x, t in parts).replace("\n", "")
        if " " in line and any(c.isdigit() for c in line):
            rows.append((idx + 1, y, line))

out = []
for pid, y, line in rows:
    out.append("%02d\t%.1f\t%s" % (pid, y, line))
with open(r"C:\Cassie\HighSchoolExam\rows_ac.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print("rows", len(rows))
