import urllib.request, ssl
from PIL import Image
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
req=urllib.request.Request("https://szeb.sz.gov.cn/img/4/4296/4296075/12098920.jpg", headers={"User-Agent":"Mozilla/5.0"})
d=urllib.request.urlopen(req,timeout=60,context=ctx).read()
open("tmp_sz/s2g_raw","wb").write(d)
im=Image.open("tmp_sz/s2g_raw").convert("RGB"); W,H=im.size
n=4 if H>5200 else 3
for i in range(n):
    im.crop((0,int(H*i/n),W,int(H*(i+1)/n))).save(f"tmp_sz/s2g_{i}.jpg",quality=78)
print("ok",W,H,n)
