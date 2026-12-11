import json, hashlib, urllib.request
rows=json.load(open(r"C:\Cassie\HighSchoolExam\work\al_rows.json",encoding="utf-8"))
out=[]
for kw in ["三十三","三十四","明德","北理"]:
    out.append("=== "+kw)
    for r in rows[3:]:
        if kw in "".join(r): out.append(" | ".join(r))
# hash local file
p=r"C:\Cassie\HighSchoolExam\data\a_level_2025.xlsx"
h=hashlib.sha256(open(p,"rb").read()).hexdigest()
out.append("LOCAL "+h+" size="+str(len(open(p,"rb").read())))
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
for url in ["https://www.sz.gov.cn/attachment/1/1611/1611615/12297211.xlsx"]:
    try:
        b=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=90).read()
        out.append(f"DL {url} size={len(b)} sha={hashlib.sha256(b).hexdigest()}")
    except Exception as e:
        out.append(f"DL {url} ERR {e}")
open(r"C:\Cassie\HighSchoolExam\work\al_chk.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
