import sys, urllib.parse, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
      'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'}
params = {
    'order': 1, 'position': 'all', 'text': '', 'page': 1, 'pagesize': 20,
    'including_link_doc': 1, 'sites': '755020',
    'category_id': '187066,187067,187068,187069,187070,187071,187072,187073,187065',
    'json_ext_in': '{}',
}
qs = urllib.parse.urlencode(params)
url = 'https://search.gd.gov.cn/jsonp/sites?calback=success&' + qs
b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
open(r'C:\Cassie\HighSchoolExam\work\h5\probe1.txt', 'wb').write(b)
print(len(b))

data = urllib.parse.urlencode(params).encode()
req = urllib.request.Request('https://search.gd.gov.cn/jsonp/sites?calback=success', data=data,
                             headers=dict(UA, **{'Content-Type': 'application/x-www-form-urlencoded'}))
try:
    b2 = urllib.request.urlopen(req, timeout=60).read()
    open(r'C:\Cassie\HighSchoolExam\work\h5\probe2.txt', 'wb').write(b2)
    print('post', len(b2))
except Exception as e:
    print('post err', e)
