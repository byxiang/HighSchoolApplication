import urllib.parse, urllib.request, json, time
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36","Accept":"*/*","Referer":"https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/"}
variants=[
 {"sites":"755020","text":"红山中学","page":"1","pagesize":"20","order":"1","position":"all"},
 {"sites":"755020","text":"红山中学","page":"1","pagesize":"20","order":"1","position":"all","calback":"success"},
 {"sites":"755020","json_ext_in":json.dumps({"name":["红山中学"]},ensure_ascii=False),"page":"1","pagesize":"20","order":"1","position":"all","calback":"jQuery123"},
]
for i,v in enumerate(variants):
    url="https://search.gd.gov.cn/jsonp/sites?"+urllib.parse.urlencode(v)
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=45).read().decode("utf-8","ignore")
        print(i,"LEN",len(r),r[:200].replace("\n"," "))
    except Exception as e:
        print(i,"ERR",e)
    time.sleep(1)
