# -*- coding: utf-8 -*-
"""文档插图（宽幅、高分辨率 HTML→PNG）"""
import os, math, json, subprocess
from mock_base import C

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT = "mock/figs"
os.makedirs(OUT, exist_ok=True)
PJ = json.load(open("projection.json", encoding="utf-8"))

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Microsoft YaHei","PingFang SC",sans-serif;background:#fff}
.fig{background:#fff;padding:26px 30px 22px}
.ft{font-size:15px;font-weight:700;color:#101828;letter-spacing:.3px}
.fs{font-size:11.5px;color:#8D97A8;margin-top:3px}
.legend{display:flex;gap:16px;font-size:11.5px;color:#5C6B82;margin-top:2px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.tick{font-size:10.5px;fill:#93A0B4}
.lab{font-size:11px;fill:#5C6B82}
"""


def trend_fig(w=840, hh=250, labels=True):
    rates = [91.43, 87.96, 92.82, 90.56, 92.09, 91.37, 90.49, 92.39, 91.76]
    ranks = [5, 4, 6, 12, 10, 8, 9, 9, 7]
    names = ["初一上·期中", "初一上·期末", "初一下·期中", "初一下·期末", "初二上·期中",
             "初二上·期末", "初二下·期中", "初二下·期末", "初三上·期中"]
    padl, padr, padt, padb = 52, 46, 22, 14 if not labels else 42
    iw, ih = w - padl - padr, hh - padt - padb
    n = len(rates)
    xs = [padl + iw * i / (n - 1) for i in range(n)]
    ymin, ymax = 86.0, 94.0
    ys = [padt + ih * (1 - (v - ymin) / (ymax - ymin)) for v in rates]
    rymax = 15
    ry = [padt + ih * (1 - (rymax - v) / rymax) for v in ranks]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    rpts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ry))
    g = [f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">']
    g.append('<defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0" stop-color="#3F7BFF" stop-opacity=".22"/>'
             '<stop offset="1" stop-color="#3F7BFF" stop-opacity="0"/></linearGradient></defs>')
    for val in [86, 88, 90, 92, 94]:
        y = padt + ih * (1 - (val - ymin) / (ymax - ymin))
        g.append(f'<line x1="{padl}" y1="{y:.1f}" x2="{w-padr}" y2="{y:.1f}" stroke="#F0F3F9" stroke-width="1"/>')
        g.append(f'<text class="tick" x="{padl-8}" y="{y+4:.1f}" text-anchor="end">{val}%</text>')
    for val in [0, 5, 10, 15]:
        y = padt + ih * (1 - (rymax - val) / rymax)
        g.append(f'<text class="tick" x="{w-padr+8}" y="{y+4:.1f}" text-anchor="start">{val}</text>')
    g.append(f'<text class="tick" x="{w-padr+8}" y="{padt-8}" text-anchor="start">校排</text>')
    g.append(f'<polygon points="{xs[0]:.1f},{padt+ih:.1f} {pts} {xs[-1]:.1f},{padt+ih:.1f}" fill="url(#ga)"/>')
    g.append(f'<polyline points="{rpts}" fill="none" stroke="#C7D2E3" stroke-width="1.6" stroke-dasharray="4 4"/>')
    g.append(f'<polyline points="{pts}" fill="none" stroke="#2E6BF0" stroke-width="2.6" stroke-linejoin="round"/>')
    for i, (x, y, v) in enumerate(zip(xs, ys, rates)):
        anc = "start" if i == 0 else ("end" if i == len(rates) - 1 else "middle")
        dx = 3 if i == 0 else (-3 if i == len(rates) - 1 else 0)
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#fff" stroke="#2E6BF0" stroke-width="2.4"/>')
        g.append(f'<text x="{x+dx:.1f}" y="{y-11:.1f}" text-anchor="{anc}" font-size="10.5" font-weight="700" fill="#1F4DD8">{v:.1f}</text>')
    for x, y, r_ in zip(xs, ry, ranks):
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#B9C6DA"/>')
    if labels:
        for x, nm in zip(xs, names):
            g.append(f'<text class="tick" x="{x:.1f}" y="{hh-14}" text-anchor="middle">{nm}</text>')
    g.append(f'<line x1="{padl}" y1="{padt+ih}" x2="{w-padr}" y2="{padt+ih}" stroke="#E4E9F2"/>')
    g.append('</svg>')
    return "".join(g)


def x_labels_html(w=830, padl=52, padr=46):
    names = ["初一上期中", "初一上期末", "初一下期中", "初一下期末", "初二上期中",
             "初二上期末", "初二下期中", "初二下期末", "初三上期中"]
    iw = w - padl - padr
    cells = "".join(
        f'<div style="position:absolute;left:{iw*i/8:.1f}px;transform:translateX(-50%);'
        f'white-space:nowrap">{n}</div>' for i, n in enumerate(names))
    return (f'<div style="position:relative;height:16px;margin-left:{padl}px;width:{iw}px;'
            f'font-size:10.5px;color:#93A0B4;margin-top:6px">{cells}</div>')


def radar_fig(size=250):
    subs = [("语文", 84.68), ("数学", 91.22), ("英语", 95.49), ("历史", 91.59),
            ("道法", 93.67), ("物理", 96.0), ("化学", 98.0)]
    cx = cy = size / 2
    R = size / 2 - 42
    n = len(subs)

    def pt(i, r):
        a = math.radians(-90 + 360 * i / n)
        return cx + r * math.cos(a), cy + r * math.sin(a)

    g = [f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">']
    for k in (0.25, 0.5, 0.75, 1.0):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * k) for i in range(n)))
        g.append(f'<polygon points="{p}" fill="none" stroke="#EDF1F8" stroke-width="1"/>')
    for i in range(n):
        x, y = pt(i, R)
        g.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#EDF1F8" stroke-width="1"/>')
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * 0.95 / 1.02) for i in range(n)))
    g.append(f'<polygon points="{p}" fill="none" stroke="#FFB84D" stroke-width="1.3" stroke-dasharray="4 3"/>')
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * v / 102) for i, (_, v) in enumerate(subs)))
    g.append(f'<polygon points="{p}" fill="rgba(46,107,240,.15)" stroke="#2E6BF0" stroke-width="2.2"/>')
    for i, (nm, v) in enumerate(subs):
        x, y = pt(i, R * v / 102)
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#2E6BF0"/>')
        lx, ly = pt(i, R + 14)
        anc = "middle"
        if lx > cx + 8:
            anc = "start"
        elif lx < cx - 8:
            anc = "end"
        g.append(f'<text x="{lx:.1f}" y="{ly+4:.1f}" text-anchor="{anc}" font-size="11.5" fill="#5C6B82">{nm}</text>')
    g.append('</svg>')
    return "".join(g)


def bars_fig(w=470):
    items = [(s["name"], s["gap"], s["full"], s["mean"]) for s in PJ["subjects"]]
    rowh = 34
    hh = len(items) * rowh
    vmax = max(max(0, v) for _, v, _, _ in items) * 1.15
    g = [f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">',
         '<defs><linearGradient id="gb" x1="0" y1="0" x2="1" y2="0">'
         '<stop offset="0" stop-color="#F6484F"/><stop offset="1" stop-color="#FFA477"/></linearGradient>'
         '<linearGradient id="gc" x1="0" y1="0" x2="1" y2="0">'
         '<stop offset="0" stop-color="#0FA97B"/><stop offset="1" stop-color="#7FE0BE"/></linearGradient></defs>']
    bx, bw = 56, w - 56 - 96
    for i, (nm, gap, full, mean) in enumerate(items):
        y = i * rowh
        g.append(f'<text x="0" y="{y+21}" font-size="12" fill="#101828">{nm}</text>')
        g.append(f'<rect x="{bx}" y="{y+11}" width="{bw}" height="13" rx="6.5" fill="#F2F5FA"/>')
        if gap > 0:
            wpx = bw * gap / vmax
            g.append(f'<rect x="{bx}" y="{y+11}" width="{wpx:.1f}" height="13" rx="6.5" fill="url(#gb)"/>')
        else:
            wpx = bw * abs(gap) / vmax
            g.append(f'<rect x="{bx}" y="{y+11}" width="{wpx:.1f}" height="13" rx="6.5" fill="url(#gc)"/>')
        g.append(f'<text x="{w-42}" y="{y+22}" font-size="12" font-weight="700" fill="#101828" text-anchor="end">{gap:+.1f}</text>')
        g.append(f'<text x="{w}" y="{y+22}" font-size="9.5" fill="#93A0B4" text-anchor="end">满分{full}</text>')
    g.append('</svg>')
    return "".join(g)


def ia_fig(w=980):
    groups = [
        ("① 首页 · 竞争力总览", ["预估分与区间", "校排位与百分位", "三段定位", "待办提醒"], "#2E6BF0", "#EDF4FF"),
        ("② 成绩 · 档案与分析", ["成绩录入", "趋势与波动", "学科诊断", "提分路径", "生地专项"], "#0FA97B", "#E9F9F3"),
        ("③ 择校 · 学校库", ["筛选与搜索", "5 年 AC 线", "招生计划", "名额分配名额", "对比与收藏"], "#F6484F", "#FFF0F0"),
        ("④ 志愿 · 组卷与体检", ["12 普高志愿", "名额分配志愿", "智能组卷", "梯度体检", "模拟投档"], "#7A5AF8", "#F2EEFF"),
        ("⑤ 我的 · 档案与设置", ["考生档案", "数据来源", "方案管理", "提醒设置"], "#7A8AA3", "#F1F4F8"),
    ]
    g = [f'<svg width="{w}" height="300" viewBox="0 0 {w} 300">']
    # 顶层
    g.append('<rect x="360" y="0" width="260" height="42" rx="10" fill="#101828"/>')
    g.append('<text x="490" y="27" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">小程序（海湾中学版）</text>')
    g.append('<line x1="490" y1="42" x2="490" y2="62" stroke="#CBD5E4" stroke-width="1.5"/>')
    g.append('<line x1="98" y1="62" x2="880" y2="62" stroke="#CBD5E4" stroke-width="1.5"/>')
    x0, gap = 98, 196
    for i, (title, items, col, bg) in enumerate(groups):
        x = x0 + i * gap
        g.append(f'<line x1="{x}" y1="62" x2="{x}" y2="80" stroke="#CBD5E4" stroke-width="1.5"/>')
        g.append(f'<rect x="{x-78}" y="80" width="156" height="34" rx="9" fill="{col}"/>')
        g.append(f'<text x="{x}" y="102" text-anchor="middle" font-size="11.5" font-weight="700" fill="#fff">{title}</text>')
        for j, it in enumerate(items):
            y = 126 + j * 31
            g.append(f'<line x1="{x}" y1="{y-12 if j else 114}" x2="{x}" y2="{y-12}" stroke="#E4E9F2" stroke-width="1"/>')
            g.append(f'<rect x="{x-66}" y="{y-12}" width="132" height="26" rx="7" fill="{bg}" stroke="{col}" stroke-opacity=".22"/>')
            g.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" font-size="10.5" fill="#334155">{it}</text>')
    g.append('</svg>')
    return "".join(g)


def algo_fig(w=980):
    g = [f'<svg width="{w}" height="330" viewBox="0 0 {w} 330">']
    cols = [("#EDF4FF", "#2E6BF0", "① 位次映射"), ("#FFF7E6", "#B45309", "② 分数-位次阶梯"), ("#E9F9F3", "#0FA97B", "③ 概率与组卷")]
    for i, (bg, col, t) in enumerate(cols):
        x = 20 + i * 325
        g.append(f'<rect x="{x}" y="0" width="290" height="26" rx="8" fill="{bg}"/>')
        g.append(f'<text x="{x+145}" y="18" text-anchor="middle" font-size="12" font-weight="700" fill="{col}">{t}</text>')
        g.append(f'<rect x="{x}" y="34" width="290" height="196" rx="12" fill="#fff" stroke="{col}" stroke-opacity=".18"/>')
        if i < 2:
            g.append(f'<path d="M{x+292} 132 l12 0 m-5 -5 l5 5 l-5 5" stroke="#B9C6DA" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    # 1
    g.append('<text x="42" y="66" font-size="11" fill="#5C6B82">输入</text>')
    g.append('<rect x="42" y="74" width="246" height="30" rx="7" fill="#F5F8FF"/><text x="56" y="94" font-size="11" fill="#101828">校排名 r、年级人数 N</text>')
    g.append('<text x="42" y="128" font-size="11" fill="#5C6B82">标定量（本校历年）</text>')
    g.append('<rect x="42" y="136" width="246" height="46" rx="7" fill="#F5F8FF"/>')
    g.append('<text x="56" y="154" font-size="10.5" fill="#101828">四大达线人数 n₁ · 八大 n₂ · 公办 n₃</text>')
    g.append('<text x="56" y="172" font-size="10.5" fill="#101828">＋ 全市 AC 考生数</text>')
    g.append('<text x="42" y="206" font-size="11" fill="#5C6B82">输出：全市百分位 p</text>')
    # 2
    g.append('<text x="350" y="66" font-size="11" fill="#5C6B82">由 AC 类招生计划累积构建的阶梯</text>')
    heights = [66, 58, 51, 44, 37, 30, 24, 18]
    for k, hgt in enumerate(heights):
        g.append(f'<rect x="{352+k*30}" y="{188-hgt}" width="21" height="{hgt}" rx="3" fill="#FFD8A8"/>')
    g.append('<path d="M348 188 h248" stroke="#E4E9F2"/>')
    g.append('<text x="350" y="206" font-size="10.5" fill="#101828">位次靠前 → 分数高（查表插值）</text>')
    g.append('<text x="592" y="206" font-size="10" fill="#B45309" text-anchor="end">位次 →</text>')
    # 3
    g.append('<text x="672" y="66" font-size="11" fill="#5C6B82">每校 p = P(预估分 ≥ 该校线)</text>')
    for k, (t, p, c) in enumerate([("冲", "0.15–0.45", "#F6484F"), ("稳", "0.45–0.80", "#2E6BF6"), ("保", "0.80–0.95", "#0FA97B"), ("兜底", "≥0.95", "#7A8AA3")]):
        y = 76 + k * 30
        g.append(f'<rect x="672" y="{y}" width="34" height="22" rx="6" fill="{c}" opacity=".12"/>')
        g.append(f'<text x="689" y="{y+15}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c}">{t}</text>')
        g.append(f'<text x="716" y="{y+15}" font-size="10.5" fill="#101828">p = {p}</text>')
    g.append('<text x="672" y="206" font-size="10.5" fill="#101828">组卷：3 冲 / 5 稳 / 3 保 / 1 兜底</text>')
    # 底部公式
    g.append('<rect x="20" y="248" width="940" height="70" rx="12" fill="#F8FAFD" stroke="#E4E9F2"/>')
    g.append('<text x="40" y="272" font-size="11.5" font-weight="700" fill="#101828">核心换算式</text>')
    g.append('<text x="40" y="294" font-size="11" fill="#334155">p = 1 − r / N  →  分段锚定（n₁/n₂/n₃）→  全市百分位  →  查 AC 分数-位次阶梯  →  预估分区间 [P10, P90]</text>')
    g.append('<text x="40" y="310" font-size="10" fill="#93A0B4">名额分配：单独以 (本校, 高中, AC类) 三元组的计划数与校内分数排名计算命中概率，控制线仅作资格过滤</text>')
    g.append('</svg>')
    return "".join(g)


def plan_fig(w=980):
    vols = [("1", "深圳中学", "冲"), ("2", "实验学校", "稳"), ("3", "深外", "稳"), ("4", "红岭中学", "稳"),
            ("5", "宝安中学", "稳"), ("6", "深大附中", "保"), ("7", "南山外国语", "保"), ("8", "深二高", "保"),
            ("9", "实验光明", "保"), ("10", "省实深圳", "兜"), ("11", "华附龙岗", "兜"), ("12", "燕川中学", "兜")]
    cmap = {"冲": ("#F6484F", "#FFF0F0"), "稳": ("#2E6BF6", "#EDF4FF"), "保": ("#0FA97B", "#E9F9F3"), "兜": ("#7A8AA3", "#F1F4F8")}
    g = [f'<svg width="{w}" height="250" viewBox="0 0 {w} 250">']
    g.append('<rect x="20" y="10" width="290" height="30" rx="8" fill="#FFF7E6" stroke="#F79009" stroke-dasharray="5 4"/>')
    g.append('<text x="34" y="30" font-size="11.5" font-weight="700" fill="#B45309">名额分配批：1 个志愿 = 上限锚</text>')
    g.append('<text x="330" y="30" font-size="11" fill="#8D97A8">↓ 录取即锁定，后续 12 个志愿作废</text>')
    y = 60
    for i, (no, nm, tag) in enumerate(vols):
        x = 20 + (i % 6) * 160
        yy = y + (i // 6) * 92
        col, bg = cmap[tag]
        g.append(f'<rect x="{x}" y="{yy}" width="146" height="76" rx="10" fill="{bg}" stroke="{col}" stroke-opacity=".3"/>')
        g.append(f'<circle cx="{x+20}" cy="{yy+20}" r="10" fill="{col}"/>')
        g.append(f'<text x="{x+20}" y="{yy+24}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">{no}</text>')
        g.append(f'<text x="{x+38}" y="{yy+24}" font-size="11.5" font-weight="600" fill="#101828">{nm}</text>')
        g.append(f'<text x="{x+16}" y="{yy+48}" font-size="10" fill="{col}">{tag}</text>')
        g.append(f'<rect x="{x+16}" y="{yy+56}" width="{100 * (1 - i / 15):.0f}" height="5" rx="2.5" fill="{col}" opacity=".55"/>')
        g.append(f'<text x="{x+132}" y="{yy+62}" font-size="9.5" fill="#93A0B4" text-anchor="end">p</text>')
    g.append('<text x="20" y="242" font-size="10.5" fill="#8D97A8">前段稀疏（前 10 名只占 7 席）· 后段加密（571→570 也保留）· 末位为兜底，落差可放宽</text>')
    g.append('</svg>')
    return "".join(g)


FIGS = [("trend", 900, 372),
        ("diag", 1000, 386),
        ("ia", 1040, 350),
        ("algo", 1040, 430),
        ("plan", 1040, 372)]


def build():
    for name, w, hh in FIGS:
        if name == "diag":
            body = (f'<div class="fig"><div style="display:flex;gap:26px;align-items:flex-start">'
                    f'<div><div style="text-align:center"><div class="ft" style="margin-bottom:2px">七科得分率结构</div>'
                    f'<div class="fs" style="margin-bottom:4px">蓝线为当前 · 橙虚线为 95% 目标</div></div>'
                    f'{radar_fig(280)}</div><div style="flex:1">'
                    f'<div class="ft" style="margin-bottom:2px">失分池（相对 95% 目标，单位：分）</div>'
                    f'<div class="fs" style="margin-bottom:12px">红色为未达目标 · 绿色为已超额完成</div>'
                    f'{bars_fig(460)}</div></div></div>')
        elif name == "trend":
            body = (f'<div class="fig"><div class="ft">中考七科得分率与校内排名</div>'
                    f'<div class="fs">2024.11 – 2026.11 · 9 场大考 · 得分率为当场满分归一化</div>'
                    f'<div style="margin-top:8px">{trend_fig(830, 250, labels=False)}</div>'
                    f'{x_labels_html(830, 52, 46)}</div>')
        elif name == "ia":
            body = f'<div class="fig"><div class="ft">信息架构：5 个一级 Tab · 23 个二级页面</div>' \
                   f'<div class="fs" style="margin-bottom:10px">底部 Tab 固定 5 项，志愿期可让「志愿」Tab 带红点强提醒</div>{ia_fig(980)}</div>'
        elif name == "algo":
            body = f'<div class="fig"><div class="ft">排位换算与组卷引擎：三段式</div>' \
                   f'<div class="fs" style="margin-bottom:10px">位次法为主 · 分数-位次阶梯表为辅 · 概率化输出</div>{algo_fig(980)}</div>'
        else:
            body = f'<div class="fig"><div class="ft">12 个平行志愿的结构化组卷</div>' \
                   f'<div class="fs" style="margin-bottom:10px">名额分配志愿独立于第一批，作为「上限锚」单独决策</div>{plan_fig(980)}</div>'
        html = (f'<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head>'
                f'<body>{body}</body></html>')
        fp = os.path.join(OUT, f"{name}.html")
        open(fp, "w", encoding="utf-8").write(html)
        png = os.path.abspath(os.path.join("mock/shots", f"{name}.png"))
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=2", f"--window-size={w},{hh}",
                        f"--screenshot={png}", "--virtual-time-budget=2500",
                        "file:///" + os.path.abspath(fp).replace("\\", "/")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        print("ok" if os.path.exists(png) else "FAIL", png)


if __name__ == "__main__":
    build()
