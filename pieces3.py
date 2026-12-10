import sys

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader


def fix(s):
    try:
        return s.encode("gbk").decode("utf-8")
    except Exception:
        return s


reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")

for pidx in (20, 21):
    page = reader.pages[pidx]
    pieces = []

    def visitor(text, cm, tm, font_dict, font_size):
        if not text.strip():
            return
        pieces.append((round(tm[4], 1), round(tm[5], 1), fix(text)))

    page.extract_text(visitor_text=visitor)
    print("==== page", pidx + 1, "pieces", len(pieces))
    ys = sorted({p[1] for p in pieces})
    print("top ys:", ys[-8:])
    band = [p for p in pieces if abs(p[1] - ys[-1]) < 1]
    band.sort()
    print("band count", len(band))
    print([p[2] for p in band][:40])
    # find row containing 海湾
    hits = [p for p in pieces if "海湾" in p[2]]
    print("hits", hits[:5])
    if hits:
        y0 = hits[0][1]
        row = [p for p in pieces if abs(p[1] - y0) < 2]
        row.sort()
        print("row len", len(row), "y", y0)
        print([(p[0], p[2]) for p in row][:20])
