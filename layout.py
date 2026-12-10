import sys

sys.path.insert(0, r"C:\Cassie\HighSchoolExam\pylibs")
from pypdf import PdfReader

reader = PdfReader(r"C:\Cassie\HighSchoolExam\guide2026.pdf")
for idx in (20, 21):
    p = reader.pages[idx]
    try:
        t = p.extract_text(extraction_mode="layout")
    except Exception as e:
        t = "ERR " + str(e)
    print("=====PAGE", idx + 1, "chars", len(t))
    print(t[:2500])
    print()
