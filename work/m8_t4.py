# -*- coding: utf-8 -*-
import re, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

cands = [
 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/index.html',
 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/index_1.html',
 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/index.html',
]
allrows = []
for u in cands:
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45).read().decode('utf-8', 'ignore')
        print('OK', u, 'len', len(b))
        if len(b) < 500:
            print('   body:', b[:300].replace('\n', ' '))
            continue
        links = re.findall(r'href="([^"]*post_\d+\.html)"[^>]*>\s*(?:<[^>]+>)*\s*([^<]{0,40})', b)
        print('   links', len(links))
        for l, t in links[:60]:
            print('   ', t.strip(), '|', l)
        allrows += links
    except Exception as e:
        print('ERR', u, e)
open(r'C:\Cassie\HighSchoolExam\work\m8_links.txt', 'w', encoding='utf-8').write(
    '\n'.join('%s\t%s' % (t.strip(), l) for l, t in allrows))
