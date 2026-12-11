import ssl, urllib.request, sys
url = "https://www.sz.gov.cn/attachment/1/1573/1573409/12130039.xlsx"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=120) as r:
        data = r.read()
    open(r"work\alevel_2025_1.xlsx","wb").write(data)
    print("ok", len(data))
except Exception as e:
    print("ERR", type(e).__name__, e)
