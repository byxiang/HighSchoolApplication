import ssl, urllib.request, os

URLS = {
    "2025b": "https://www.sz.gov.cn/attachment/1/1611/1611615/12297211.xlsx",
    "2025b_http": "http://www.sz.gov.cn/attachment/1/1611/1611615/12297211.xlsx",
    "amr": "http://amr.sz.gov.cn/attachment/1/1611/1611615/12297211.xlsx",
}

def try_dl(name, url, ciphers=None):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    except Exception:
        pass
    if ciphers:
        try:
            ctx.set_ciphers(ciphers)
        except Exception as e:
            print(name, "cipher-err", e, flush=True)
            return None
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            data = r.read()
        print(name, "OK", len(data), data[:4], flush=True)
        return data
    except Exception as e:
        print(name, "ERR", type(e).__name__, e, flush=True)
        return None

d = try_dl("2025b", URLS["2025b"])
if not d:
    d = try_dl("2025b_tls12_rsa", URLS["2025b"], "AES256-GCM-SHA384:AES128-GCM-SHA256:AES256-SHA256")
if not d:
    d = try_dl("2025b_http", URLS["2025b_http"])
if not d:
    d = try_dl("2025b_amr", URLS["amr"])

if d:
    os.makedirs(r"C:\Cassie\HighSchoolExam\work\al", exist_ok=True)
    open(r"C:\Cassie\HighSchoolExam\work\al\2025b.xlsx", "wb").write(d)
    print("saved")
