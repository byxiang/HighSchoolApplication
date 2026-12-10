"""深圳市海湾中学 · 中考志愿填报小程序 — 高保真界面原型生成器
输出 8 个 375x812 单屏 HTML，供 Edge 无头截图成 PNG。
"""
import os
import math

OUT = "mock"
os.makedirs(OUT, exist_ok=True)

# ---------------- 设计令牌 ----------------
C = dict(
    bg="#F2F5FA", card="#FFFFFF", ink="#101828", ink2="#5C6B82", ink3="#93A0B4",
    line="#EBEFF6", primary="#1F4DD8", primary2="#3F7BFF", soft="#EAF0FF",
    rush="#F6484F", rushbg="#FFF0F0", steady="#2E7BF6", steadybg="#EDF4FF",
    safe="#0FA97B", safebg="#E8F8F1", fallback="#7A8AA3", fallbackbg="#F1F4F8",
    warn="#F79009", warnbg="#FFF7E6",
)

CSS = """
*{box-sizing:border-box;-webkit-font-smoothing:antialiased;margin:0;padding:0}
body{font-family:"Microsoft YaHei","PingFang SC","Hiragino Sans GB",sans-serif;
     background:#E7ECF4;display:flex;justify-content:center;align-items:flex-start}
.phone{width:375px;height:812px;flex:0 0 375px;max-width:375px;background:var(--bg);position:relative;overflow:hidden;
       display:flex;flex-direction:column;color:var(--ink)}
.phone.on{border-radius:0}
:root{--bg:%(bg)s;--card:%(card)s;--ink:%(ink)s;--ink2:%(ink2)s;--ink3:%(ink3)s;
--line:%(line)s;--primary:%(primary)s;--primary2:%(primary2)s;--soft:%(soft)s;
--rush:%(rush)s;--rushbg:%(rushbg)s;--steady:%(steady)s;--steadybg:%(steadybg)s;
--safe:%(safe)s;--safebg:%(safebg)s;--fallback:%(fallback)s;--fallbackbg:%(fallbackbg)s;
--warn:%(warn)s;--warnbg:%(warnbg)s}
/* ---- 状态栏 ---- */
.sb{height:44px;flex:0 0 44px;display:flex;align-items:center;justify-content:space-between;
    padding:0 15px 0 26px;font-size:13px;font-weight:600;letter-spacing:.2px}
.sb .r{display:flex;align-items:center;gap:4px}
.sb .bar{width:14px;height:9px;border:1px solid currentColor;border-radius:2.5px;position:relative;opacity:.9}
.sb .bar:after{content:"";position:absolute;left:1.5px;top:1.5px;bottom:1.5px;width:8px;background:currentColor;border-radius:1px}
.sb .dot{width:3px;height:3px;background:currentColor;border-radius:50%%;opacity:.85}
/* ---- 导航栏 ---- */
.nav{height:44px;flex:0 0 44px;display:flex;align-items:center;justify-content:center;position:relative}
.nav h1{font-size:17px;font-weight:600;letter-spacing:.3px}
.nav .back{position:absolute;left:14px;top:12px}
.nav .act{position:absolute;right:14px;top:12px;font-size:13px;color:var(--primary);font-weight:500}
/* ---- 内容 ---- */
.body{flex:1;overflow:hidden;padding:4px 16px 0}
.card{background:var(--card);border-radius:14px;box-shadow:0 1px 2px rgba(16,24,40,.04),0 6px 18px rgba(16,24,40,.05)}
.pad{padding:14px}
.mb8{margin-bottom:8px}.mb10{margin-bottom:10px}.mb12{margin-bottom:12px}.mb14{margin-bottom:14px}
.row{display:flex;align-items:center}
.between{justify-content:space-between}
.t11{font-size:11px}.t12{font-size:12px}.t13{font-size:13px}.t15{font-size:15px}.t17{font-size:17px}
.w5{font-weight:500}.w6{font-weight:600}.w7{font-weight:700}
.c2{color:var(--ink2)}.c3{color:var(--ink3)}
.chip{display:inline-flex;align-items:center;gap:3px;height:20px;padding:0 7px;border-radius:6px;
      font-size:11px;font-weight:600;background:var(--soft);color:var(--primary)}
.chip.g{background:var(--safebg);color:var(--safe)}
.chip.o{background:var(--warnbg);color:#B45309}
.chip.r{background:var(--rushbg);color:var(--rush)}
.chip.n{background:var(--fallbackbg);color:var(--fallback)}
.pill{height:24px;border-radius:12px;padding:0 10px;font-size:12px;font-weight:600;
      display:inline-flex;align-items:center}
.pill.r{background:var(--rushbg);color:var(--rush)}
.pill.s{background:var(--steadybg);color:var(--steady)}
.pill.g{background:var(--safebg);color:var(--safe)}
.pill.n{background:var(--fallbackbg);color:var(--fallback)}
.hr{height:1px;background:var(--line)}
/* ---- 底部 tabbar ---- */
.tab{flex:0 0 86px;background:rgba(255,255,255,.96);backdrop-filter:blur(12px);border-top:1px solid var(--line);
     display:flex;padding-bottom:24px}
.tab .it{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;
         color:#A6B0C2;font-size:10px;font-weight:500;padding-top:6px}
.tab .it.on{color:var(--primary)}
.tab .bt{width:24px;height:24px}
/* ---- 通用 ---- */
.hero{background:linear-gradient(135deg,#1B3FA8 0%%,#2C63E8 52%%,#4B8BFF 100%%);border-radius:16px;
      color:#fff;padding:14px 16px 16px;position:relative;overflow:hidden;
      box-shadow:0 8px 22px rgba(31,77,216,.28)}
.hero:after{content:"";position:absolute;right:-46px;top:-56px;width:150px;height:150px;border-radius:50%%;
            background:radial-gradient(circle,rgba(255,255,255,.22),rgba(255,255,255,0) 68%%)}
.hero .big{font-size:38px;font-weight:700;line-height:1;letter-spacing:-1px}
.hero .unit{font-size:13px;font-weight:500;opacity:.85;margin-left:3px}
.hero .sub{font-size:11.5px;opacity:.82}
.pbar{height:5px;border-radius:3px;background:rgba(255,255,255,.25);overflow:hidden}
.pbar>i{display:block;height:100%%;border-radius:3px;background:#fff}
.track{height:6px;border-radius:3px;background:#EFF2F8;overflow:hidden}
.track>i{display:block;height:100%%;border-radius:3px}
.grid3{display:flex;gap:8px}
.grid3>div{flex:1;background:var(--card);border-radius:12px;padding:10px 8px;text-align:center;
           box-shadow:0 1px 2px rgba(16,24,40,.04),0 4px 12px rgba(16,24,40,.04)}
.grid3 .v{font-size:19px;font-weight:700;letter-spacing:-.5px}
.grid3 .k{font-size:10.5px;color:var(--ink3);margin-top:3px}
.schoolrow{padding:11px 12px;display:flex;align-items:center;gap:10px}
.schoolrow+.schoolrow{border-top:1px solid var(--line)}
.sq{width:34px;height:34px;border-radius:10px;display:flex;align-items:center;justify-content:center;
    font-size:11px;font-weight:700;flex:0 0 34px}
.slot{display:flex;align-items:center;gap:10px;padding:0 12px;height:47px}
.slot+.slot{border-top:1px solid var(--line)}
.slot .no{width:22px;height:22px;border-radius:7px;display:flex;align-items:center;justify-content:center;
          font-size:11.5px;font-weight:700;flex:0 0 22px}
.slot .nm{font-size:14px;font-weight:600;line-height:1.15}
.slot .meta{font-size:10.5px;color:var(--ink3);margin-top:2px}
.grab{width:16px;display:flex;flex-direction:column;gap:2px;align-items:center;opacity:.35}
.grab i{width:12px;height:1.6px;background:var(--ink2);border-radius:1px}
.searchbar{height:36px;border-radius:10px;background:#fff;display:flex;align-items:center;gap:7px;
           padding:0 12px;font-size:13px;color:var(--ink3);box-shadow:0 1px 2px rgba(16,24,40,.04)}
.chips{display:flex;gap:6px;overflow:hidden}
.chips .c{height:26px;padding:0 11px;border-radius:13px;background:#fff;color:var(--ink2);
          font-size:12px;font-weight:500;display:flex;align-items:center;white-space:nowrap;
          border:1px solid transparent}
.chips .c.on{background:var(--primary);color:#fff;font-weight:600}
.tl{position:relative;padding-left:22px}
.tl:before{content:"";position:absolute;left:6px;top:6px;bottom:8px;width:1.5px;background:var(--line)}
.tl .n{position:relative;padding-bottom:14px}
.tl .n:before{content:"";position:absolute;left:-19px;top:5px;width:7px;height:7px;border-radius:50%%;
              background:#fff;border:2px solid var(--primary)}
.tl .n.dim:before{border-color:#CBD5E4}
.footbar{flex:0 0 auto;background:#fff;border-top:1px solid var(--line);padding:9px 16px 10px;display:flex;gap:10px}
.btn{flex:1;height:42px;border-radius:11px;display:flex;align-items:center;justify-content:center;
     font-size:14.5px;font-weight:600}
.btn.p{background:linear-gradient(135deg,#2C63E8,#4B8BFF);color:#fff;box-shadow:0 6px 16px rgba(44,99,232,.3)}
.btn.g{background:#F1F4FA;color:var(--ink2)}
.dash{border:1.2px dashed #C9D5E8;border-radius:12px;background:linear-gradient(180deg,#FBFDFF,#F6F9FF)}
.legend{display:flex;gap:10px;font-size:10.5px;color:var(--ink2)}
.legend i{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:3px;vertical-align:middle}
.note{font-size:10px;color:var(--ink3);line-height:1.5}
.radar-lab{font-size:9.5px;fill:#5C6B82}
.tick{font-size:9px;fill:#93A0B4}
"""


def h(s):
    return s


# ---------------- SVG 组件 ----------------
def trend_chart(w=311, hh=132):
    rates = [91.43, 87.96, 92.82, 90.56, 92.09, 91.37, 90.49, 92.39, 91.76]
    ranks = [5, 4, 6, 12, 10, 8, 9, 9, 7]
    padl, padr, padt, padb = 26, 30, 14, 20
    iw, ih = w - padl - padr, hh - padt - padb
    n = len(rates)
    xs = [padl + iw * i / (n - 1) for i in range(n)]
    ymin, ymax = 85.0, 94.0
    ys = [padt + ih * (1 - (v - ymin) / (ymax - ymin)) for v in rates]
    rmin, rmax = 0, 14
    ry = [padt + ih * (1 - (rmax - v) / (rmax - rmin)) for v in ranks]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    rpts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ry))
    area = f"{xs[0]:.1f},{padt+ih:.1f} " + pts + f" {xs[-1]:.1f},{padt+ih:.1f}"
    g = []
    g.append(f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">')
    g.append('<defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0" stop-color="#3F7BFF" stop-opacity=".26"/>'
             '<stop offset="1" stop-color="#3F7BFF" stop-opacity="0"/></linearGradient></defs>')
    for i, val in enumerate([86, 88, 90, 92, 94]):
        y = padt + ih * (1 - (val - ymin) / (ymax - ymin))
        g.append(f'<line x1="{padl}" y1="{y:.1f}" x2="{w-padr}" y2="{y:.1f}" stroke="#EFF2F8" stroke-width="0.8"/>')
        g.append(f'<text class="tick" x="{padl-6}" y="{y+3:.1f}" text-anchor="end">{val}%</text>')
    g.append(f'<polygon points="{area}" fill="url(#ga)"/>')
    g.append(f'<polyline points="{rpts}" fill="none" stroke="#C3CEE0" stroke-width="1.4" stroke-dasharray="3 3"/>')
    g.append(f'<polyline points="{pts}" fill="none" stroke="#2E6BF0" stroke-width="2.2" stroke-linejoin="round"/>')
    for x, y, v, rk in zip(xs, ys, rates, ranks):
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#fff" stroke="#2E6BF0" stroke-width="2"/>')
    g.append(f'<circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="4.6" fill="#2E6BF0" opacity=".16"/>')
    for x, y, rk in zip(xs, ry, ranks):
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="#B7C4D8"/>')
        g.append(f'<text class="tick" x="{x:.1f}" y="{y-6:.1f}" text-anchor="middle" fill="#8D97A8">{rk}</text>')
    for i, lab in enumerate(["初一期中", "初一下期中", "初二上期中", "初二下期中", "初三上期中"]):
        idx = [0, 2, 4, 6, 8][i]
        g.append(f'<text class="tick" x="{xs[idx]:.1f}" y="{hh-6}" text-anchor="middle">{lab}</text>')
    g.append('</svg>')
    return "".join(g)


def radar_chart(size=196):
    subs = [("语文", 84.7), ("数学", 91.2), ("英语", 95.5), ("历史", 91.6), ("道法", 93.7), ("物理", 96.0), ("化学", 98.0)]
    cx = cy = size / 2 + 4
    R = size / 2 - 26
    n = len(subs)

    def pt(i, r):
        a = math.radians(-90 + 360 * i / n)
        return cx + r * math.cos(a), cy + r * math.sin(a)

    g = [f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">']
    for k in (0.25, 0.5, 0.75, 1.0):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * k) for i in range(n)))
        g.append(f'<polygon points="{p}" fill="none" stroke="#EDF1F8" stroke-width="0.8"/>')
    for i in range(n):
        x, y = pt(i, R)
        g.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#EDF1F8" stroke-width="0.8"/>')
    # target 95%
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * 0.95 / 1.02) for i in range(n)))
    g.append(f'<polygon points="{p}" fill="none" stroke="#FFB84D" stroke-width="1" stroke-dasharray="3 3"/>')
    # student
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * v / 102) for i, (_, v) in enumerate(subs)))
    g.append(f'<polygon points="{p}" fill="rgba(46,107,240,.16)" stroke="#2E6BF0" stroke-width="1.8"/>')
    for i, (nm, v) in enumerate(subs):
        x, y = pt(i, R * v / 102)
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#2E6BF0"/>')
        lx, ly = pt(i, R + 15)
        anc = "middle"
        if lx > cx + 6:
            anc = "start"
        elif lx < cx - 6:
            anc = "end"
        g.append(f'<text class="radar-lab" x="{lx:.1f}" y="{ly+3:.1f}" text-anchor="{anc}">{nm}</text>')
    g.append('</svg>')
    return "".join(g)


def hbars(items, w=311, rowh=30, vmax=None):
    vmax = vmax or max(float(v) for _, v, _n in items) * 1.25
    g = [f'<svg width="{w}" height="{len(items)*rowh}" viewBox="0 0 {w} {len(items)*rowh}">']
    for i, (nm, v, note) in enumerate(items):
        y = i * rowh
        bw = (w - 96) * float(v) / vmax
        g.append(f'<text x="0" y="{y+13}" font-size="11.5" fill="#101828">{nm}</text>')
        g.append(f'<rect x="38" y="{y+4}" width="{w-96}" height="11" rx="5.5" fill="#F1F4FA"/>')
        g.append(f'<rect x="38" y="{y+4}" width="{bw:.1f}" height="11" rx="5.5" fill="url(#bg1)"/>')
        g.append(f'<text x="{w}" y="{y+13}" font-size="11.5" font-weight="700" fill="#101828" text-anchor="end">{v}</text>')
        g.append(f'<text x="{w}" y="{y+23}" font-size="9" fill="#93A0B4" text-anchor="end">{note}</text>')
    g.insert(1, '<defs><linearGradient id="bg1" x1="0" y1="0" x2="1" y2="0">'
                '<stop offset="0" stop-color="#F6484F"/><stop offset="1" stop-color="#FF9A6B"/></linearGradient></defs>')
    g.append('</svg>')
    return "".join(g)


def donut(pct=62, size=92, color="#2E7BF6", label="稳"):
    r = size / 2 - 7
    circ = 2 * math.pi * r
    g = [f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">']
    g.append(f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="#EFF2F8" stroke-width="7"/>')
    g.append(f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="{color}" stroke-width="7" '
             f'stroke-linecap="round" stroke-dasharray="{circ*pct/100:.1f} {circ:.1f}" '
             f'transform="rotate(-90 {size/2} {size/2})"/>')
    g.append(f'<text x="{size/2}" y="{size/2+2}" text-anchor="middle" font-size="19" font-weight="700" fill="#101828">{pct}%</text>')
    g.append(f'<text x="{size/2}" y="{size/2+16}" text-anchor="middle" font-size="9" fill="#93A0B4">录取概率</text>')
    g.append('</svg>')
    return "".join(g)


def line5(w=311, hh=104):
    years = ["2022", "2023", "2024", "2025", "2026"]
    lines = [508, 516, 522, 528, 531]
    plan = [900, 900, 950, 950, 1000]
    padl, padr, padt, padb = 30, 26, 12, 18
    iw, ih = w - padl - padr, hh - padt - padb
    n = len(lines)
    xs = [padl + iw * i / (n - 1) for i in range(n)]
    ymin, ymax = min(lines) - 6, max(lines) + 6
    ys = [padt + ih * (1 - (v - ymin) / (ymax - ymin)) for v in lines]
    g = [f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">']
    pmax = max(plan)
    for i, p in enumerate(plan):
        bh = ih * 0.42 * p / pmax
        g.append(f'<rect x="{xs[i]-10:.1f}" y="{padt+ih-bh:.1f}" width="20" height="{bh:.1f}" rx="2" fill="#E8EFFC"/>')
    g.append('<text class="tick" x="0" y="10" fill="#B4BFD0">计划</text>')
    for i in range(n - 1):
        g.append(f'<line x1="{xs[i]:.1f}" y1="{ys[i]:.1f}" x2="{xs[i+1]:.1f}" y2="{ys[i+1]:.1f}" stroke="#2E6BF0" stroke-width="2"/>')
    for x, y, v in zip(xs, ys, lines):
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#fff" stroke="#2E6BF0" stroke-width="2"/>')
        g.append(f'<text x="{x:.1f}" y="{y-8:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1F4DD8">{v}</text>')
    for x, yr in zip(xs, years):
        g.append(f'<text class="tick" x="{x:.1f}" y="{hh-3}" text-anchor="middle">{yr}</text>')
    g.append('</svg>')
    return "".join(g)


def ladder(w=311, hh=118, est=562):
    rows = [("志愿1", 590), ("2", 585), ("3", 578), ("4", 572), ("5", 568), ("6", 566),
            ("7", 562), ("8", 556), ("9", 552), ("10", 548), ("11", 540), ("12", 532)]
    vmin, vmax = 525, 595
    padl, padr, padt, padb = 30, 8, 16, 16
    iw, ih = w - padl - padr, hh - padt - padb
    y = lambda v: padt + ih * (1 - (v - vmin) / (vmax - vmin))
    xs = [padl + iw * i / 11 for i in range(12)]
    g = [f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">']
    g.append(f'<rect x="{padl}" y="{y(est):.1f}" width="{iw}" height="14" fill="rgba(46,107,240,.07)"/>')
    g.append(f'<line x1="{padl}" y1="{y(est):.1f}" x2="{w-padr}" y2="{y(est):.1f}" stroke="#2E6BF0" '
             f'stroke-width="1.2" stroke-dasharray="4 3"/>')
    g.append(f'<text x="{w-padr}" y="{y(est)-4:.1f}" font-size="9" fill="#2E6BF0" text-anchor="end">预估 562</text>')
    for i, (lab, v) in enumerate(rows):
        col = C["rush"] if v > est + 12 else (C["steady"] if v >= est - 6 else (C["safe"] if v >= est - 26 else C["fallback"]))
        g.append(f'<line x1="{xs[i]:.1f}" y1="{y(v):.1f}" x2="{xs[i]:.1f}" y2="{padt+ih}" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>')
        g.append(f'<circle cx="{xs[i]:.1f}" cy="{y(v):.1f}" r="3.2" fill="{col}"/>')
        g.append(f'<text class="tick" x="{xs[i]:.1f}" y="{hh-3}" text-anchor="middle">{i+1}</text>')
    g.append('</svg>')
    return "".join(g)


def icon(kind, col="currentColor"):
    p = {
        "home": '<path d="M3.2 10.4 12 3.4l8.8 7v9.3a1.3 1.3 0 0 1-1.3 1.3h-4.6v-6.4H8.1V21H4.5a1.3 1.3 0 0 1-1.3-1.3z"/>',
        "chart": '<path d="M4 20V9M10 20V4M16 20v-8M22 20H2"/>',
        "list": '<path d="M4 6h16M4 12h16M4 18h10"/><circle cx="20" cy="18" r="1.6" fill="'+col+'"/>',
        "doc": '<rect x="4" y="3" width="16" height="18" rx="2.4"/><path d="M8 8h8M8 12h8M8 16h5"/>',
        "me": '<circle cx="12" cy="8" r="3.6"/><path d="M4.5 20.5c0-3.6 3.4-6 7.5-6s7.5 2.4 7.5 6"/>',
    }[kind]
    return (f'<svg class="bt" viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{p}</svg>')


def statusbar():
    return ('<div class="sb"><span>9:41</span><div class="r">'
            '<span class="dot"></span><span class="dot"></span><span class="dot"></span>'
            '<svg width="15" height="11" viewBox="0 0 15 11" fill="currentColor"><path d="M7.5 1.2 14 8H1z"/></svg>'
            '<span class="bar"></span></div></div>')


def navbar(title, right=None, back=False):
    b = ('<div class="back"><svg width="11" height="19" viewBox="0 0 11 19" fill="none" '
         'stroke="#101828" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 1.5 2 9.5l7.5 8"/></svg></div>') if back else ""
    a = f'<div class="act">{right}</div>' if right else ""
    return f'<div class="nav">{b}<h1>{title}</h1>{a}</div>'


def tabbar(active):
    items = [("home", "首页"), ("chart", "成绩"), ("list", "择校"), ("doc", "志愿"), ("me", "我的")]
    out = ['<div class="tab">']
    for i, (k, lab) in enumerate(items):
        on = " on" if i == active else ""
        out.append(f'<div class="it{on}">{icon(k)}{lab}</div>')
    out.append('</div>')
    return "".join(out)
