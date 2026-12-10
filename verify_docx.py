# -*- coding: utf-8 -*-
from docx import Document

d = Document("深圳中考志愿填报小程序_功能拆解与UI布局方案_v1.0.docx")
parts = [p.text for p in d.paragraphs]
for t in d.tables:
    for r in t.rows:
        for c in r.cells:
            parts.append(c.text)
txt = "\n".join(parts)

keys = ["燕川", "东师附深", "走读最多只能勾 4 个", "深二高 95% → 98%",
        "价差大不等于好走读", "F38", "walk_line"]
for k in keys:
    print(("OK  " if k in txt else "MISS"), k)
print("tables", len(d.tables))
