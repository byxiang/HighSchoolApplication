import json
rows=json.load(open(r"C:\Cassie\HighSchoolExam\work\al_rows.json",encoding="utf-8"))
for kw in ["莫斯科","中文大学","港中","明德","师范大学附属","实验中学"]:
    print("=== ",kw)
    for r in rows[3:]:
        n=r[1] if len(r)>1 else ""
        if kw in n: print(" | ".join(r[:3]+[r[4],r[5]]))
