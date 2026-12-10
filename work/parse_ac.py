# -*- coding: utf-8 -*-
"""Parse 附件3 名额分配招生计划分配情况表 per page from guide.txt, verify alignment."""
import re, sys, json
sys.stdout.reconfigure(encoding="utf-8")

txt = open(r"C:\Cassie\HighSchoolExam\data\guide.txt", encoding="utf-8").read()
pages = re.split(r"===== PAGE (\d+) \(obj (\d+)\) =====", txt)
# pages: [pre, num, obj, body, num, obj, body, ...]
chunks = []
for k in range(1, len(pages), 3):
    chunks.append((int(pages[k]), pages[k+2]))

def table_pages(marker):
    return [(n, b) for n, b in chunks if marker in b.split("\n")[0] or (marker in b and b.count(marker) >= 1 and b.strip().split("\n")[0].strip() and marker in b.strip().split("\n")[0])]

def parse_body(body):
    lines = [l.strip() for l in body.split("\n")]
    # title line contains marker; header lines follow until first pure-number line
    i = 0
    while i < len(lines) and not re.search(r"分配情况表（\d）", lines[i]):
        i += 1
    title = lines[i]
    i += 1
    raw = []
    while i < len(lines) and not re.fullmatch(r"\d+", lines[i]):
        if lines[i]:
            raw.append(lines[i])
        i += 1
    # raw[0] is likely '县区名称' or fragments from title
    return title, raw, lines, i

for marker, label in [("分配情况表（1）AC类", "AC"), ("分配情况表（2）D类", "D")]:
    hit = [(n, b) for n, b in chunks if re.search(r"分配情况表（\d）" + label + r"类", b.split("\n")[1] if len(b.split("\n")) > 1 else "") or re.search(r"分配情况表（\d）" + label + r"类", b[:200])]
    print(label, "pages:", [n for n, _ in hit])
