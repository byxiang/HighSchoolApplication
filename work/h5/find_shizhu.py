import re, os, json, sys, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
OUT = r'C:\Cassie\HighSchoolExam\work\h5'

PAGES = {
    '二高宝安': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12729756.html',
    '燕川中学': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12729206.html',
    '高级有为': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12099553.html',
    '罗湖高级': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12090871.html',
    '平冈中学': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12726832.html',
    '西乡中学': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12728410.html',
    '龙华外国语': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12097425.html',
}

if len(sys.argv) > 1:
    PAGES = json.load(open(sys.argv[1], encoding='utf-8'))

res = {}
for name, url in PAGES.items():
    try:
        h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
    except Exception as e:
        res[name] = {'page': url, 'err': str(e)}
        continue
    open(os.path.join(OUT, 'p_' + name + '.html'), 'w', encoding='utf-8').write(h)
    # find blocks: heading text then following img
    imgs = re.findall(r'(校园食住|校园食宿)[\s\S]{0,600}?<img[^>]+src="([^"]+)"', h)
    if not imgs:
        imgs2 = re.findall(r'<img[^>]+src="([^"]+)"[^>]*>', h)
        res[name] = {'page': url, 'all_imgs': imgs2[:20]}
    else:
        res[name] = {'page': url, 'shizhu': imgs}

print(json.dumps(res, ensure_ascii=False, indent=1))
json.dump(res, open(os.path.join(OUT, 'shizhu_urls.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
