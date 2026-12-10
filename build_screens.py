# -*- coding: utf-8 -*-
"""生成 8 屏原型 HTML + 总览页 + 截图（真实数据版）"""
import os, subprocess
from mock_base import (CSS, C, trend_chart, radar_chart, hbars, donut,
                       ladder, statusbar, navbar, tabbar)

OUT = "mock"
SHOT = "mock/shots"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
os.makedirs(SHOT, exist_ok=True)

EST = 590

BADGES = ["深中", "实验", "深外", "深高", "红岭", "宝中", "育才", "深大", "北师", "南外", "新安", "西乡"]

# 2026 AC 类住宿线（630 分制）、本校指标名额、名额分配控制线
# 结构：前 10 只保留 7 所（含 3 个四大）→ 南外↔新安 补齐带 4 所 → 西乡兜底
SCH = [
    ("深圳中学", "罗湖", 592, "冲", 41, 8, 570, "深圳中学（泥岗校区）", 586),
    ("深圳实验学校（高中部）", "福田", 590, "稳", 50, 2, 568, "深圳实验学校", 587),
    ("深圳外国语学校", "盐田", 587, "稳", 63, 3, 566, "深圳外国语学校", 584),
    ("红岭中学", "福田", 584, "稳", 75, 5, 562, "红岭中学", 582),
    ("宝安中学（集团）高中部", "宝安", 583, "稳", 78, 4, 561, "宝安中学（集团）", 581),
    ("深圳大学附属中学", "南山", 582, "保", 81, 0, 560, "深圳大学附属中学", 579),
    ("南山外国语学校（集团）高级中学", "南山", 579, "保", 89, 0, 557, "南山外国语", 577),
    ("深圳市第二高级中学", "福田", 575, "保", 95, 0, 553, "深二高", 573),
    ("深圳实验学校光明高中部", "光明", 571, "保", 98, 0, 546, "深实验光明", 565),
    ("广东实验中学深圳学校", "龙岗", 565, "兜", 99, 0, 544, "省实深圳", 555),
    ("华中师范大学龙岗附属中学", "龙岗", 561, "兜", 100, 0, 540, "华附龙岗", 556),
    ("深圳市燕川中学", "宝安", 546, "兜", 100, 0, 515, "燕川中学", 519),
]
# 勾选「接受走读调剂」的志愿序号（0 基）：宝中 / 深大附中 / 南外 / 深二高（政策上限 4 个）
WALK_ON = {4, 5, 6, 7}

def line5(w=311, hh=104, vals=(591, 593, 586, 593, 592), label="已折算 630 分制"):
    years = ["2022", "2023", "2024", "2025", "2026"]
    padl, padr, padt, padb = 30, 30, 14, 18
    iw, ih = w - padl - padr, hh - padt - padb
    n = len(vals)
    xs = [padl + iw * i / (n - 1) for i in range(n)]
    ymin, ymax = min(vals) - 4, max(vals) + 4
    ys = [padt + ih * (1 - (v - ymin) / (ymax - ymin)) for v in vals]
    g = [f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">']
    for i in range(3):
        y = padt + ih * i / 2
        g.append(f'<line x1="{padl}" y1="{y:.1f}" x2="{w-padr}" y2="{y:.1f}" stroke="#F2F5FA"/>')
    g.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))}" '
             f'fill="none" stroke="#2E6BF0" stroke-width="2"/>')
    for x, y, v in zip(xs, ys, vals):
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#fff" stroke="#2E6BF0" stroke-width="2"/>')
        g.append(f'<text x="{x:.1f}" y="{y-8:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1F4DD8">{v}</text>')
        g.append(f'<text class="tick" x="{x:.1f}" y="{hh-3}" text-anchor="middle">{years[_i]}</text>' if False else "")
    for x, yr in zip(xs, years):
        g.append(f'<text class="tick" x="{x:.1f}" y="{hh-3}" text-anchor="middle">{yr}</text>')
    g.append('</svg>')
    return "".join(g)


def ladder(w=311, hh=118, est=EST):
    vmin, vmax = 530, 600
    padl, padr, padt, padb = 26, 8, 16, 14
    iw, ih = w - padl - padr, hh - padt - padb
    y = lambda v: padt + ih * (1 - (v - vmin) / (vmax - vmin))
    xs = [padl + iw * i / 11 for i in range(12)]
    g = [f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">']
    g.append(f'<rect x="{padl}" y="{y(est):.1f}" width="{iw}" height="12" fill="rgba(46,107,240,.07)"/>')
    g.append(f'<line x1="{padl}" y1="{y(est):.1f}" x2="{w-padr}" y2="{y(est):.1f}" stroke="#2E6BF0" '
             f'stroke-width="1.2" stroke-dasharray="4 3"/>')
    g.append(f'<text x="{w-padr}" y="{y(est)-4:.1f}" font-size="9" fill="#2E6BF0" text-anchor="end">预估 {est}</text>')
    for i, row in enumerate(SCH):
        nm, qu, ln, tag, p, zb, ctl, short = row[:8]
        col = C[TAGC[tag][0]]
        g.append(f'<line x1="{xs[i]:.1f}" y1="{y(ln):.1f}" x2="{xs[i]:.1f}" y2="{padt+ih}" stroke="{col}" '
                 f'stroke-width="2.4" stroke-linecap="round" opacity=".85"/>')
        g.append(f'<circle cx="{xs[i]:.1f}" cy="{y(ln):.1f}" r="3.2" fill="{col}"/>')
        g.append(f'<text class="tick" x="{xs[i]:.1f}" y="{hh-3}" text-anchor="middle">{i+1}</text>')
    g.append('</svg>')
    return "".join(g)


def page(title, inner, caption="", single=True):
    css = CSS % C
    cap = f'<div class="cap">{caption}</div>' if caption and not single else ""
    if single:
        # Edge 无头窗口最小宽度约 480px，单屏截图必须把手机绝对定位到左上角
        return (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
                f'<title>{title}</title><style>{css}</style>'
                f'<style>html,body{{margin:0;padding:0;background:{C["bg"]};display:block;overflow:hidden}}'
                f'.phone{{position:absolute;left:0;top:0}}</style></head><body>'
                f'<div class="phone on">{inner}</div></body></html>')
    return f'<div class="frame">{cap}<div class="phone">{inner}</div></div>'


TAGC = {"冲": ("rush", "rushbg"), "稳": ("steady", "steadybg"), "保": ("safe", "safebg"), "兜": ("fallback", "fallbackbg")}


# ============ S1 首页 ============
def s1():
    rows = [("冲", "深圳中学", "592", "41%", "冲"), ("稳", "红岭中学", "584", "75%", "稳"),
            ("保", "新安中学（集团）", "570", "98%", "保")]
    seg = ""
    for k, nm, ln, p, tag in rows:
        col, bg = TAGC[tag]
        seg += (f'<div class="schoolrow" style="padding:9px 0">'
                f'<div class="sq" style="background:var(--{bg});color:var(--{col})">{k}</div>'
                f'<div style="flex:1"><div class="t13 w6">{nm}</div>'
                f'<div class="t11 c3" style="margin-top:2px">2026 AC 线 {ln}</div></div>'
                f'<div class="t17 w7" style="color:var(--{col})">{p}</div></div>')
    return f"""
{statusbar()}
{navbar("中考参谋")}
<div class="body">
  <div class="hero mb12">
    <div class="row between">
      <div class="row" style="gap:9px">
        <div style="width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.22);
             display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700">轩</div>
        <div>
          <div class="t15 w6">向轩灿</div>
          <div style="font-size:10.5px;opacity:.78;margin-top:1px">海湾中学 · 初三(2)班</div>
        </div>
      </div>
      <span class="chip" style="background:rgba(255,255,255,.2);color:#fff">AC类</span>
    </div>
    <div class="row between" style="margin-top:14px;align-items:flex-end">
      <div><div class="sub">预估中考总分 / 630</div>
        <div style="margin-top:2px"><span class="big">590</span><span class="unit">分</span></div></div>
      <div style="text-align:right;padding-bottom:4px">
        <div style="font-size:11px;opacity:.78">预测区间</div>
        <div class="t13 w6" style="margin-top:1px">582 – 598</div>
      </div>
    </div>
    <div style="margin-top:13px">
      <div class="row between" style="font-size:10.5px;opacity:.82;margin-bottom:5px">
        <span>全市 AC 类位次（校排 7 / 900）</span><span>前 1.2%</span></div>
      <div class="pbar"><i style="width:15%"></i></div>
    </div>
  </div>

  <div class="grid3 mb12">
    <div><div class="v">7<span style="font-size:11px;color:var(--ink3);font-weight:500">/900</span></div>
      <div class="k">年级排名</div></div>
    <div><div class="v">91.8<span style="font-size:11px;color:var(--ink3);font-weight:500">%</span></div>
      <div class="k">七科得分率</div></div>
    <div><div class="v">4.9<span style="font-size:11px;color:var(--ink3);font-weight:500">%</span></div>
      <div class="k">四大达线概率</div></div>
  </div>

  <div class="card pad mb12">
    <div class="row between mb8">
      <span class="t13 w6">三段定位建议</span>
      <span class="t11 c3">按 2026 AC 线测算 ›</span>
    </div>
    {seg}
  </div>

  <div class="card pad">
    <div class="row between mb8"><span class="t13 w6">近期待办与优势</span>
      <span class="t11 c3">2 项</span></div>
    <div class="row" style="gap:8px"><span class="chip o">待录入</span>
      <span class="t12 c2">12月25日 初三上学期期末成绩</span></div>
    <div class="row" style="gap:8px;margin-top:8px"><span class="chip">倒计时</span>
      <span class="t12 c2">中考志愿填报还有 <b style="color:var(--ink)">176</b> 天</span></div>
    <div class="row" style="gap:8px;margin-top:8px"><span class="chip g">同分优势</span>
      <span class="t12 c2">生地会考 <b style="color:var(--ink)">99</b> 分 · A+ · 同分比较第 1 顺位</span></div>
  </div>
</div>
{tabbar(0)}"""


# ============ S2 成绩跟踪 ============
def s2():
    items = [("初三上 · 期中", "513.88 / 560", "校排 7 · 班排 2", "91.8%", "var(--primary)"),
             ("初二下 · 期末", "471.20 / 510", "校排 9 · 班排 3", "92.4%", "var(--primary)"),
             ("初二下 · 期中", "461.52 / 510", "校排 9 · 班排 2", "90.5%", "#9DB3D8"),
             ("初二上 · 期末", "466.00 / 510", "校排 8 · 班排 3", "91.4%", "#9DB3D8")]
    tl = "".join(f'<div class="n{" dim" if i else ""}"><div class="row between">'
                 f'<span class="t13 {"w6" if i==0 else "c2"}">{nm}</span>'
                 f'<span class="t13 w6" style="color:{col}">{rate}</span></div>'
                 f'<div class="t11 c3" style="margin-top:2px">{sc} · {rk}</div></div>'
                 for i, (nm, sc, rk, rate, col) in enumerate(items))
    return f"""
{statusbar()}
{navbar("成绩跟踪", right="＋ 录入")}
<div class="body">
  <div class="card pad mb12">
    <div class="row between mb8">
      <div><div class="t13 w6">中考七科得分率</div>
        <div class="t11 c3" style="margin-top:2px">灰虚线为校内排名（右轴，数值越低越好）</div></div>
      <div class="legend"><span><i style="background:#2E6BF0"></i>得分率</span>
        <span><i style="background:#C3CEE0"></i>校排</span></div>
    </div>
    {trend_chart(311, 128)}
    <div class="t11 c3" style="margin-top:4px">9 场考试 · 2024.11 – 2026.11</div>
  </div>

  <div class="card pad mb12">
    <div class="row between">
      <div><div class="t11 c3">校排波动带</div>
        <div class="t17 w7" style="margin-top:3px">4 – 12 <span class="t11 c3 w5">名</span></div></div>
      <div style="text-align:right"><div class="t11 c3">均值 / 标准差</div>
        <div class="t15 w6" style="margin-top:3px">7.8 / 2.4</div></div>
    </div>
    <div class="track" style="margin-top:10px"><i style="width:56%;background:linear-gradient(90deg,#7FA9FF,#2E6BF0)"></i></div>
    <div class="row between t11 c3" style="margin-top:4px"><span>0</span><span>校内位次 900</span></div>
  </div>

  <div class="card pad">
    <div class="row between mb10"><span class="t13 w6">考试时间轴</span>
      <span class="t11 c3">已录入 9 / 12 场</span></div>
    <div class="tl">{tl}</div>
  </div>
</div>
{tabbar(1)}"""


# ============ S3 学科诊断 ============
def s3():
    bars = hbars([("语文", "12.4", "得分率 84.7% · 波动最大"),
                  ("数学", "3.8", "得分率 91.2%"),
                  ("历史", "2.4", "得分率 91.6%"),
                  ("道法", "0.7", "得分率 93.7%"),
                  ("英语", "-0.5", "得分率 95.5%"),
                  ("物理", "-0.7", "得分率 96.0%"),
                  ("化学", "-1.5", "得分率 98.0%")], 311, 27)
    return f"""
{statusbar()}
{navbar("学科诊断", right="设置目标")}
<div class="body">
  <div class="card pad mb12">
    <div class="row" style="gap:4px">
      <div>{radar_chart(180)}</div>
      <div style="flex:1">
        <div class="t11 c3">七科得分率</div>
        <div class="t12" style="margin-top:7px"><span class="c3">最强</span>
          <div class="t13 w6">化学 98.0%</div></div>
        <div class="t12" style="margin-top:8px"><span class="c3">最弱</span>
          <div class="t13 w6" style="color:var(--rush)">语文 84.7%</div></div>
        <div class="t12" style="margin-top:8px"><span class="c3">最不稳</span>
          <div class="t13 w6" style="color:var(--warn)">语文 σ 4.1</div></div>
        <div class="t11 c3" style="margin-top:9px">虚线为目标 95%</div>
      </div>
    </div>
  </div>

  <div class="card pad mb12">
    <div class="row between mb8"><span class="t13 w6">失分池排行（相对 95% 目标）</span></div>
    {bars}
  </div>

  <div class="card pad">
    <div class="t13 w6 mb8">提分路径</div>
    <div class="row between t12"><span class="c2">语文回到 89.6%</span>
      <span class="w6" style="color:var(--safe)">+5.9 分</span></div>
    <div class="row between t12" style="margin-top:7px"><span class="c2">历史回到 97.1%</span>
      <span class="w6" style="color:var(--safe)">+2.4 分</span></div>
    <div class="row between t12" style="margin-top:7px"><span class="c2">数学守住 91%（不下滑）</span>
      <span class="w6" style="color:var(--ink3)">0.0 分</span></div>
    <div class="hr" style="margin:10px 0"></div>
    <div class="row between"><span class="t12 c2">合计可达</span>
      <span class="t13 w7" style="color:var(--primary)">592 分 · 与位次法吻合</span></div>
  </div>
</div>
{tabbar(1)}"""


# ============ S4 择校库 ============
def s4():
    cards = ""
    for idx, row in enumerate(SCH[:7]):
        nm, qu, ln, tag, p, zb, ctl, short = row[:8]
        col, bg = TAGC[tag]
        cards += f"""
    <div class="card mb10" style="padding:11px 12px">
      <div class="row" style="gap:9px">
        <div class="sq" style="background:var(--soft);color:var(--primary);font-size:10.5px">{BADGES[idx]}</div>
        <div style="flex:1;min-width:0">
          <div class="t13 w6" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{nm}</div>
          <div class="t11 c3" style="margin-top:3px">{qu} · 公办 · 寄宿</div>
        </div>
        <span class="pill" style="background:var(--{bg});color:var(--{col})">{p}%</span>
      </div>
      <div class="row between" style="margin-top:9px;padding-top:9px;border-top:1px solid var(--line)">
        <div><span class="t11 c3">AC线 </span><span class="t15 w7">{ln}</span>
          <span class="t11 c3" style="margin-left:4px">630制</span></div>
        <div class="t11 c3">{("指标 " + str(zb) + " · 控制线 " + str(ctl)) if zb else "无本校指标名额"}</div>
      </div>
    </div>"""
    return f"""
{statusbar()}
{navbar("择校库")}
<div class="body">
  <div class="searchbar mb10"><svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="#93A0B4" stroke-width="1.8"><circle cx="7" cy="7" r="4.6"/><path d="M10.6 10.6 14 14" stroke-linecap="round"/></svg>搜索学校 / 区域</div>
  <div class="chips mb10"><span class="c on">我的分数带</span><span class="c">全部 89</span>
    <span class="c">宝安</span><span class="c">公办</span><span class="c">可住宿</span></div>
  <div class="row between t11 c3 mb10"><span>按 2026 AC 类线降序</span>
    <span>已收藏 6 所 · 对比 2 所</span></div>
  {cards}
</div>
{tabbar(2)}"""


# ============ S5 学校详情 ============
def s5():
    return f"""
{statusbar()}
{navbar("", back=True)}
<div class="body" style="padding-top:0">
  <div style="padding:2px 0 10px">
    <div class="t17 w7">深圳中学（泥岗校区）</div>
    <div class="row" style="gap:5px;margin-top:6px">
      <span class="chip">罗湖</span><span class="chip n">公办</span>
      <span class="chip n">寄宿</span><span class="chip r">四大</span></div>
  </div>

  <div class="card pad mb10" style="padding:11px 12px">
    <div class="row" style="gap:12px">
      {donut(41, 84, "#F6484F")}
      <div style="flex:1">
        <div class="row between"><span class="t12 c2">预估分</span><span class="t15 w7">590</span></div>
        <div class="row between" style="margin-top:4px"><span class="t12 c2">2026 AC 线</span><span class="t15 w7">592</span></div>
        <div class="row between" style="margin-top:3px"><span class="t12 c2">2026 走读线</span>
          <span class="t12 w6" style="color:var(--ink3)">586 <span style="font-size:9.5px">· 通勤不可达</span></span></div>
        <div class="row between" style="margin-top:4px"><span class="t12 c2">分差</span>
          <span class="t13 w6" style="color:var(--rush)">−2</span></div>
        <div class="t11 c3" style="margin-top:6px;line-height:1.45">冲刺档：适合放在志愿 1，用指标生兜底</div>
      </div>
    </div>
  </div>

  <div class="card pad mb10" style="padding:11px 12px">
    <div class="row between mb6"><span class="t13 w6">近 5 年 AC 类录取线</span>
      <span class="t11 c3">已折算 630</span></div>
    {line5(311, 96)}
    <div class="t11 c3" style="margin-top:2px">2022–2025 为 610 分制，按 ×630/610 折算后同口径比较</div>
  </div>

  <div class="card pad mb10" style="padding:11px 12px">
    <div class="row between mb8"><span class="t13 w6">名额分配（指标生）</span>
      <span class="chip g">本校 8 个名额</span></div>
    <div class="row" style="gap:8px">
      <div style="flex:1;background:var(--safebg);border-radius:10px;padding:8px 10px">
        <div class="t11" style="color:#0B7A59">控制线</div>
        <div class="t15 w7" style="margin-top:2px;color:#0B7A59">570</div></div>
      <div style="flex:1;background:var(--soft);border-radius:10px;padding:8px 10px">
        <div class="t11" style="color:#1F4DD8">校内竞争位次</div>
        <div class="t15 w7" style="margin-top:2px;color:#1F4DD8">前 8 名</div></div>
    </div>
    <div class="t11 c3" style="margin-top:8px">控制线 = 前三年 AC 线（折算 630）均值 − 20 分；校内按分数排序投档</div>
  </div>

  <div class="card pad" style="padding:11px 12px;margin-bottom:10px">
    <div class="t13 w6 mb8">学校概况</div>
    <div class="row between t12" style="padding:4px 0"><span class="c3">学费</span><span>公办 · 免学费</span></div>
    <div class="row between t12" style="padding:4px 0"><span class="c3">住宿</span><span>可寄宿 · 优先高一新生</span></div>
    <div class="row between t12" style="padding:4px 0"><span class="c3">2025 计划</span><span>1970 人 · AC 类 1712</span></div>
    <div class="row between t12" style="padding:4px 0"><span class="c3">数据来源</span>
      <span style="color:var(--primary)">市招考办公告 ›</span></div>
  </div>
</div>
<div class="footbar"><div class="btn g">加入对比</div><div class="btn p">加入志愿</div></div>"""


# ============ S6 志愿组卷 ============
def s6():
    rows = ""
    walk_n = len(WALK_ON)
    for i, (nm, qu, ln, tag, p, zb, ctl, short, wk) in enumerate(SCH):
        col, bg = TAGC[tag]
        on = i in WALK_ON
        meta = f'{tag} · AC {ln}' + (f' / 走读 {wk} ✓' if on else ' · 2026')
        rows += (f'<div class="slot"><div class="grab"><i></i><i></i><i></i></div>'
                 f'<div class="no" style="background:var(--{bg});color:var(--{col})">{i+1}</div>'
                 f'<div style="flex:1;min-width:0"><div class="nm" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{short}</div>'
                 f'<div class="meta">{meta}</div></div>'
                 f'{"<span class=\"chip\" style=\"background:var(--warnbg);color:#B45309;height:17px;padding:0 5px;font-size:9.5px\">走</span>" if on else ""}'
                 f'<div class="t12 w6" style="color:var(--{col});margin-left:6px">{p}%</div></div>')
    return f"""
{statusbar()}
{navbar("志愿组卷", right="保存方案")}
<div class="body" style="padding:0 16px">
  <div class="card pad mb10" style="padding:11px 12px">
    <div class="row between">
      <div><span class="t11 c3">预估分 </span><span class="t17 w7">590</span>
        <span class="t11 c3" style="margin-left:6px">区间 582–598</span></div>
      <span class="chip o">体检 2 项提示</span>
    </div>
    <div class="row" style="gap:6px;margin-top:9px">
      <span class="pill r" style="height:22px;font-size:11px">冲 1</span>
      <span class="pill s" style="height:22px;font-size:11px">稳 4</span>
      <span class="pill g" style="height:22px;font-size:11px">保 4</span>
      <span class="pill n" style="height:22px;font-size:11px">兜 3</span>
      <span class="t11 c3" style="margin-left:auto">走读勾选 <b style="color:#B45309">4 / 4</b></span></div>
  </div>

  <div class="dash mb10" style="padding:9px 12px">
    <div class="row between">
      <div class="row" style="gap:7px">
        <span class="chip r" style="background:#fff;color:var(--rush);border:1px solid #FFD9DB">指标生</span>
        <div><div class="t13 w6">深圳中学（泥岗校区）</div>
          <div class="t11 c3" style="margin-top:1px">控制线 570 · 本校指标 8 个</div></div>
      </div>
      <div style="text-align:right"><div class="t13 w7" style="color:var(--rush)">45%</div>
        <div class="t11 c3">预估</div></div>
    </div>
  </div>

  <div class="card" style="overflow:hidden">{rows}</div>
  <div style="position:absolute;left:16px;right:16px;bottom:0;height:34px;
       background:linear-gradient(180deg,rgba(242,245,250,0),#F2F5FA 78%)"></div>
</div>
<div class="footbar"><div class="btn g">智能组卷</div><div class="btn p">志愿体检</div></div>"""


# ============ S7 志愿体检 ============
def s7():
    issues = [("通过", "梯度单调：前 10 名只占 6 席、后段每 1–6 分一所，密度随风险递增", "var(--safe)", "safebg"),
              ("提示", "志愿 11 → 12 落差 13 分（559 → 546），末位兜底余量充足", "var(--safe)", "safebg"),
              ("提示", "冲档仅 1 所（深中 41%）—— 高分段常态，不必强凑", "var(--warn)", "warnbg")]
    iss = "".join(f"""<div class="row" style="gap:9px;padding:10px 0;{'border-top:1px solid var(--line)' if i else ''}">
      <span class="chip" style="background:var(--{bg});color:{col};flex:0 0 auto">{t}</span>
      <span class="t12 c2" style="line-height:1.45">{d}</span></div>"""
      for i, (t, d, col, bg) in enumerate(issues))
    return f"""
{statusbar()}
{navbar("志愿体检", right="重新模拟")}
<div class="body">
  <div class="card pad mb12" style="background:linear-gradient(135deg,#FFF8EC,#FFFDF8);border:1px solid #FDE9C8">
    <div class="row" style="gap:10px">
      <div style="width:38px;height:38px;border-radius:12px;background:#FFF0D6;display:flex;
           align-items:center;justify-content:center;font-size:16px;font-weight:700;color:#B45309">2</div>
      <div><div class="t15 w6">发现 2 项可优化</div>
        <div class="t11 c2" style="margin-top:3px;line-height:1.45">前 10 名只占 6 席，末位落差收窄到 13 分；走读已勾 4 个。</div></div>
    </div>
  </div>

  <div class="card pad mb12">
    <div class="row between mb8"><span class="t13 w6">志愿梯度 vs 预估分</span>
      <div class="legend"><span><i style="background:#F6484F"></i>冲</span>
        <span><i style="background:#2E7BF6"></i>稳</span><span><i style="background:#0FA97B"></i>保</span>
        <span><i style="background:#7A8AA3"></i>兜</span></div></div>
    {ladder(311, 112, EST)}
  </div>

  <div class="card pad mb12">
    <div class="t13 w6 mb8">体检明细（5 条规则）</div>
    {iss}
  </div>

  <div class="card pad">
    <div class="t13 w6 mb10">录取模拟（平行志愿 + 名额分配）</div>
    <div class="row between" style="background:var(--soft);border-radius:11px;padding:11px 12px">
      <div><div class="t11" style="color:#1F4DD8">最可能录取</div>
        <div class="t15 w7" style="margin-top:3px;color:#1F4DD8">志愿 2 · 深圳实验学校</div></div>
      <div style="text-align:right"><div class="t17 w7" style="color:#1F4DD8">29%</div>
        <div class="t11" style="color:#5B7AD0">第 2 志愿命中</div></div>
    </div>
    <div class="t11 c3" style="margin-top:8px;line-height:1.5">
      2 万次模拟：志愿 1 命中 41%，前 4 合计 85%，前 8 达 99.9%（已含走读）。</div>
  </div>
</div>
<div class="footbar"><div class="btn g">调整配比</div><div class="btn p">一键优化</div></div>"""


# ============ S8 指标生 ============
def s8():
    rows = [("深圳中学（泥岗校区）", "8", "570", "45%", "var(--rush)"),
            ("深圳市高级中学（中心校区）", "4", "566", "62%", "var(--steady)"),
            ("深圳外国语学校", "3", "566", "16%", "var(--ink3)"),
            ("新安中学（集团）高中部", "6", "549", "99%", "var(--safe)")]
    tr = "".join(f"""<div class="row" style="padding:9px 0;{'border-top:1px solid var(--line)' if i else ''}">
      <div style="flex:1;min-width:0">
        <div class="t12 w5" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{nm}</div>
        <div class="t11 c3" style="margin-top:2px">名额 {q} 个 · 控制线 {ln}</div></div>
      <div class="t13 w7" style="color:{col}">{p}</div></div>"""
      for i, (nm, q, ln, p, col) in enumerate(rows))
    return f"""
{statusbar()}
{navbar("指标生策略")}
<div class="body">
  <div class="card pad mb12" style="background:linear-gradient(135deg,#F3F8FF,#FBFDFF);border:1px solid #E1EBFB">
    <div class="t13 w6 mb8">规则速览（名额分配，俗称指标生）</div>
    <div class="t12 c2" style="line-height:1.6">
      公办普高 <b style="color:var(--ink)">50%</b> 计划分配到校 ·
      控制线 = 前三年 AC 线均值 <b style="color:var(--ink)">−20 分</b> ·
      按 <b style="color:var(--ink)">本校 AC 类考生</b> 排序投档，录满为止。</div>
  </div>

  <div class="card pad mb12">
    <div class="row between mb8"><span class="t13 w6">本校可填学校与命中概率</span>
      <span class="t11 c3">2026 分配表</span></div>
    {tr}
  </div>

  <div class="card pad mb12" style="border:1px solid #D9E7FF">
    <div class="row between mb8"><span class="t13 w6">建议：填深圳中学</span>
      <span class="chip">策略</span></div>
    <div class="t15 w7" style="color:var(--primary)">指标生 → 深圳中学（泥岗校区）</div>
    <div class="t12 c2" style="margin-top:8px;line-height:1.6">
      ① 你校排 7，深中指标 8 个（本届 900 人，估算 8–10 个），<b style="color:var(--ink)">恰好卡在名额边缘</b>；<br>
      ② 预估 590 高于控制线 570 达 20 分，达线无忧，胜负只在校内前 8 名；<br>
      ③ 深中已是最高一档，无需再"跳档"，直接锁定最优解。</div>
    <div class="row" style="gap:6px;margin-top:9px">
      <span class="chip g">已双填：第一批志愿 1 也是深中</span>
    </div>
  </div>

  <div class="card pad" style="background:var(--warnbg);border:1px solid #FDE9C8">
    <div class="row" style="gap:8px">
      <span class="chip o" style="background:#fff">注意</span>
      <span class="t12 c2" style="line-height:1.5">指标生一经录取，后续 12 个普通志愿全部作废；不退档、不转录。</span>
    </div>
  </div>
</div>
{tabbar(3)}"""


SCREENS = [
    ("s1", "首页 · 竞争力总览", s1, "Tab 1｜首页"),
    ("s2", "成绩跟踪 · 趋势与波动", s2, "Tab 2｜成绩"),
    ("s3", "学科诊断 · 失分池与提分路径", s3, "Tab 2｜成绩 › 诊断"),
    ("s4", "择校库 · 学校列表", s4, "Tab 3｜择校"),
    ("s5", "学校详情 · 5年线与指标生", s5, "Tab 3｜择校 › 详情"),
    ("s6", "志愿组卷 · 12+1", s6, "Tab 4｜志愿"),
    ("s7", "志愿体检 · 梯度与模拟", s7, "Tab 4｜志愿 › 体检"),
    ("s8", "指标生策略 · 名额边缘", s8, "Tab 4｜志愿 › 指标生"),
]

frames = []
for key, name, fn, cap in SCREENS:
    html = page(name, fn(), cap, single=True)
    fp = os.path.join(OUT, f"{key}.html")
    with open(fp, "w", encoding="utf-8") as f:
        f.write(html)
    frames.append((key, cap, fn()))

over_css = """
html,body{display:block}
body{background:#E7ECF4;padding:26px;font-family:"Microsoft YaHei",sans-serif}
.wrap{display:grid;grid-template-columns:repeat(4,375px);gap:22px;justify-content:center}
.frame{background:#fff;border-radius:20px;padding:10px;box-shadow:0 10px 30px rgba(16,24,40,.10)}
.cap{font-size:13px;font-weight:600;color:#334155;padding:2px 4px 10px}
h2{text-align:center;font-size:22px;color:#0F1B33;margin:0 0 4px;letter-spacing:.5px}
p.sub{text-align:center;font-size:13px;color:#64748B;margin:0 0 22px}
.phone{border-radius:12px;box-shadow:inset 0 0 0 1px #E2E8F0}
"""
ov = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>' + (CSS % C) + over_css + '</style></head><body>'
ov += '<h2>深圳中考志愿参谋 · 高保真界面原型</h2><p class="sub">海湾中学版 ｜ 375×812 ｜ 8 屏核心流程</p><div class="wrap">'
for key, cap, inner in frames:
    ov += f'<div class="frame"><div class="cap">{cap}</div><div class="phone">{inner}</div></div>'
ov += '</div></body></html>'
with open(os.path.join(OUT, "overview.html"), "w", encoding="utf-8") as f:
    f.write(ov)
print("html written")


def shot(url_path, out_png, w, h):
    args = [EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--force-device-scale-factor=2", f"--window-size={w},{h}",
            f"--screenshot={out_png}", "--virtual-time-budget=3000",
            "file:///" + os.path.abspath(url_path).replace("\\", "/")]
    r = subprocess.run(args, capture_output=True, text=True, timeout=180,
                       encoding="utf-8", errors="replace")
    ok = os.path.exists(out_png)
    print(("OK  " if ok else "FAIL ") + out_png, "" if ok else (r.stderr or "")[-300:])
    return ok


if __name__ == "__main__":
    for key, _, _, _ in SCREENS:
        shot(os.path.join(OUT, f"{key}.html"), os.path.abspath(os.path.join(SHOT, f"{key}.png")), 375, 812)
    shot(os.path.join(OUT, "overview.html"), os.path.abspath(os.path.join(SHOT, "overview.png")), 1660, 1830)
