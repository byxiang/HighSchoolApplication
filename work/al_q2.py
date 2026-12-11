import json
rows=json.load(open(r"C:\Cassie\HighSchoolExam\work\al_rows.json",encoding="utf-8"))
kws=["华中师范","园山","广达","梅东","明德高级","附属实验中学","港中","第二十二"]
out=[]
for kw in kws:
    out.append("=== "+kw)
    for r in rows[3:]:
        if kw in "".join(r): out.append(" | ".join(r))
open(r"C:\Cassie\HighSchoolExam\work\al_q2.txt","w",encoding="utf-8").write("\n".join(out))
