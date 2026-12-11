import urllib.request, re
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
for u in ["https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/","https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/"]:
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode("utf-8","ignore")
        links=re.findall(r'href="([^"]*content/post_\d+\.html)"',h)
        print(u, len(h), len(links), links[:5])
    except Exception as e:
        print(u,"ERR",e)
