import sys

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader


def fix(s):
    try:
        return s.encode("gbk").decode("utf-8")
    except Exception:
        return s


reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")
page = reader.pages[22]
pieces = []


def visitor(text, cm, tm, font_dict, font_size):
    pieces.append((round(tm[4], 1), round(tm[5], 1), len(text), fix(text)[:30]))

page.extract_text(visitor_text=visitor)
ne = [p for p in pieces if p[2] > 0]
print("total", len(pieces), "nonempty", len(ne))
for p in ne[:30]:
    print(p)
hits = [p for p in pieces if "海湾" in p[3]]
print("hits", hits)
