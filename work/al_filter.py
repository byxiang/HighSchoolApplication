import json
rows=json.load(open(r"C:\Cassie\HighSchoolExam\work\al_rows.json",encoding="utf-8"))
keys=["科学高中","高级中学","中科","省实","广东实验","深圳大学附属","北理莫斯科","明德","华南师范","华附","盐田","华侨","红山","东北师范","东师"]
out=[]
for r in rows[3:]:
    name=r[1] if len(r)>1 else ""
    if any(k in name for k in keys):
        out.append(r)
with open(r"C:\Cassie\HighSchoolExam\work\al_filter.txt","w",encoding="utf-8") as f:
    f.write(f"total matched {len(out)}\n")
    for r in out:
        f.write(" | ".join(f"{i}:{c}" for i,c in enumerate(r))+"\n")
