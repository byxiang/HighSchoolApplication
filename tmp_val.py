import json
d=json.load(open("work/m2_fill.json",encoding="utf-8"))
print(len(d))
f=json.load(open("data/facts.json",encoding="utf-8"))
bad=[]
for it in d:
    cur=f[it["name"]].get(it["field"],"KEY?")
    if cur is not None: bad.append((it["name"],it["field"],cur))
print("nonull-conflicts:",bad)
for it in d: print(it["name"],it["field"],it["value"])
