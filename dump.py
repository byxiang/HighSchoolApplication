import sys

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader

reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")
pages = [(i + 1, p.extract_text() or "") for i, p in enumerate(reader.pages)]
with open(r"C:\Cassie\HighSchoolExam\guide_raw.txt", "w", encoding="utf-8") as f:
    for n, t in pages:
        f.write("\n=====PAGE %d=====\n" % n)
        f.write(t)
print("pages", len(pages))
for n, t in pages:
    if "海湾" in t:
        print("海湾 on page", n, t.count("海湾"))
for n, t in pages[:1]:
    pass
