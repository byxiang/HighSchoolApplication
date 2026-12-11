import json
d=json.load(open("parsed_profiles.json",encoding="utf-8"))
kw=["龙城","南科大","第二高级","龙华高级","第二实验","人大附","育才","翠园","实验学校","新安","外国语学校（龙华","南头"]
out=[]
for k,v in d.items():
    if any(x in k for x in kw):
        out.append("### "+k)
        for f in ["y","addr","dorm","canteen","scale","src"]:
            if f in v: out.append(f+": "+str(v[f]))
        out.append("")
open("tmp_prof12.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
