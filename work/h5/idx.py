import re, sys, json, os
sys.path.insert(0, r'C:\Cassie\HighSchoolExam\work\h5')
from fetch import get, text, OUT

s = text(get('https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/'))
open(os.path.join(OUT, 'idx2026.html'), 'w', encoding='utf-8').write(s)

lines = []
links = re.findall(r'<a[^>]+href="([^"]+)"[^>]*>\s*([^<]{2,80}?)\s*</a>', s)
for h, t in links:
    lines.append(t.strip() + '\t' + h)
open(os.path.join(OUT, 'idx2026_links.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
print('links', len(lines))
