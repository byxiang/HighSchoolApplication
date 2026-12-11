import urllib.request, re
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
cands=["https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/index.html",
       "https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/index.html",
       "https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/index.html",
       "https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/index.html"]
out=[]
for u in cands:
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=45).read()
        t=h.decode("utf-8","ignore")
        links=re.findall(r'href="([^"]*post_\d+\.html)"',t)
        out.append(f"{u} bytes={len(h)} links={len(links)} {links[:3]}")
    except Exception as e:
        out.append(f"{u} ERR {e}")
open(r"C:\Cassie\HighSchoolExam\work\idx2.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
