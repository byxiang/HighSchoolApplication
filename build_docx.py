# -*- coding: utf-8 -*-
import content_a, content_b, content_c
from docx_kit import Doc

d = Doc()
content_a.cover(d)
content_a.toc(d)
content_a.ch1(d)
content_a.ch2(d)
content_a.ch3(d)
content_b.ch4(d)
content_c.ch5(d)
content_c.ch6(d)
content_c.ch7(d)
content_c.appendix(d)

out = "深圳中考志愿填报小程序_功能拆解与UI布局方案_v1.0.docx"
d.save(out)
print("saved", out)
