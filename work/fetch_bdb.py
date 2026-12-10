import urllib.request, re, sys
url = 'https://sz.bendibao.com/edu/2026812/1010046.shtm'
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml',
    'Accept-Language': 'zh-CN,zh;q=0.9',
})
try:
    r = urllib.request.urlopen(req, timeout=40)
    data = r.read()
    print('status', r.status, 'len', len(data))
    enc = 'utf-8'
    txt = data.decode(enc, 'ignore')
    open('work/bendibao.htm', 'w', encoding='utf-8').write(txt)
    for kw in ['龙华高级', '省实', '中科附高', '人大附', '实验光明', 'D类']:
        for m in re.finditer(kw, txt):
            print(kw, '->', re.sub(r'<[^>]+>', '|', txt[max(0, m.start()-200):m.start()+300]).replace('\n', ' ')[:500])
            break
except Exception as e:
    print('ERR', e)
