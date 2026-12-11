# -*- coding: utf-8 -*-
import json, sys, urllib.parse, urllib.request, re
sys.stdout.reconfigure(encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
      'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'}

def q(text, pagesize=50):
    p = {'order': 1, 'position': 'all', 'text': text, 'page': 1, 'pagesize': pagesize,
         'including_link_doc': 1, 'sites': '755020',
         'category_id': '187066,187067,187068,187069,187070,187071,187072,187073,187065',
         'json_ext_in': '{}'}
    url = 'https://search.gd.gov.cn/jsonp/sites?calback=success&' + urllib.parse.urlencode(p)
    b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
    m = re.search(r'^\s*success\((.*)\)\s*;?\s*$', b, re.S)
    js = m.group(1) if m else b
    return json.loads(js)

names = ["盐港中学","明远高中","平湖外国语","崇文高中","龙岗区第二高级中学","艺术高中",
         "深汕实验","科技高中","实验高中","曙光中学","美术学校","布吉中学","数理高中",
         "创新高级","行知职业技术","第三高级中学"]
for n in names:
    try:
        o = q(n)
        res = o.get('results', [])
        print("=====", n, "count", o.get('count'), "res", len(res))
        for r in res[:8]:
            ext = r.get('json_ext')
            try:
                ext = json.loads(ext) if isinstance(ext, str) else (ext or {})
            except Exception:
                ext = {}
            print("   ", ext.get('name'), "|", r.get('url'))
    except Exception as e:
        print("=====", n, "ERR", e)
