import sys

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
page = reader.pages[20]
pieces = []


def visitor(text, cm, tm, font_dict, font_size):
    if not text.strip():
        return
    pieces.append((round(tm[4], 1), round(tm[5], 1), round(tm[0], 2), round(tm[1], 2), fix(text)))


page.extract_text(visitor_text=visitor)
rot = [p for p in pieces if abs(p[3]) > 0.5 and abs(p[2]) < 0.5]
print("rotated pieces", len(rot))
for p in rot[:12]:
    print(p)
print("ys of rotated", sorted({p[1] for p in rot})[:10], sorted({p[1] for p in rot})[-3:])
print("xs range", min(p[0] for p in rot), max(p[0] for p in rot))
