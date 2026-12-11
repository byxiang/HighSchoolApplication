import urllib.parse, urllib.request, time, json
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept":"*/*","Referer":"https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/","Accept-Language":"zh-CN,zh;q=0.9"}
def q(name):
    data={"order":"1","position":"all","text":"","page":"1","pagesize":"20","including_link_doc":"1",
          "sites":"755020","category_id":"187066,187067,187068,187069,187070,187071,187072,187073,187065",
          "json_ext_in":json.dumps({"name":[name]},ensure_ascii=False),"calback":"success"}
    url="https://search.gd.gov.cn/jsonp/sites?"+urllib.parse.urlencode(data)
    return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read().decode("utf-8","ignore")
try:
    r=q("红山中学")
    open(r"C:\Cassie\HighSchoolExam\work\j.txt","w",encoding="utf-8").write(r[:2000])
    print("LEN",len(r))
except Exception as e:
    print("ERR",e)
time.sleep(2)
