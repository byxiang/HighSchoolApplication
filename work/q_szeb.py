import json, urllib.parse, urllib.request

def q(name, pagesize=10):
    data = {
        "order": "1", "position": "all", "text": "", "page": "1",
        "pagesize": str(pagesize), "including_link_doc": "1",
        "sites": "755020",
        "category_id": "187066,187067,187068,187069,187070,187071,187072,187073,187065",
        "json_ext_in": json.dumps({"name": [name]}, ensure_ascii=False),
        "calback": "success",
    }
    url = "https://search.gd.gov.cn/jsonp/sites?" + urllib.parse.urlencode(data)
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Referer": "https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/",
    })
    raw = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
    s = raw[raw.find("(")+1: raw.rfind(")")]
    return json.loads(s)

names = ["科学高中龙岗","东校区","中国科学院深圳理工大学","广东实验中学深圳学校","深圳大学附属实验中学","深圳北理莫斯科大学附属实验中学","香港中文大学（深圳）附属明德","华中师范大学龙岗附属中学","盐田高级中学","华侨城高级中学","红山中学","东北师范大学附属中学深圳学校"]
out={}
for n in names:
    try:
        r=q(n)
        out[n]=[{"name": (json.loads(x.get("json_ext") or "{}")).get("name"), "url": x.get("url")} for x in r.get("results",[])]
    except Exception as e:
        out[n]="ERR "+str(e)
open(r"C:\Cassie\HighSchoolExam\work\xq.json","w",encoding="utf-8").write(json.dumps(out,ensure_ascii=False,indent=1))
print("ok")
