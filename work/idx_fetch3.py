import urllib.request, re
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
out=[]
for u in ["https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/","https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/"]:
    h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
    t=h.decode("utf-8","ignore")
    links=re.findall(r'href="([^"]*post_\d+\.html)"[^>]*>(.*?)</a>',t,re.S)
    clean=[(l, re.sub(r'<[^>]+>','',x).strip()) for l,x in links]
    out.append(f"== {u} bytes={len(h)} links={len(clean)}")
    out += [a+" ||| "+b for a,b in clean]
open(r"C:\Cassie\HighSchoolExam\work\idx_links.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
