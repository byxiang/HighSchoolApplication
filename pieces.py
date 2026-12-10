import sys

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader

reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")

idx = 20
page = reader.pages[idx]
pieces = []


def visitor(text, cm, tm, font_dict, font_size):
    x = tm[4]
    y = tm[5]
    a, b, c, d = tm[0], tm[1], tm[2], tm[3]
    pieces.append((round(y, 1), round(x, 1), round(a, 2), round(b, 2), text))


page.extract_text(visitor_text=visitor)
with open(r"C:\Cassie\HighSchoolExam\pieces21.txt", "w", encoding="utf-8") as f:
    for p in pieces:
        f.write(repr(p) + "\n")
print("pieces", len(pieces))
ys = sorted({p[0] for p in pieces})
print("distinct y", len(ys), ys[:5], ys[-5:])
