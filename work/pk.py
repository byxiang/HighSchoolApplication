import json
d=json.load(open(r"C:\Cassie\HighSchoolExam\parsed_profiles.json",encoding="utf-8"))
out=[]
out.append(str(type(d)))
if isinstance(d,dict):
    out.append(str(list(d)[:15]))
    k=list(d)[0]
    out.append(json.dumps(d[k],ensure_ascii=False)[:2000])
open(r"C:\Cassie\HighSchoolExam\work\pk.txt","w",encoding="utf-8").write("\n".join(out))
