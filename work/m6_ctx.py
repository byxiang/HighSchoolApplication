# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
fp = r'C:\Cassie\HighSchoolExam\raw\longgang.html'
h = open(fp, encoding='utf-8', errors='ignore').read()
i = h.find('文博')
print('idx', i, 'len', len(h))
print(h[max(0, i-1200):i+600])
print('=== count post_', h.count('post_'))
