# -*- coding: utf-8 -*-
import re, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

cands = [
 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/index.html',
 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/index.html',
 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/mbgz/index.html',
 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/zz/index.html',
]
for u in cands:
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45).read().decode('utf-8', 'ignore')
        links = re.findall(r'href="([^"]*post_\d+\.html)"[^>]*>([^<]{0,40})', b)
        print('OK', u, len(b), 'links', len(links))
        for l, t in links[:25]:
            print('   ', t.strip(), '|', l)
    except Exception as e:
        print('ERR', u, e)
