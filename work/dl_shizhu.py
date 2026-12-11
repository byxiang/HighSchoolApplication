import urllib.request, os
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
url="https://szeb.sz.gov.cn/img/4/4435/4435355/12729704.jpg"
req=urllib.request.Request(url, headers=UA)
os.makedirs(r"C:\Cassie\HighSchoolExam\work\xq", exist_ok=True)
b=urllib.request.urlopen(req, timeout=90).read()
p=r"C:\Cassie\HighSchoolExam\work\xq\深北莫_2026_shizhu.jpg"
open(p,"wb").write(b)
print(len(b))
