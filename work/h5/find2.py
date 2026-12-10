import re, os, json, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
OUT = r'C:\Cassie\HighSchoolExam\work\h5'
IMGD = os.path.join(OUT, 'img')
os.makedirs(IMGD, exist_ok=True)

PAGES = {
    '深技大附中': ['https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12095522.html'],
    '三高': ['https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12726927.html',
             'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12090901.html'],
    '深外弘知': ['https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12815979.html',
                 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12098289.html'],
    '红岭大鹏': ['https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12726696.html',
                 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12093151.html'],
    '龙华外国语': ['https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12097425.html'],
}

log = {}
for name, urls in PAGES.items():
    info = []
    for i, url in enumerate(urls):
        try:
            h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
        except Exception as e:
            info.append({'url': url, 'err': str(e)})
            continue
        has = '校园食住' in h or '校园食宿' in h
        pat = '(校园食住|校园食宿)[\\s\\S]{0,800}?<img[^>]+src="([^"]+)"'
        found = re.findall(pat, h)
        info.append({'url': url, 'has_shizhu': has, 'imgs': [f[1] for f in found]})
        # download
        for j, f in enumerate(found):
            iu = f[1]
            if not iu.startswith('http'):
                iu = 'https://szeb.sz.gov.cn' + iu
            ext = os.path.splitext(iu)[1] or '.jpg'
            fn = os.path.join(IMGD, '%s_%d_%d%s' % (name, i, j, ext))
            try:
                b = urllib.request.urlopen(urllib.request.Request(iu, headers=UA), timeout=90).read()
                open(fn, 'wb').write(b)
                info[-1].setdefault('saved', []).append({'file': fn, 'bytes': len(b), 'src': iu})
            except Exception as e:
                info[-1].setdefault('saved', []).append({'err': str(e), 'src': iu})
    log[name] = info

json.dump(log, open(os.path.join(OUT, 'log2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(open(os.path.join(OUT, 'log2.json'), encoding='utf-8').read())
