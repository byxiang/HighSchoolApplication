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
page = reader.pages[22]
pieces = []


def visitor(text, cm, tm, font_dict, font_size):
    if text.strip():
        pieces.append((round(tm[5], 1), round(tm[4], 1), fix(text)))

page.extract_text(visitor_text=visitor)

hdr = "".join(t for y, x, t in pieces if abs(y - 714.8) < 0.5)
hdr = hdr.replace("\n", "")
print("HEADER LEN", len(hdr))
print(hdr[:600])
print("...")
print(hdr[-400:])
print()
rows = [t for y, x, t in pieces if abs(y - 520.0) < 0.5]
row = "".join(rows).replace("\n", "")
print("ROW:", row)
nums = row.split(" ", 1)[1].split()
print("COUNT", len(nums))
