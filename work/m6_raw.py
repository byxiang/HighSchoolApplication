# -*- coding: utf-8 -*-
import re, sys, glob, os
sys.stdout.reconfigure(encoding='utf-8')

names = ['文博', '福海', '北京大学附属', '光明区高级中学', '致理', '第七高级', '至臻', '致远', '明理', '卓越', '石岩外国语', '龙华科技实验']
base = r'C:\Cassie\HighSchoolExam\raw'
for fp in sorted(glob.glob(os.path.join(base, '*.html'))):
    h = open(fp, encoding='utf-8', errors='ignore').read()
    found = [n for n in names if n in h]
    if found:
        print(os.path.basename(fp), found)
        for n in found:
            for m in re.finditer(n, h):
                seg = h[max(0, m.start()-600):m.start()+300]
                links = re.findall(r'href="([^"]*post_\d+\.html)"', seg)
                if links:
                    print('   ', n, '->', links[-3:])
                break
