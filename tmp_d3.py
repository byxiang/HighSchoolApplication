import json,io
d=json.load(open("parsed_profiles.json",encoding="utf-8"))
want=["南方科技大学附属中学","深实验光明部","深圳外国语学校龙华高中部"]
out=[]
for k in want:
    v=d[k]; out.append("### "+k)
    for f in ["y","addr","dorm","canteen","scale","src"]:
        if f in v: out.append(f+": "+str(v[f]))
    out.append("")
io.open("tmp_prof3.txt","w",encoding="utf-8").write("\n".join(out))
