# -*- coding: utf-8 -*-
"""DOCX 排版工具：中文报告样式"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

INK = RGBColor(0x10, 0x18, 0x28)
INK2 = RGBColor(0x5C, 0x6B, 0x82)
INK3 = RGBColor(0x8D, 0x97, 0xA8)
BLUE = RGBColor(0x1F, 0x4D, 0xD8)
BLUE2 = RGBColor(0x2E, 0x6B, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xD9, 0x2D, 0x36)
GREEN = RGBColor(0x0B, 0x7A, 0x59)
FONT = "微软雅黑"
MONO = "Consolas"


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


def set_run_font(run, name=FONT, size=None, bold=None, color=None, italic=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = _el("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:ascii"), name)
    rf.set(qn("w:hAnsi"), name)
    rf.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color


def shade(cell, hexcolor):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = _el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": hexcolor})
    tcpr.append(sh)


def _tblpr_insert(tblpr, elm, successors):
    """按 CT_TblPr 架构顺序插入元素，否则 Word/WPS 会忽略"""
    tblpr.insert_element_before(elm, *successors)


def cell_margins(table, top=60, bottom=60, left=100, right=100):
    tblpr = table._tbl.tblPr
    mar = _el("w:tblCellMar")
    for side, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        mar.append(_el(f"w:{side}", **{"w:w": v, "w:type": "dxa"}))
    _tblpr_insert(tblpr, mar, ("w:tblLook", "w:tblCaption", "w:tblDescription"))


def table_borders(table, color="DCE3EE", sz=4):
    tblpr = table._tbl.tblPr
    borders = _el("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_el(f"w:{edge}", **{"w:val": "single", "w:sz": sz,
                                           "w:space": 0, "w:color": color}))
    _tblpr_insert(tblpr, borders, ("w:shd", "w:tblLayout", "w:tblCellMar",
                                   "w:tblLook", "w:tblCaption", "w:tblDescription"))


def no_borders(table):
    tblpr = table._tbl.tblPr
    borders = _el("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_el(f"w:{edge}", **{"w:val": "nil"}))
    _tblpr_insert(tblpr, borders, ("w:shd", "w:tblLayout", "w:tblCellMar",
                                   "w:tblLook", "w:tblCaption", "w:tblDescription"))


def para_shade(p, hexcolor):
    ppr = p._p.get_or_add_pPr()
    ppr.append(_el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": hexcolor}))


def para_border(p, color="1F4DD8", sz=18, side="left"):
    ppr = p._p.get_or_add_pPr()
    pbdr = _el("w:pBdr")
    pbdr.append(_el(f"w:{side}", **{"w:val": "single", "w:sz": sz,
                                    "w:space": 8, "w:color": color}))
    ppr.append(pbdr)


def keep_next(p):
    ppr = p._p.get_or_add_pPr()
    ppr.append(_el("w:keepNext"))


class Doc:
    def __init__(self):
        self.d = Document()
        s = self.d.sections[0]
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.3)
        s.top_margin = Cm(2.2)
        s.bottom_margin = Cm(2.0)
        st = self.d.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(10.5)
        st.font.color.rgb = INK
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = st.paragraph_format
        pf.line_spacing = 1.45
        pf.space_after = Pt(4)
        self._footer()

    # ---------- 页脚 ----------
    def _footer(self):
        sec = self.d.sections[0]
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("深圳中考志愿参谋 · 产品设计方案　|　")
        set_run_font(r, size=8, color=INK3)
        fld = _el("w:fldSimple", **{"w:instr": "PAGE"})
        r2 = p.add_run()
        r2._element.addnext(fld)
        run_in = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "16"); rpr.append(sz)
        col = OxmlElement("w:color"); col.set(qn("w:val"), "8D97A8"); rpr.append(col)
        run_in.append(rpr)
        fld.append(run_in)

    # ---------- 文本 ----------
    def h1(self, num, text):
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(20)
        p.paragraph_format.space_after = Pt(9)
        r = p.add_run(num + "　")
        set_run_font(r, size=17, bold=True, color=BLUE)
        r = p.add_run(text)
        set_run_font(r, size=17, bold=True, color=INK)
        para_border(p, "E3E9F4", 6, "bottom")
        keep_next(p)
        return p

    def h2(self, text, num=None):
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(13)
        p.paragraph_format.space_after = Pt(5)
        if num:
            r = p.add_run(num + "　")
            set_run_font(r, size=12.5, bold=True, color=BLUE2)
        r = p.add_run(text)
        set_run_font(r, size=12.5, bold=True, color=INK)
        keep_next(p)
        return p

    def h3(self, text):
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(text)
        set_run_font(r, size=11, bold=True, color=RGBColor(0x2A, 0x35, 0x48))
        keep_next(p)
        return p

    def p(self, text, size=10.5, color=INK, space_after=5, indent=0, align=None, bold=False):
        p = self.d.add_paragraph()
        p.paragraph_format.space_after = Pt(space_after)
        if indent:
            p.paragraph_format.left_indent = Cm(indent)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "right":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        # 支持 **加粗** 片段
        parts = text.split("**")
        for i, seg in enumerate(parts):
            if not seg:
                continue
            r = p.add_run(seg)
            set_run_font(r, size=size, color=color, bold=(bold or i % 2 == 1))
        return p

    def bullets(self, items, size=10.5, indent=0.55, marker="•", space=2):
        for it in items:
            p = self.d.add_paragraph()
            p.paragraph_format.left_indent = Cm(indent + 0.5)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.paragraph_format.space_after = Pt(space)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            r = p.add_run(marker + " ")
            set_run_font(r, size=size, color=BLUE2, bold=True)
            parts = it.split("**")
            for i, seg in enumerate(parts):
                if not seg:
                    continue
                r = p.add_run(seg)
                set_run_font(r, size=size, color=INK, bold=(i % 2 == 1))

    def numlist(self, items, size=10.5, indent=0.55, space=2, start=1, fmt="{}."):
        for i, it in enumerate(items, start):
            p = self.d.add_paragraph()
            p.paragraph_format.left_indent = Cm(indent + 0.62)
            p.paragraph_format.first_line_indent = Cm(-0.62)
            p.paragraph_format.space_after = Pt(space)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            r = p.add_run(fmt.format(i) + " ")
            set_run_font(r, size=size, color=BLUE2, bold=True)
            parts = it.split("**")
            for j, seg in enumerate(parts):
                if not seg:
                    continue
                r = p.add_run(seg)
                set_run_font(r, size=size, color=INK, bold=(j % 2 == 1))

    def caption(self, text):
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(9)
        r = p.add_run(text)
        set_run_font(r, size=8.5, color=INK3)

    def callout(self, title, body, bg="F1F6FF", bar="2E6BF0", tcolor=None):
        t = self.d.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        no_borders(t)
        cell_margins(t, 130, 130, 160, 160)
        t.rows[0]._tr.get_or_add_trPr().append(_el("w:cantSplit"))
        c = t.cell(0, 0)
        shade(c, bg)
        c.width = Cm(16.3)
        p0 = c.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        if title:
            r = p0.add_run(title)
            set_run_font(r, size=10, bold=True, color=tcolor or RGBColor.from_string(bar))
        for i, line in enumerate(body if isinstance(body, list) else [body]):
            p = c.add_paragraph() if (title or i) else p0
            p.paragraph_format.space_after = Pt(1.5)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            parts = line.split("**")
            for j, seg in enumerate(parts):
                if not seg:
                    continue
                r = p.add_run(seg)
                set_run_font(r, size=9.5, color=RGBColor(0x33, 0x3F, 0x55), bold=(j % 2 == 1))
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    # ---------- 表格 ----------
    def table(self, header, rows, widths=None, size=9, head_size=9,
              align=None, zebra=True, head_fill="1F4DD8", first_col_bold=False, keep=None):
        ncol = len(header)
        t = self.d.add_table(rows=1, cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        table_borders(t)
        cell_margins(t, 55, 55, 90, 90)
        hdr = t.rows[0]
        for i, htxt in enumerate(header):
            c = hdr.cells[i]
            shade(c, head_fill)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(str(htxt))
            set_run_font(r, size=head_size, bold=True, color=WHITE)
        # 表头重复
        trpr = hdr._tr.get_or_add_trPr()
        trpr.append(_el("w:tblHeader", **{"w:val": "true"}))
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            for i, val in enumerate(row):
                c = cells[i]
                if zebra and ri % 2 == 1:
                    shade(c, "F7F9FC")
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                txt = str(val)
                if align and i < len(align):
                    a = align[i]
                else:
                    a = "left"
                p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                               "center": WD_ALIGN_PARAGRAPH.CENTER,
                               "right": WD_ALIGN_PARAGRAPH.RIGHT}[a]
                bold = first_col_bold and i == 0
                color = INK
                if txt.startswith("**") and txt.endswith("**"):
                    txt = txt[2:-2]
                    bold = True
                parts = txt.split("**")
                for j, seg in enumerate(parts):
                    if not seg:
                        continue
                    r = p.add_run(seg)
                    set_run_font(r, size=size, color=color, bold=(bold or j % 2 == 1))
        if widths:
            cols = t._tbl.tblGrid.findall(qn("w:gridCol"))
            for i, w in enumerate(widths):
                if i < len(cols):
                    cols[i].set(qn("w:w"), str(int(w * 567)))
                for row in t.rows:
                    row.cells[i].width = Cm(w)
        for row in t.rows:
            row._tr.get_or_add_trPr().append(_el("w:cantSplit"))
        if keep if keep is not None else len(rows) <= 8:
            for row in t.rows[:-1]:
                for c in row.cells:
                    for p in c.paragraphs:
                        p.paragraph_format.keep_with_next = True
        self.d.add_paragraph().paragraph_format.space_after = Pt(1)
        return t

    def image(self, path, width_cm=15.6, caption=None):
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(path, width=Cm(width_cm))
        if caption:
            self.caption(caption)

    def image_pair(self, a, b, width_cm=7.4, cap_size=8.5):
        """两张并排图，a/b = (path, caption)"""
        t = self.d.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        no_borders(t)
        cell_margins(t, 0, 0, 60, 60)
        for i, (path, cap) in enumerate((a, b)):
            c = t.cell(0, i)
            c.width = Cm(width_cm + 0.4)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2)
            p.add_run().add_picture(path, width=Cm(width_cm))
            p2 = c.add_paragraph()
            p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p2.paragraph_format.space_after = Pt(8)
            r = p2.add_run(cap)
            set_run_font(r, size=cap_size, color=INK3)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def pagebreak(self):
        self.d.add_page_break()

    def save(self, path):
        self.d.save(path)
