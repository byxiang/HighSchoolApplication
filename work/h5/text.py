import re, os, json, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
OUT = r'C:\Cassie\HighSchoolExam\work\h5'

PAGES = {
    '深技大附中': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12095522.html',
    '罗湖高级': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12090871.html',
    '燕川中学': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12729206.html',
    '高级有为': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12099553.html',
    '深外弘知': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12815979.html',
    '三高': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12726927.html',
    '西浦高中': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12093880.html',
    '平冈中学': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12726832.html',
    '二高宝安': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12729756.html',
    '红岭大鹏': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12726696.html',
    '龙华外国语': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs/gbpg/content/post_12097425.html',
    '西乡中学': 'https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12728410.html',
}

def clean(h):
    h = re.sub(r'<script[\s\S]*?</script>', ' ', h, flags=re.I)
    h = re.sub(r'<style[\s\S]*?</style>', ' ', h, flags=re.I)
    h = re.sub(r'<br\s*/?>', '\n', h, flags=re.I)
    h = re.sub(r'</(p|div|li|h\d|tr)>', '\n', h, flags=re.I)
    h = re.sub(r'<[^>]+>', '', h)
    h = h.replace('&nbsp;', ' ').replace('&gt;', '>').replace('&lt;', '<').replace('&amp;', '&')
    lines = [l.strip() for l in h.split('\n')]
    return [l for l in lines if l]

out = {}
for name, url in PAGES.items():
    try:
        h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
    except Exception as e:
        out[name] = ['ERR ' + str(e)]
        continue
    lines = clean(h)
    try:
        i = next(k for k, l in enumerate(lines) if '校园食住' in l or '校园食宿' in l)
    except StopIteration:
        i = 0
    seg = lines[i:i + 60]
    out[name] = seg

open(os.path.join(OUT, 'shizhu_text.txt'), 'w', encoding='utf-8').write(
    '\n\n'.join('#### ' + k + '\n' + '\n'.join(v) for k, v in out.items()))
print('done')
