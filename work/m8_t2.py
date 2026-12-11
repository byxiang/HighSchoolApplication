# -*- coding: utf-8 -*-
import json, sys, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36',
      'Accept': '*/*',
      'Accept-Language': 'zh-CN,zh;q=0.9',
      'Referer': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'}

p = {'order': 1, 'position': 'all', 'text': '', 'page': 1, 'pagesize': 5,
     'including_link_doc': 1, 'sites': '755020',
     'category_id': '187066,187067,187068,187069,187070,187071,187072,187073,187065',
     'json_ext_in': '{}'}
url = 'https://search.gd.gov.cn/jsonp/sites?calback=success&' + urllib.parse.urlencode(p)
print('URL', url)
try:
    b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
    print('LEN', len(b))
    print(b[:1200])
except Exception as e:
    print('ERR', e)
