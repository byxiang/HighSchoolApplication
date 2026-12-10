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


def page_pieces(idx):
    page = reader.pages[idx]
    pieces = []

    def visitor(text, cm, tm, font_dict, font_size):
        if text.strip():
            pieces.append((round(tm[5], 1), round(tm[4], 1), fix(text)))

    page.extract_text(visitor_text=visitor)
    return pieces


pieces = page_pieces(22)
hdr = "".join(t for y, x, t in pieces if abs(y - 714.8) < 0.5).replace("\n", "")
row = "".join(t for y, x, t in pieces if abs(y - 520.0) < 0.5).replace("\n", "")
nums = row.split(" ", 1)[1].split()

marker = "（һ）"
print("marker count", hdr.count(marker))
parts = hdr.split(marker)
names = [p for p in parts if p]
print("names", len(names), "nums", len(nums))

lines = []
for i, nm in enumerate(names):
    val = nums[i] if i < len(nums) else "?"
    lines.append("%02d\t%s\t%s" % (i, nm, val))
with open(r"C:\Cassie\HighSchoolExam\mapping.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("written")
