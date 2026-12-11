import json
d=json.load(open("parsed_profiles.json",encoding="utf-8"))
out=[]
for k,v in d.items():
    out.append("### "+k)
    for f in ["y","addr","dorm","canteen","scale","src"]:
        if f in v: out.append(f+": "+str(v[f]))
    out.append("")
open("tmp_profiles.txt","w",encoding="utf-8").write("\n".join(out))
print("ok",len(d))
