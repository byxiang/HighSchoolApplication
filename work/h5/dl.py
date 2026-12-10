import os, json, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
OUT = r'C:\Cassie\HighSchoolExam\work\h5'
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)

urls = {
    '二高宝安': ['https://szeb.sz.gov.cn/img/4/4431/4431102/12729756.jpg'],
    '燕川中学': ['https://szeb.sz.gov.cn/img/4/4435/4435243/12729206.jpg'],
    '高级有为': ['https://szeb.sz.gov.cn/img/4/4295/4295331/12099553.png'],
    '罗湖高级': ['https://szeb.sz.gov.cn/img/4/4308/4308691/12090871.jpg'],
    '平冈中学': ['https://szeb.sz.gov.cn/img/4/4446/4446750/12726832.jpg',
                 'https://szeb.sz.gov.cn/img/4/4446/4446751/12726832.jpg'],
    '西乡中学': ['https://szeb.sz.gov.cn/img/4/4435/4435040/12728410.png'],
}

meta = {}
for name, lst in urls.items():
    for i, u in enumerate(lst):
        ext = os.path.splitext(u)[1]
        fn = os.path.join(OUT, 'img', '%s_%d%s' % (name, i, ext))
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
            open(fn, 'wb').write(b)
            meta[fn] = {'url': u, 'bytes': len(b)}
            print(name, i, len(b))
        except Exception as e:
            print(name, i, 'ERR', e)
json.dump(meta, open(os.path.join(OUT, 'img_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
