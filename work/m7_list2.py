import re, json, os, urllib.parse, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
      'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'}
OUT = r'C:\Cassie\HighSchoolExam\work'
CAT = '187066,187067,187068,187069,187070,187071,187072,187073,187065'

rows = []
for page in (1, 2, 3, 4, 5, 6, 7, 8):
    data = urllib.parse.urlencode({
        'order': 1, 'position': 'all', 'text': '', 'page': page, 'pagesize': 100,
        'including_link_doc': 1, 'sites': '755020',
        'category_id': CAT, 'json_ext_in': '{}',
    }).encode()
    req = urllib.request.Request('https://search.gd.gov.cn/jsonp/sites?calback=success',
                                 data=data, headers=UA)
    try:
        b = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'ignore')
    except Exception as e:
        print('page', page, 'ERR', e)
        continue
    m = re.search(r'^\s*success\((.*)\)\s*;?\s*$', b, re.S)
    js = m.group(1) if m else b
    try:
        obj = json.loads(js)
    except Exception as e:
        print('parse fail page', page, len(b), str(b)[:200], e)
        continue
    res = obj.get('results', [])
    print('page', page, 'count', obj.get('count'), 'results', len(res))
    if not res:
        break
    for r in res:
        ext = r.get('json_ext')
        try:
            ext = json.loads(ext) if isinstance(ext, str) else (ext or {})
        except Exception:
            ext = {}
        rows.append({'name': ext.get('name'), 'url': r.get('url'), 'szq': ext.get('szq'),
                     'xxxz': ext.get('xxxz'), 'xxlb': ext.get('xxlb'), 'id': r.get('id')})

print('total', len(rows))
json.dump(rows, open(os.path.join(OUT, 'm7_schools26.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
