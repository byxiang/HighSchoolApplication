import json
d=json.load(open("parsed_profiles.json",encoding="utf-8"))
print(type(d), len(d))
if isinstance(d,dict):
    ks=list(d.keys())[:5]; print(ks)
    print(json.dumps(d[ks[0]],ensure_ascii=False)[:800])
else:
    print(json.dumps(d[0],ensure_ascii=False)[:800])
