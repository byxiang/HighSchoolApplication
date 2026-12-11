# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding='utf-8')
h = open(r'C:\Cassie\HighSchoolExam\work\h5\idx2026.html', encoding='utf-8', errors='ignore').read()
print('len', len(h))
links = re.findall(r'<a[^>]+href="([^"]+)"[^>]*>([^<]{2,60})</a>', h)
print('links', len(links))
for u, t in links:
    if 'post_' in u or 'content' in u:
        print(t.strip(), '|', u)
