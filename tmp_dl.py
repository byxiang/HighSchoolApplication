import urllib.request, ssl, os
url="https://szeb.sz.gov.cn/img/4/4445/4445389/12804552.png"
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
try:
    d=urllib.request.urlopen(req, timeout=40, context=ctx).read()
    os.makedirs("tmp_sz",exist_ok=True)
    open("tmp_sz/longcheng_sz.png","wb").write(d)
    print("ok",len(d))
except Exception as e:
    print("ERR",repr(e))
