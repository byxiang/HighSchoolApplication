import json, urllib.parse, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
      'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'}

def call(base, **kw):
    p = {'order': 1, 'position': 'all', 'text': '', 'page': 1, 'pagesize': 20,
         'including_link_doc': 1}
    p.update(kw)
    url = base + '?' + urllib.parse.urlencode(p)
    try:
        b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        return len(b), b.decode('utf-8', 'ignore')[:300]
    except Exception as e:
        return 'ERR', str(e)

variants = [
    ('no cat', dict(sites='755020')),
    ('with cat only', dict(sites='755020', category_id='187066')),
    ('all cat', dict(sites='755020', category_id='187066,187067,187068,187069,187070,187071,187072,187073,187065')),
    ('kw', dict(sites='755020', text='第三高级中学')),
]
for name, kw in variants:
    print(name, call('https://search.gd.gov.cn/jsonp/sites?calback=success', **kw))
