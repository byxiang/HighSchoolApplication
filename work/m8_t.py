# -*- coding: utf-8 -*-
import json, sys, re, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'}

def g(jext, size=20, page=1):
    p = {'order': 1, 'position': 'all', 'text': '', 'page': page, 'pagesize': size,
         'including_link_doc': 1, 'sites': '755020',
         'category_id': '187066,187067,187068,187069,187070,187071,187072,187073,187065',
         'json_ext_in': jext}
    url = 'https://search.gd.gov.cn/jsonp/sites?calback=success&' + urllib.parse.urlencode(p)
    b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
    m = re.search(r'^\s*success\((.*)\)\s*;?\s*$', b, re.S)
    js = m.group(1) if m else b
    return json.loads(js)

for j in ['{}', '{"name":["平冈中学"]}']:
    o = g(j)
    print(j, 'count', o.get('count'), 'res', len(o.get('results', [])))
    for r in o.get('results', [])[:6]:
        e = r.get('json_ext')
        e = json.loads(e) if isinstance(e, str) else (e or {})
        print('  ', e.get('name'), '|', r.get('url'))
