import json,io
for f in ["data/final_raw.json","data/review_raw.json","data/quota_ac.json","data/nanhai_ac.json"]:
    d=json.load(open(f,encoding="utf-8"))
    print("==",f,type(d))
    if isinstance(d,dict):
        ks=list(d.keys())[:8]; print("keys",ks)
        k=ks[0]; v=d[k]; print("sample type",type(v)); 
        s=json.dumps(v,ensure_ascii=False)[:600]; print(s)
    else:
        print(len(d)); print(json.dumps(d[0],ensure_ascii=False)[:600])
