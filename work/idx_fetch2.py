import urllib.request
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
u="https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/"
r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)
print(r.status, r.geturl())
print(r.read().decode("utf-8","ignore"))
