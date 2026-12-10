import re, sys, json, os, urllib.parse, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
      'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'}
OUT = r'C:\Cassie\HighSchoolExam\work\h5'

rows = []
for page in (1, 2, 3):
    params = {
        'order': 1, 'position': 'all', 'text': '', 'page': page, 'pagesize': 100,
        'including_link_doc': 1, 'sites': '755020',
        'category_id': '187066,187067,187068,187069,187070,187071,187072,187073,187065',
        'json_ext_in': '{}',
    }
    qs = urllib.parse.urlencode(params)
    req = urllib.request.Request('https://search.gd.gov.cn/jsonp/sites?calback=success&' + qs, headers=UA)
    b = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'ignore')
    m = re.search(r'^\s*success\((.*)\)\s*;?\s*$', b, re.S)
    js = m.group(1) if m else b
    try:
        obj = json.loads(js)
    except Exception as e:
        open(os.path.join(OUT, 'raw_page%d.txt' % page), 'w', encoding='utf-8').write(b)
        print('parse fail page', page, len(b), e)
        continue
    print('page', page, 'count', obj.get('count'), 'results', len(obj.get('results', [])))
    for r in obj.get('results', []):
        ext = r.get('json_ext')
        try:
            ext = json.loads(ext) if isinstance(ext, str) else (ext or {})
        except Exception:
            ext = {}
        rows.append({'name': ext.get('name'), 'url': r.get('url'), 'szq': ext.get('szq'),
                     'xxxz': ext.get('xxxz'), 'xxlb': ext.get('xxlb'), 'id': r.get('id')})

open(os.path.join(OUT, 'szeb_schools.json'), 'w', encoding='utf-8').write(
    json.dumps(rows, ensure_ascii=False, indent=1))
print('total', len(rows))
