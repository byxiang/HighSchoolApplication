# -*- coding: utf-8 -*-
"""配套工具表：成绩跟踪 + 学校库 + 志愿推演 + 名额分配"""
import csv, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import DataBarRule, ColorScaleRule
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import LineChart, Reference

INK = "101828"
BLUE = "1F4DD8"
BLUE_L = "EDF4FF"
GREY = "5C6B82"
LINE = "DCE3EE"
RED = "F6484F"
GRN = "0FA97B"

F_TITLE = Font(name="微软雅黑", size=15, bold=True, color=INK)
F_SUB = Font(name="微软雅黑", size=9, color=GREY)
F_HEAD = Font(name="微软雅黑", size=9.5, bold=True, color="FFFFFF")
F_BODY = Font(name="微软雅黑", size=9.5, color=INK)
F_BOLD = Font(name="微软雅黑", size=9.5, bold=True, color=INK)
FILL_HEAD = PatternFill("solid", fgColor=BLUE)
FILL_ZEBRA = PatternFill("solid", fgColor="F7F9FC")
FILL_INPUT = PatternFill("solid", fgColor="FFF9E6")
THIN = Side(style="thin", color=LINE)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

PJ = json.load(open("projection.json", encoding="utf-8"))


def style_header(ws, row, ncol, height=22):
    ws.row_dimensions[row].height = height
    for c in range(1, ncol + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = F_HEAD
        cell.fill = FILL_HEAD
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BOX


def zebra(ws, r1, r2, ncol):
    for r in range(r1, r2 + 1):
        for c in range(1, ncol + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = BOX
            if (r - r1) % 2 == 1:
                cell.fill = FILL_ZEBRA


wb = Workbook()

# ---------------------------------------------------------------- S1 成绩跟踪
ws = wb.active
ws.title = "① 成绩跟踪"
ws.sheet_view.showGridLines = False
ws["A1"] = "成绩跟踪与中考预估（海湾中学 · 2027 届 · 630 分制）"
ws["A1"].font = F_TITLE
ws["A2"] = "黄色单元格为录入区；灰色为公式自动计算。满分随学段变化：初一 440 / 初二 510 / 初三 560（纸笔七科）。"
ws["A2"].font = F_SUB

head = ["考试", "日期", "纸笔七科总分", "当场满分", "得分率", "校排名", "年级人数", "校内百分位", "班排名"]
ws.append([])
HR = 4
for i, h in enumerate(head, 1):
    ws.cell(row=HR, column=i, value=h)
style_header(ws, HR, len(head))

rows = [("初一上·期中", "2024-11", 402.30, 440, 5, 900, 2),
        ("初一上·期末", "2025-01", 387.03, 440, 4, 900, 1),
        ("初一下·期中", "2025-04", 408.40, 440, 6, 900, 2),
        ("初一下·期末", "2025-07", 398.45, 440, 12, 900, 2),
        ("初二上·期中", "2025-11", 469.67, 510, 10, 900, 3),
        ("初二上·期末", "2026-01", 466.00, 510, 8, 900, 3),
        ("初二下·期中", "2026-04", 461.52, 510, 9, 900, 2),
        ("初二下·期末", "2026-07", 471.20, 510, 9, 900, 3),
        ("初三上·期中", "2026-11", 513.88, 560, 7, 900, 2),
        ("初三上·期末", "2027-01", None, 560, None, 900, None)]
r = HR + 1
for name, date, total, full, rank, gsize, crank in rows:
    ws.cell(row=r, column=1, value=name).font = F_BODY
    ws.cell(row=r, column=2, value=date).font = F_BODY
    c3 = ws.cell(row=r, column=3, value=total)
    c3.fill = FILL_INPUT
    ws.cell(row=r, column=4, value=full).font = F_BODY
    ws.cell(row=r, column=5, value=f"=IF(C{r}=\"\",\"\",C{r}/D{r})").number_format = "0.00%"
    c6 = ws.cell(row=r, column=6, value=rank)
    c6.fill = FILL_INPUT
    ws.cell(row=r, column=7, value=gsize).font = F_BODY
    ws.cell(row=r, column=8, value=f"=IF(F{r}=\"\",\"\",F{r}/G{r})").number_format = "0.00%"
    c9 = ws.cell(row=r, column=9, value=crank)
    c9.fill = FILL_INPUT
    for c in range(1, 10):
        if c not in (3, 6, 9):
            ws.cell(row=r, column=c).font = F_BODY
    r += 1
LAST = r - 1
zebra(ws, HR + 1, LAST, len(head))
for c in (1, 2, 3, 4, 5, 6, 7, 8, 9):
    for rr in range(HR + 1, LAST + 1):
        ws.cell(row=rr, column=c).alignment = Alignment(
            horizontal="left" if c <= 2 else "center", vertical="center")

# 统计区
S = HR
ws.cell(row=S, column=11, value="核心结论").font = Font(name="微软雅黑", size=11, bold=True, color=BLUE)
stats = [("已录入场次（场）", f"=COUNT(C{HR+1}:C{LAST})", "0"),
         ("得分率均值", f"=AVERAGE(E{HR+1}:E{LAST-1})", "0.00%"),
         ("得分率标准差", f"=STDEV(E{HR+1}:E{LAST-1})", "0.00%"),
         ("校排均值", f"=AVERAGE(F{HR+1}:F{LAST-1})", "0.0"),
         ("校排标准差", f"=STDEV(F{HR+1}:F{LAST-1})", "0.0"),
         ("校排最好 / 最差", f"=MIN(F{HR+1}:F{LAST-1})&\" / \"&MAX(F{HR+1}:F{LAST-1})", "@"),
         ("最新得分率", f"=LOOKUP(2,1/ISNUMBER(C{HR+1}:C{LAST}),E{HR+1}:E{LAST})", "0.00%"),
         ("生地会考（同分第 1 顺位）", "99 / A+", "@")]
r = S + 1
for k, f, fmt in stats:
    ws.cell(row=r, column=11, value=k).font = F_BODY
    c = ws.cell(row=r, column=12, value=f)
    c.font = F_BOLD
    if fmt != "@":
        c.number_format = fmt
    r += 1

# 预估区
ws.cell(row=r + 1, column=11, value="中考预估（630）").font = Font(name="微软雅黑", size=11, bold=True, color=BLUE)
est_head = r + 2
ws.cell(row=est_head, column=11, value="情景").font = F_BOLD
ws.cell(row=est_head, column=12, value="得分率").font = F_BOLD
ws.cell(row=est_head, column=13, value="纸笔").font = F_BOLD
ws.cell(row=est_head, column=14, value="实验").font = F_BOLD
ws.cell(row=est_head, column=15, value="体育").font = F_BOLD
ws.cell(row=est_head, column=16, value="总分").font = F_BOLD
est_rows = [("保守", f"=AVERAGE(E{HR+1}:E{LAST-1})-STDEV(E{HR+1}:E{LAST-1})", 20, 50),
            ("中性", f"=LOOKUP(2,1/ISNUMBER(C{HR+1}:C{LAST}),E{HR+1}:E{LAST})", 20, 50),
            ("乐观", f"=MAX(E{HR+1}:E{LAST-1})", 20, 50)]
r2 = est_head + 1
for name, rate, exp, pe in est_rows:
    ws.cell(row=r2, column=11, value=name).font = F_BODY
    c = ws.cell(row=r2, column=12, value=rate)
    c.number_format = "0.00%"
    ws.cell(row=r2, column=13, value=f"=ROUND(L{r2}*560,0)")
    ws.cell(row=r2, column=14, value=exp)
    ws.cell(row=r2, column=15, value=pe)
    ws.cell(row=r2, column=16, value=f"=M{r2}+N{r2}+O{r2}").font = F_BOLD
    r2 += 1
ws.cell(row=r2, column=11, value="采纳值（位次法 2 : 分数法 1）").font = F_BOLD
c = ws.cell(row=r2, column=16, value=f"=ROUND((594*2+P{est_head+2})/3/10,0)*10")
c.font = Font(name="微软雅黑", size=11, bold=True, color=RED)
c.number_format = "0"
ws.cell(row=r2 + 1, column=11, value="※ 实验与体育按满分 70 分固定，三档只浮动纸笔得分率；594 为位次法结果（校排 7 对应本校 2026 年前四名 600/599/597/597）").font = F_SUB

widths = {"A": 15, "B": 10, "C": 12, "D": 10, "E": 10, "F": 9, "G": 10, "H": 11, "I": 9,
          "J": 2, "K": 26, "L": 11, "M": 9, "N": 8, "O": 8, "P": 10}
for k, v in widths.items():
    ws.column_dimensions[k].width = v

# 趋势图
ch = LineChart()
ch.title = "七科得分率趋势"
ch.height, ch.width = 6.4, 14
ch.style = 2
ch.legend = None
data = Reference(ws, min_col=5, min_row=HR, max_row=LAST - 1)
ch.add_data(data, titles_from_data=True)
cats = Reference(ws, min_col=1, min_row=HR + 1, max_row=LAST - 1)
ch.set_categories(cats)
ch.y_axis.numFmt = "0%"
ch.y_axis.scaling.min = 0.85
ch.y_axis.scaling.max = 0.94
ch.y_axis.title = None
ch.x_axis.delete = False
ws.add_chart(ch, "K23")

# ---------------------------------------------------------------- S2 学校库
ws2 = wb.create_sheet("② 学校库")
ws2.sheet_view.showGridLines = False
ws2["A1"] = "深圳公办普高 AC 类录取线（2022–2026，住宿 / 走读双线）"
ws2["A1"].font = F_TITLE
ws2["A2"] = "2022–2025 为 610 分制、2026 为 630 分制，本表统一用原始分（跨年比较请自行折算）。概率按预估分 590、σ=9、走读折减 κ=0.6 计算。"
ws2["A2"].font = F_SUB

h2 = ["学校", "26排位", "26住宿线", "26走读线", "走读价差", "25住宿", "25走读", "24线", "23线", "22线",
      "住宿概率", "含走读概率"]
HR2 = 4
for i, h in enumerate(h2, 1):
    ws2.cell(row=HR2, column=i, value=h)
style_header(ws2, HR2, len(h2), 30)

RECS = json.load(open("lines_2022_2026.json", encoding="utf-8"))
r = HR2 + 1
for rec in RECS:
    ws2.cell(row=r, column=1, value=rec["name"]).font = F_BODY
    for col, key in ((2, "rank"), (3, "l26"), (4, "w26"), (6, "l25"), (7, "w25"),
                     (8, "l24"), (9, "l23"), (10, "l22")):
        v = rec.get(key)
        ws2.cell(row=r, column=col, value=v if v is not None else "—").font = F_BODY
    ws2.cell(row=r, column=5,
             value=f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(D{r})),C{r}-D{r},"—")').number_format = "0"
    ws2.cell(row=r, column=11,
             value=f'=IF(ISNUMBER(C{r}),NORMSDIST((590-C{r})/9),"")').number_format = "0%"
    ws2.cell(row=r, column=12,
             value=(f'=IF(ISNUMBER(D{r}),1-(1-K{r})*(1-NORMSDIST((590-D{r})/9)*0.6),"")')
             ).number_format = "0%"
    r += 1
LAST2 = r - 1
zebra(ws2, HR2 + 1, LAST2, len(h2))
for col in range(2, 13):
    for rr in range(HR2 + 1, LAST2 + 1):
        ws2.cell(row=rr, column=col).alignment = Alignment(horizontal="center", vertical="center")

ws2.column_dimensions["A"].width = 22
for k in "BCDEFGHIJ":
    ws2.column_dimensions[k].width = 10.5
for k in "KL":
    ws2.column_dimensions[k].width = 12.5
ws2.freeze_panes = "A5"

# ---------------------------------------------------------------- S3 志愿推演
ws3 = wb.create_sheet("③ 志愿推演")
ws3.sheet_view.showGridLines = False
ws3["A1"] = "12 个平行志愿推演（预估分可改，概率与档位自动重算）"
ws3["A1"].font = F_TITLE
ws3["A2"] = "B2 填预估分；分差 = 预估分 − 2026住宿线；概率 = NORMSDIST(分差/σ)。档位按分差：冲 <0 ≤ 稳 <8 ≤ 保 <20 ≤ 兜底。G 列勾「接受走读调剂」（政策上限 4 个，本表不拦截）。"
ws3["A2"].font = F_SUB
ws3["A4"] = "预估分"
ws3["A4"].font = F_BOLD
ws3["B4"] = 590
ws3["B4"].fill = FILL_INPUT
ws3["B4"].font = Font(name="微软雅黑", size=13, bold=True, color=RED)
ws3["C4"] = "σ"
ws3["C4"].font = F_BOLD
ws3["D4"] = 9
ws3["D4"].fill = FILL_INPUT
ws3["E4"] = "全市走读占比"
ws3["E4"].font = F_BOLD
ws3["F4"] = 0.0625
ws3["F4"].number_format = "0.00%"
ws3["F4"].fill = FILL_INPUT
ws3["G4"] = "κ 上限"
ws3["G4"].font = F_BOLD
ws3["H4"] = 0.6
ws3["H4"].fill = FILL_INPUT
ws3["I4"] = "2025 全市 AC 走读 3498/55987＝6.25%；占比越高，走读越易，κ ＝ 上限 × min(1, 占比 ÷ 基准)"
ws3["I4"].font = F_SUB

h3 = ["志愿", "学校", "26住宿线", "26走读线", "分差", "住宿概率", "勾走读", "走读占比",
      "走读概率", "合并概率", "档位", "体检提示"]
HR3 = 6
for i, h in enumerate(h3, 1):
    ws3.cell(row=HR3, column=i, value=h)
style_header(ws3, HR3, len(h3), 30)

# (学校, 26住宿, 26走读, 默认勾选, 走读占比——2025 官方计划表实测；0 = 未匹配，按中位数 4.8%)
picks = [("深圳中学", 592, 586, "否", 0.112),
         ("深圳实验学校（高中部）", 590, 587, "否", 0.047),
         ("深圳外国语学校", 587, 584, "否", 0.059),
         ("红岭中学", 584, 582, "否", 0.047),
         ("宝安中学（集团）", 583, 581, "是", 0.048),
         ("深圳大学附属中学", 582, 579, "是", 0.048),
         ("南山外国语", 579, 577, "是", 0.048),
         ("深圳市第二高级中学", 575, 573, "是", 0.048),
         ("深圳实验学校光明高中部", 571, 565, "否", 0.048),
         ("广东实验中学深圳学校", 565, 555, "否", 0.048),
         ("华中师范大学龙岗附属中学", 561, 556, "否", 0.048),
         ("深圳市燕川中学", 546, 519, "否", 0.134)]

r = HR3 + 1
for i, (name, l26, w26, chk_walk, wr) in enumerate(picks, 1):
    ws3.cell(row=r, column=1, value=i).font = F_BOLD
    ws3.cell(row=r, column=2, value=name).font = F_BODY
    ws3.cell(row=r, column=3, value=l26).font = F_BODY
    ws3.cell(row=r, column=4, value=w26 if w26 else "—").font = F_BODY
    ws3.cell(row=r, column=5, value=f'=IF(C{r}="—","",$B$4-C{r})').number_format = "+0;-0"
    ws3.cell(row=r, column=6, value=f'=IF(C{r}="—","",NORMSDIST(($B$4-C{r})/$D$4))').number_format = "0%"
    cw = ws3.cell(row=r, column=7, value=chk_walk)
    cw.fill = FILL_INPUT
    cw.alignment = Alignment(horizontal="center")
    c8 = ws3.cell(row=r, column=8, value=wr if wr else 0.048)
    c8.number_format = "0.0%"
    ws3.cell(row=r, column=9,
             value=f'=IF(ISNUMBER(D{r}),NORMSDIST(($B$4-D{r})/$D$4),"")').number_format = "0%"
    ws3.cell(row=r, column=10,
             value=(f'=IF(G{r}="是",IF(ISNUMBER(I{r}),'
                    f'1-(1-F{r})*(1-I{r}*MIN(1,H{r}/$F$4)*$H$4),F{r}),F{r})')).number_format = "0%"
    ws3.cell(row=r, column=11,
             value=f'=IF(E{r}="","",IF(E{r}<0,"冲",IF(E{r}<8,"稳",IF(E{r}<20,"保","兜底"))))')
    ws3.cell(row=r, column=12,
             value=(f'=IF(E{r}="","",IF(G{r}="是","住宿 "&TEXT(F{r},"0%")&" → 合计 "&TEXT(J{r},"0%"),'
                    f'IF(E{r}>=20,"余量充分（兜底）",IF(E{r}>=8,"可作保底",'
                    f'IF(E{r}>=0,"主力区间","需向上冲刺")))))'))
    r += 1
LAST3 = r - 1
zebra(ws3, HR3 + 1, LAST3, len(h3))
for rr in range(HR3 + 1, LAST3 + 1):
    for c in range(1, 13):
        ws3.cell(row=rr, column=c).alignment = Alignment(
            horizontal="left" if c == 2 else "center", vertical="center")

# 体检查验
chk = LAST3 + 2
ws3.cell(row=chk, column=1, value="体检结论").font = Font(name="微软雅黑", size=11, bold=True, color=BLUE)
checks = [("志愿数量", f'=COUNT(C{HR3+1}:C{LAST3})&" / 12"'),
          ("梯度单调",
           f'=IF(SUMPRODUCT(--(C{HR3+2}:C{LAST3}>C{HR3+1}:C{LAST3-1}))=0,"通过（无倒挂）","存在 "&SUMPRODUCT(--(C{HR3+2}:C{LAST3}>C{HR3+1}:C{LAST3-1}))&" 处倒挂")'),
          ("前10占位（建议≤7）", f'=COUNTIF(C{HR3+1}:C{LAST3},">="&LARGE(C{HR3+1}:C{LAST3},7))&" 所"'),
          ("走读勾选（政策上限 4）", f'=COUNTIF(G{HR3+1}:G{LAST3},"是")&" 个（工具不拦截，仅提示）"'),
          ("相邻最大落差", f'=SUMPRODUCT(MAX(C{HR3+1}:C{LAST3-1}-C{HR3+2}:C{LAST3}))&" 分"'),
          ("保底余量", f'=$B$4-C{LAST3}&" 分"'),
          ("滑档风险",
           f'=IF(EXP(SUMPRODUCT(LN(1-J{HR3+1}:J{LAST3})))<0.005,"低（<0.5%）",'
           f'IF(EXP(SUMPRODUCT(LN(1-J{HR3+1}:J{LAST3})))<0.03,"中","高"))')]
rr = chk + 1
for k, f in checks:
    ws3.cell(row=rr, column=1, value=k).font = F_BODY
    c = ws3.cell(row=rr, column=3, value=f)
    c.font = F_BOLD
    c.alignment = Alignment(horizontal="left")
    rr += 1

for k, v in {"A": 17, "B": 26, "C": 11, "D": 11, "E": 8, "F": 10,
             "G": 9, "H": 10, "I": 10, "J": 10, "K": 8, "L": 28}.items():
    ws3.column_dimensions[k].width = v

# ---------------------------------------------------------------- S4 名额分配
ws4 = wb.create_sheet("④ 名额分配")
ws4.sheet_view.showGridLines = False
ws4["A1"] = "名额分配（指标生）推演：本校名额 × 控制线 × 校内竞争"
ws4["A1"].font = F_TITLE
ws4["A2"] = "控制线 = 前三年 AC 线（折算 630 制）均值 − 20。命中率 = 达线概率 × 校内排序概率（简化：校排位次 ≤ 名额数时为高）。"
ws4["A2"].font = F_SUB
ws4["A4"] = "我的校排名"
ws4["A4"].font = F_BOLD
ws4["B4"] = 7
ws4["B4"].fill = FILL_INPUT
ws4["B4"].font = Font(name="微软雅黑", size=13, bold=True, color=RED)

h4 = ["高中", "本校名额", "2024线(折630)", "2025线(折630)", "2026线", "控制线", "校内可竞争位次", "我的位次", "达标?", "命中率(粗估)"]
HR4 = 6
for i, h in enumerate(h4, 1):
    ws4.cell(row=HR4, column=i, value=h)
style_header(ws4, HR4, len(h4), 30)

quota = {"深中": (8, "深圳中学"), "深实验": (2, "深圳实验学校（高中部）"),
         "深外": (3, "深圳外国语学校"), "深高级": (4, "深圳市高级中学（中心校区）"),
         "红岭中学": (5, "红岭中学"), "宝安中学": (4, "宝安中学（集团）"),
         "新安中学": (6, "新安中学（集团）")}
by_name = {x["name"]: x for x in RECS}
r = HR4 + 1
for short, (q, full) in quota.items():
    rec = by_name.get(short)
    if not rec:
        continue
    l24, l25, l26 = rec.get("l24"), rec.get("l25"), rec.get("l26")
    ws4.cell(row=r, column=1, value=full).font = F_BODY
    ws4.cell(row=r, column=2, value=q).font = F_BODY
    ws4.cell(row=r, column=3, value=f"=ROUND({l24}*630/610,0)" if l24 else "—")
    ws4.cell(row=r, column=4, value=f"=ROUND({l25}*630/610,0)" if l25 else "—")
    ws4.cell(row=r, column=5, value=l26 if l26 else "—")
    ws4.cell(row=r, column=6, value=f'=IFERROR(ROUND(AVERAGE(C{r}:E{r}),0)-20,"—")')
    ws4.cell(row=r, column=7, value=f"前 {q} 名").font = F_BODY
    ws4.cell(row=r, column=8, value="=$B$4")
    ws4.cell(row=r, column=9, value=f'=IF(H{r}<=B{r},"是","否")')
    ws4.cell(row=r, column=10, value=f'=IF(I{r}="是",TEXT(0.7*(1-(H{r}-1)/(B{r}+1)),"0%"),"低")')
    r += 1
LAST4 = r - 1
zebra(ws4, HR4 + 1, LAST4, len(h4))
for rr in range(HR4 + 1, LAST4 + 1):
    for c in range(1, 11):
        ws4.cell(row=rr, column=c).alignment = Alignment(
            horizontal="left" if c == 1 else "center", vertical="center")
for k, v in {"A": 30, "B": 10, "C": 14, "D": 14, "E": 11, "F": 10, "G": 14,
             "H": 10, "I": 8, "J": 13}.items():
    ws4.column_dimensions[k].width = v
ws4.cell(row=LAST4 + 2, column=1,
         value="※ 命中率为简化粗估，正式算法见方案文档 4.5.5；名额数据来自 2026 年分配表（本校 17 个四大名额中深中 8 个）。").font = F_SUB

out = "海湾中学_成绩跟踪与志愿推演表.xlsx"
wb.save(out)
print("saved", out)
