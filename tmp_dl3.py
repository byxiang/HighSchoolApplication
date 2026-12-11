import urllib.request, ssl, os
from PIL import Image
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
base="https://szeb.sz.gov.cn"
targets={"nantou":"/img/4/4434/4434987/12728188.png","xinan":"/img/4/4291/4291577/12102661.jpg"}
for k,p in targets.items():
    try:
        req=urllib.request.Request(base+p, headers={"User-Agent":"Mozilla/5.0"})
        d=urllib.request.urlopen(req,timeout=60,context=ctx).read()
        f=f"tmp_sz/{k}_raw"; open(f,"wb").write(d)
        im=Image.open(f).convert("RGB"); W,H=im.size
        n=4 if H>5200 else 3
        for i in range(n):
            im.crop((0,int(H*i/n),W,int(H*(i+1)/n))).save(f"tmp_sz/{k}_{i}.jpg",quality=78)
        print(k,"ok",W,H,n)
    except Exception as e: print(k,"ERR",repr(e))
