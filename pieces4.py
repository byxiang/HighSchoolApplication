import sys

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader


def fix(s):
    try:
        return s.encode("gbk").decode("utf-8")
    except Exception:
        return s


reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")
page = reader.pages[21]
pieces = []


def visitor(text, cm, tm, font_dict, font_size):
    pieces.append((round(tm[4], 1), round(tm[5], 1), len(text), fix(text)[:40]))


page.extract_text(visitor_text=visitor)
for p in pieces:
    print(p)
print("total", len(pieces))
