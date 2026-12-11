import urllib.parse, urllib.request
data = {
    "order": "1", "position": "all", "text": "", "page": "1",
    "pagesize": "3", "including_link_doc": "1",
    "sites": "755020",
    "category_id": "187066,187067,187068,187069,187070,187071,187072,187073,187065",
    "json_ext_in": '{"name":["红山中学"]}',
    "calback": "success",
}
url = "https://search.gd.gov.cn/jsonp/sites?" + urllib.parse.urlencode(data)
req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0","Referer":"https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/"})
raw = urllib.request.urlopen(req, timeout=60).read().decode("utf-8","ignore")
open(r"C:\Cassie\HighSchoolExam\work\rawjsonp.txt","w",encoding="utf-8").write(raw)
print(len(raw))
