import urllib.request, os
os.makedirs('work/dimg', exist_ok=True)
urls = [
 'https://n.sinaimg.cn/spider20260726/666/w1064h1202/20260726/c6ba-df9fdbf9770e72000efb70759b6aec4d.png',
 'https://n.sinaimg.cn/spider20260726/632/w1066h1166/20260726/b369-214e05ceb69347a2341696b1f7b9bdea.png',
 'https://n.sinaimg.cn/spider20260726/646/w1061h1185/20260726/8a8a-e1fca94929e3b82a6ea632575324a84b.png',
 'https://n.sinaimg.cn/spider20260726/690/w1067h1223/20260726/3e3c-7a69e7a793faee0a7cbace199cf45df1.png',
 'https://n.sinaimg.cn/spider20260726/657/w1067h1190/20260726/438f-6e098994410aa41e9a547b472f3fc195.png',
 'https://n.sinaimg.cn/spider20260726/651/w1066h1185/20260726/0250-a13958b0752467a834aa5faea5ac27c8.png',
 'https://n.sinaimg.cn/spider20260726/669/w1072h1197/20260726/53f8-fe53e63c82071920d9d2fa3c993ef3f9.png',
 'https://n.sinaimg.cn/spider20260726/691/w1067h1224/20260726/7881-e1178fc54f16d72ffba6b59ccf768572.png',
 'https://n.sinaimg.cn/spider20260726/352/w1061h891/20260726/4e27-cb68f82b4c7d47dec0515fff4e9ae251.png',
]
req = lambda u: urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
for i, u in enumerate(urls, 1):
    try:
        d = urllib.request.urlopen(req(u), timeout=40).read()
        p = f'work/dimg/d{i}.png'
        open(p, 'wb').write(d)
        print(p, len(d))
    except Exception as e:
        print('ERR', i, e)
