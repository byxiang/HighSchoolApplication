# -*- coding: utf-8 -*-
"""解析 pszhongkao 各区页面，抽取学校画像"""
import re, io, os, json, html

def to_text(path):
    s = io.open(path, encoding="utf-8", errors="replace").read()
    s = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
    s = re.sub(r'(?i)<br\s*/?>', '\n', s)
    s = re.sub(r'(?i)</(p|div|h\d|tr|li|section|td|th)>', '\n', s)
    s = re.sub(r'(?s)<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t\u00a0]+', ' ', s)
    s = re.sub(r'\n\s*\n+', '\n', s)
    return s

HDR = re.compile(r'([^\n]{2,40}?)\s*(?:⭐[^\n]*?)?(?:市属|区属|省属)[^\n]{0,40}?·\s*2026排位\s*(\d+)\s*·\s*AC\s*(\d+)')

def clean_name(raw):
    n = re.sub(r'[⭐▼▲\s]+', '', raw)
    n = re.sub(r'^(?:\d+[、.]|\W)+', '', n)
    return n.strip()

def pick(block, key):
    m = re.search(key + r'[^\n]*\n\s*([^\n]{1,120})', block)
    return m.group(1).strip() if m else ""

out = {}
for f in sorted(os.listdir("raw")):
    if not f.endswith(".html"):
        continue
    t = to_text("raw/" + f)
    parts = []
    for m in HDR.finditer(t):
        start = m.start()
        line_start = t.rfind("\n", 0, start) + 1
        name = clean_name(t[line_start:start] + m.group(1))
        parts.append((name, m.end(), int(m.group(2)), int(m.group(3))))
    for i, (name, pos, rank, ac) in enumerate(parts):
        end = parts[i + 1][1] if i + 1 < len(parts) else len(t)
        blk = t[pos:end]
        addr = ""
        m = re.search(r'地址：\s*([^\n]+)', blk)
        if m: addr = m.group(1).strip()
        dorm = ""
        m = re.search(r'宿舍[^\n]*\n\s*([^\n]{5,180})', blk)
        if m: dorm = m.group(1).strip()
        canteen = ""
        m = re.search(r'食堂[^\n]*\n\s*([^\n]{5,180})', blk)
        if m: canteen = m.group(1).strip()
        gk = ""
        m = re.search(r'2026 高考[^\n]*\n\s*([^\n]{2,160})', blk)
        if m: gk = m.group(1).strip()
        year = ""
        m = re.search(r'(?:创办|创建|成立|始建|建校)[于]?\s*(\d{4})\s*年', blk)
        if m: year = m.group(1)
        scale = ""
        m = re.search(r'规模：\s*([^\n]{2,120})', blk)
        if m: scale = m.group(1).strip()
        if name and name not in out:
            out[name] = dict(y=year, addr=addr, dorm=dorm, canteen=canteen,
                             gk=gk, scale=scale, rank=rank, ac=ac, src=f[:-5])

json.dump(out, io.open("parsed_profiles.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("schools parsed:", len(out))
for k, v in list(out.items())[:6]:
    print(k, "|", v["y"], "|", v["addr"][:30], "|", v["dorm"][:26], "|", v["canteen"][:22])
miss = [k for k, v in out.items() if not v["addr"]]
print("\n缺地址:", len(miss), miss[:10])
