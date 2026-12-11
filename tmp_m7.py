import json
d=json.load(open("data/facts.json",encoding="utf-8"))
names=["深外理工","深外博雅","坪山高级","观澜中学","龙华中学","益新中学","深一职","聚龙科中","光明中学","启元中学","横岗高级","沙井中学"]
F=["aLevel","selfRun","variety","cap","capKind","night","elev","wash","smart","ac","bath"]
for n in names:
    v=d[n]
    nulls=[f for f in F if v.get(f) is None]
    print(n, nulls)
