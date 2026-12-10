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
out = []
for idx in range(27, 34):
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
        line = "".join(t for x, t in sorted(by_y[y])).replace("\n", "")
        if "海湾" in line or "新安" in line:
            out.append("p%d y%.1f %s" % (idx + 1, y, line[:120]))
        if "（2）D" in line or "D 类" in line:
            out.append("TITLE p%d %s" % (idx + 1, line[:80]))
open(r"C:\Cassie\HighSchoolExam\d_rows.txt", "w", encoding="utf-8").write("\n".join(out))
print("done", len(out))
