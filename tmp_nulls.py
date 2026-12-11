import json
d=json.load(open("data/facts.json",encoding="utf-8"))
names=["龙城高级","南科大附中","深二高","龙华高级","深二实","人附深","育才一中","翠园东门","深实验光明","新安中学","深外龙华","南头中学"]
for n in names:
    v=d.get(n)
    if v is None:
        print(n,"MISSING KEY"); continue
    nulls=[k for k,x in v.items() if x is None]
    print(n, nulls)
