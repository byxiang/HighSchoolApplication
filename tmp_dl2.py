import urllib.request, ssl, os
from PIL import Image
os.makedirs("tmp_sz",exist_ok=True)
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
base="https://szeb.sz.gov.cn"
targets={
 "nkdfz":"/img/4/4429/4429106/12725590.png",
 "lhgj":"/img/4/4446/4446465/12810085.jpg",
 "s2sy":"/img/4/4429/4429231/12725612.jpg",
 "rfsz":"/img/4/4429/4429675/12726849.jpg",
 "sygb":"/img/4/4435/4435404/12729732.jpg",
 "swlh":"/img/4/4435/4435863/12730519.jpg",
}
for k,p in targets.items():
    try:
        req=urllib.request.Request(base+p, headers={"User-Agent":"Mozilla/5.0"})
        d=urllib.request.urlopen(req,timeout=60,context=ctx).read()
        f=f"tmp_sz/{k}_raw"
        open(f,"wb").write(d)
        im=Image.open(f).convert("RGB")
        W,H=im.size
        n=4 if H>5200 else 3
        for i in range(n):
            top=int(H*i/n); bot=int(H*(i+1)/n)
            im.crop((0,top,W,bot)).save(f"tmp_sz/{k}_{i}.jpg",quality=78)
        print(k,"ok",W,H,n)
    except Exception as e:
        print(k,"ERR",repr(e))
