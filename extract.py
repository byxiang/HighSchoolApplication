import sys

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader

reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")
page = reader.pages[20]
t = page.extract_text()
print("codes:", [hex(ord(c)) for c in t[:10]])
b = bytes((ord(c) & 0xFF) for c in t if ord(c) < 256)
for enc in ("gbk", "gb18030", "big5"):
    try:
        print(enc, "->", b.decode(enc)[:200])
    except Exception as e:
        print(enc, "ERR", e)
