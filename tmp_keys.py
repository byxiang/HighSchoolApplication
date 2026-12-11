import json,io
d=json.load(open("parsed_profiles.json",encoding="utf-8"))
f=io.open("tmp_keys.txt","w",encoding="utf-8")
for k in d: f.write(k+"\n")
f.close()
