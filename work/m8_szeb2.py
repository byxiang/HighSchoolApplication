# -*- coding: utf-8 -*-
import json, sys, re, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
      'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/',
      'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
      'X-Requested-With': 'XMLHttpRequest'}

def post(page=1, pagesize=100, jext='{}'):
    p = {'order': 1, 'position': 'all', 'text': '', 'page': page, 'pagesize': pagesize,
         'including_link_doc': 1, 'sites': '755020',
         'category_id': '187066,187067,187068,187069,187070,187071,187072,187073,187065',
         'json_ext_in': jext}
    data = urllib.parse.urlencode(p).encode()
    req = urllib.request.Request('https://search.gd.gov.cn/jsonp/sites?calback=success', data=data, headers=UA)
    b = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'ignore')
    m = re.search(r'^\s*success\((.*)\)\s*;?\s*$', b, re.S)
    js = m.group(1) if m else b
    return json.loads(js)

rows = []
for page in (1, 2, 3):
    try:
        o = post(page)
    except Exception as e:
        print('page', page, 'ERR', e); continue
    print('page', page, 'count', o.get('count'), 'res', len(o.get('results', [])))
    for r in o.get('results', []):
        ext = r.get('json_ext')
        try:
            ext = json.loads(ext) if isinstance(ext, str) else (ext or {})
        except Exception:
            ext = {}
        rows.append({'name': ext.get('name'), 'url': r.get('url'), 'szq': ext.get('szq'),
                     'xxlb': ext.get('xxlb'), 'xxxz': ext.get('xxxz')})
    if len(rows) >= (o.get('count') or 0):
        break

json.dump(rows, open(r'C:\Cassie\HighSchoolExam\work\m8_szeb_schools.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('TOTAL', len(rows))
for r in rows:
    print(r['name'], '|', r['szq'], '|', r['xxlb'], '|', r['url'])
