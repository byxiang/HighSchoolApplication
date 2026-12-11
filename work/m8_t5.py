# -*- coding: utf-8 -*-
import re, sys, os, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
OUT = r'C:\Cassie\HighSchoolExam\work\m8img'
os.makedirs(OUT, exist_ok=True)

PAGES = {
 '盐港中学': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12091721.html',
}
for name, url in PAGES.items():
    try:
        h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
    except Exception as e:
        print(name, 'ERR', e); continue
    open(os.path.join(OUT, 'p_%s.html' % name), 'w', encoding='utf-8').write(h)
    print('==', name, url, 'len', len(h))
    blocks = re.findall(r'tabTit[^>]*>\s*<span[^>]*>([^<]{1,20})</span>[\s\S]{0,800}?<img[^>]+src="([^"]+)"', h)
    for t, s in blocks:
        print('   TAB', t.strip(), '->', s)
    if not blocks:
        print('   imgs:', re.findall(r'<img[^>]+src="([^"]+)"', h)[:20])
