# -*- coding: utf-8 -*-
"""生成单文件可运行 H5：志愿参谋.html（双击即用，无需服务器）"""

import json as _json
_FACTS = _json.load(open("data/facts.json", encoding="utf-8"))
_FACTS_JS = _json.dumps(_FACTS, ensure_ascii=False)
_LIYONG_JS = _json.dumps(_json.load(open("data/liyong_2026.json", encoding="utf-8")), ensure_ascii=False)
_IND26_JS = _json.dumps(_json.load(open("data/indicator_2026.json", encoding="utf-8")), ensure_ascii=False)
_IND25_JS = _json.dumps(_json.load(open("data/indicator_2025.json", encoding="utf-8")), ensure_ascii=False)
_IND25T_JS = _json.dumps(_json.load(open("data/indicator_2025_total.json", encoding="utf-8")), ensure_ascii=False)
_UI_JS = open("app_ui.js", encoding="utf-8").read()
_GAP_JS = _json.dumps(_json.load(open("data/export_gaps.json", encoding="utf-8")), ensure_ascii=False)

import json, io
from school_profiles import PROFILES
from school_extras import EXTRAS
from school_metrics import METRICS

R = json.load(open("lines_2022_2026.json", encoding="utf-8"))
WR_BASE = 0.0625          # 2025 全市 AC 类走读占比 = 3498 / 55987
WR_FALLBACK = 0.048       # 未匹配学校的经验中位数
QI = {"深中": 8, "深实验": 2, "深外": 3, "深高级": 4,
      "红岭中学": 5, "宝安中学": 4, "新安中学": 6}   # 本校名额分配名额（公开数据）

# 分数段经验波动 σ_L（与前端 SIGMA_L 同表，2022–2026 回归）
_SIG = [(585, 2.4), (570, 3.7), (555, 6.4), (540, 11.3), (520, 15.1), (0, 15.6)]
def _band_sigma(line):
    for lo, v in _SIG:
        if line >= lo:
            return v
    return 15.6

rows = []
ACD = {}
for x in R:
    if not x.get("l26"):
        continue
    l24, l25, l26 = x.get("l24"), x.get("l25"), x["l26"]
    ctrl = None
    if l24 and l25:
        ctrl = round((l24 * 630 / 610 + l25 * 630 / 610 + l26) / 3) - 20
    w25 = x.get("w25r")
    # AC / D 分类走读占比：优先 2026 计划表实测，缺则退回 2025
    wac = x.get("w26ac") or x.get("w25ac") or w25
    wd  = x.get("w26d")  or x.get("w25d")  or w25
    plan_use = x.get("p26") or x.get("plan25") or 0
    # AC / D 招生计划：直接用计划表的实测拆分，不再从总数估算
    acT = x.get("acT26")
    dT  = x.get("dT26")
    if acT is None: acT = plan_use
    if dT  is None: dT = 0
    plan = acT
    # AC 名额分配：实测值优先，缺失按 0.5×AC计划×0.94% 估
    q = QI.get(x["name"]) or (max(1, round(0.5 * acT * 0.0094)) if acT else 4)
    # D 名额分配：0.5×D计划×宝安区D考生占比(21%，不足 1 个按 1 个)
    qD = max(1, round(0.5 * dT * 0.21)) if dT else 0
    # D 类线：优先用 2026 实测值（联网核查），缺失才回退到「AC 线 + 上浮」估算
    def dlt(v):
        if not v: return 0
        return 0 if v >= 585 else round(28 * ((585 - v) / 93) ** 0.85)
    _d26, _dw26 = x.get("d26"), x.get("dw26")
    dl = _d26 if _d26 else l26 + dlt(l26)
    if _dw26:
        dw = _dw26
    else:
        dw = (x.get("w26") + dlt(x.get("w26"))) if x.get("w26") else 0
    # 录取线年际波动 σ_L（2022–2026，折算 630）
    vals = []
    for k, yr in (("l22", 2022), ("l23", 2023), ("l24", 2024), ("l25", 2025), ("l26", 2026)):
        v = x.get(k)
        if v:
            vals.append(v if yr >= 2026 else v * 630 / 610)
    band_sig = _band_sigma(l26)
    if len(vals) >= 3:
        # 稳健估计：中位数绝对偏差（MAD），单个异常年份/结构性突变不会带偏；
        # 上限取该分数段实测波动——单校波动不可能长期高于同段整体
        sv = sorted(vals)
        med = sv[len(sv) // 2]
        mad = sorted(abs(v - med) for v in vals)[len(vals) // 2]
        sl = max(2.0, min(round(mad * 1.4826, 1), band_sig))
    else:
        sl = band_sig    # 历史不足 3 年 → 用分数段经验值
    # 录取位次 ≈ 前序学校学位累计（含本校）
    cum = None
    rows.append([x["name"], x.get("rank") or 0, l26, x.get("w26") or 0,
                 round(wac, 4) if wac is not None else 0,
                 ctrl if ctrl else 0, q, qD,
                 x.get("walk25") or 0, plan, dl, dw, (round(sl, 1) if sl is not None else None), 0,
                 x.get("d25") or 0, 0, round(wd, 4) if wd is not None else 0])
    # [14] = 2025 年 D 类线（折算 630），仅用于 D 类排名；[15] 预留
    ACD[x["name"]] = (acT, dT, int(round(acT * (wac or 0))), int(round(dT * (wd or 0))))
# 全走读学校（无宿舍）：住宿线与走读线同分，走读占比 100%
_NO_DORM = {n for n, m in METRICS.items() if m[5] or m[3] == 0}
for r in rows:
    if r[0] in _NO_DORM:
        r[3] = r[2]          # AC 走读线 = 住宿线
        r[11] = r[10]        # D 走读线 = D 住宿线
        r[4] = 1.0           # 走读占比 100%
        r[16] = 1.0

rows.sort(key=lambda r: -r[2])
while rows and rows[-1][2] < 400:
    rows.pop()

# 2026 / 2025 全市 AC 排名（同一年内按录取线排序）
def _ranks(key):
    ys = sorted([(x["name"], x.get(key)) for x in R if x.get(key)], key=lambda t: -t[1])
    return {n: i for i, (n, _) in enumerate(ys, 1)}

RK26 = _ranks("l26")
RK25 = _ranks("l25")

# 累计学位位次（录取位次 ≈ 前序学位累计）
acc = 0
for r in rows:
    acc += (r[9] or 0)
    r[13] = acc
    r.append(RK26.get(r[0], 0))   # [17] 2026 排名
    r.append(RK25.get(r[0], 0))   # [18] 2025 排名
    ac, dd, acw, dw_ = ACD.get(r[0], (0, 0, 0, 0))
    r.append(ac)                  # [19] AC 招生计划
    r.append(dd)                  # [20] D  招生计划
    r.append(acw)                 # [21] AC 走读人数
    r.append(dw_)                 # [22] D  走读人数

# 5 年线 + 当年全市排位（按当年可得的 AC 线排序）
seq = []
for x in R:
    seq.append((x["name"], {2022: x.get("l22"), 2023: x.get("l23"), 2024: x.get("l24"),
                            2025: x.get("l25"), 2026: x.get("l26")}))
rank_of = {}
for y in (2022, 2023, 2024, 2025, 2026):
    ys = sorted([(n, v[y]) for n, v in seq if v.get(y)], key=lambda t: -t[1])
    for i, (n, _) in enumerate(ys, 1):
        rank_of.setdefault(n, {})[y] = i

# [23] 2023 年 AC 录取排名、[24] 2023 年 AC 线
# 用途：特控率 / 600 分率 是 2026 年高考成绩，对应的是 2023 年入学的那批学生；
# 把「2023 年的入口排名」摆在同一张表里，才能判断「出口好」是加工能力强，还是当年生源本来就强。
_l23 = {n: v.get(2023) for n, v in seq}
for r in rows:
    r.append(rank_of.get(r[0], {}).get(2023, 0))
    r.append(_l23.get(r[0]) or 0)

DATA = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
# ---- 构建期校验：新校不应带出口数据（首届高考 ≤ 2026 才可能有） ----
def _verify_export():
    import sys as _sys
    _sys.path.insert(0, ".")
    from school_metrics import METRICS as _M
    _fy = {}
    for _x in R:
        for _k, _yr in (("l22", 2022), ("l23", 2023), ("l24", 2024), ("l25", 2025), ("l26", 2026)):
            if _x.get(_k):
                _fy[_x["name"]] = _yr
                break
    _bad = []
    _renamed = {"龙岗二高"}   # 原布吉高级，2025 年更名，录取线数据自 2026 起
    for _n, _v in _M.items():
        _has = _v[0] is not None or _v[1] is not None
        _y = _fy.get(_n)
        if _has and _n not in _renamed and (_y is None or _y + 3 > 2026):
            _bad.append((_n, _y, _v[0], _v[1]))
    if _bad:
        print("  ⚠ 出口数据校验：以下学校的录取线显示首届高考晚于 2026，却带有出口数据")
        for _n, _y, _t, _p in _bad:
            print("     %s 首招 %s 特控 %s 600率 %s" % (_n, _y, _t, _p))
    return _bad

_verify_export()

# ---- 构建期校验：住宿标记必须与招生计划一致 ----
def _verify_dorm():
    bad = []
    for r in rows:
        name = r[0]
        total = (r[19] or 0) + (r[20] or 0)
        walk = (r[21] or 0) + (r[22] or 0)
        stay = total - walk
        m = METRICS.get(name)
        if not m:
            continue
        beds, noDorm = m[3], m[5]
        if noDorm and stay > 0:
            bad.append(f"{name}: 标记全走读，但有 {stay} 个住宿计划")
        if beds == 0 and stay > 0:
            bad.append(f"{name}: beds=0，但有 {stay} 个住宿计划")
        if not noDorm and beds is None and stay > 0:
            bad.append(f"{name}: 有 {stay} 个住宿计划但没填几人间")
    return bad

_dorm_issues = _verify_dorm()
if _dorm_issues:
    print("⚠️ 住宿数据不一致：")
    for x in _dorm_issues:
        print("   ", x)

# 只有结构化数据、没有画像条目的新校：补 区 / 建校年
EXTRA_INFO = {
    "高级创新": {"y": 2022, "d": "龙岗"}, "高级理慧": {"y": 2022, "d": "龙岗"},
    "高级有为": {"y": 2023, "d": "龙岗"}, "高级文博": {"y": 2022, "d": "龙岗"},
    "深外弘知": {"y": 2022, "d": "光明"}, "深外致远": {"y": 2022, "d": "光明"},
    "深外理工": {"y": 2023, "d": "光明"}, "深外博雅": {"y": 2022, "d": "光明"},
    "实验至臻": {"y": 2023, "d": "坪山"}, "实验明理": {"y": 2022, "d": "坪山"},
    "实验卓越": {"y": 2022, "d": "坪山"}, "实验崇文": {"y": 2022, "d": "坪山"},
    "深中科技": {"y": 2024, "d": "深汕"}, "深中实验": {"y": 2024, "d": "深汕"},
    "深中数理": {"y": 2023, "d": "深汕"},
    "益新中学": {"y": 2026, "d": "龙华"}, "启元中学": {"y": 2026, "d": "龙岗"},
    "翠园东门": {"y": 2025, "d": "罗湖"},
}

def _metric(name):
    m = METRICS.get(name) or (None,) * 7
    return {"tk": m[0], "p600": m[1], "n600": m[2], "beds": m[3],
            "ctN": m[4], "noDorm": m[5], "mnote": m[6],
            "ctA": (m[7] if len(m) > 7 else False)}

# PROF 覆盖两边的并集：画像库 84 所 + 结构化数据 100 所，
# 否则新校只有 METRICS 没有 PROFILES，页面显示不出来
PROF_NAMES = list(dict.fromkeys(list(PROFILES.keys()) + list(METRICS.keys())))
PROF = json.dumps(
    {name: dict(EXTRA_INFO.get(name, {}), **PROFILES.get(name, {}), **EXTRAS.get(name, {}), **_metric(name),
                hist={str(y): (round((x.get(k) or 0) * (630/610 if y < 2026 else 1)) or 0)
                      for y, k in [(2022,"l22"),(2023,"l23"),(2024,"l24"),(2025,"l25"),(2026,"l26")]},
                rank={str(y): r for y, r in rank_of.get(name, {}).items()})
     for name in PROF_NAMES
     for x in [next((q for q in R if q["name"] == name), {})]},
    ensure_ascii=False, separators=(",", ":"))

HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
<title>深圳中考志愿参谋 · Beta</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;-webkit-font-smoothing:antialiased}
:root{
--bg:#F2F5FA;--card:#fff;--ink:#101828;--ink2:#5C6B82;--ink3:#93A0B4;--line:#EBEFF6;
--pri:#1F4DD8;--pri2:#3F7BFF;--soft:#EAF0FF;
--rush:#F6484F;--rushbg:#FFF0F0;--strive:#F79009;--strivebg:#FFF7E6;--steady:#2E7BF6;--steadybg:#EDF4FF;
--safe:#0FA97B;--safebg:#E8F8F1;--fb:#7A8AA3;--fbbg:#F1F4F8;--warn:#F79009;--warnbg:#FFF7E6}
/* 输入越界提示 */
.errline{font-size:11.5px;color:#D92D36;margin-top:4px;line-height:1.45;display:none;font-weight:600}
.errline.on{display:block}
body{font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;background:var(--bg);color:var(--ink);
line-height:1.5;padding:16px 12px 60px}
.wrap{max-width:860px;margin:0 auto}
/* ---------- 移动端适配 ---------- */
@media (max-width:760px){
  body{padding:10px 8px 44px}
  .wrap{max-width:100%}
  h1{font-size:17px}
  .card{padding:12px;border-radius:13px;margin-top:10px}
  .card h2{font-size:13px}
  .ctrl{grid-template-columns:1fr 1fr !important;gap:8px}
  table{font-size:11.5px}
  th,td{padding:7px 5px}
  .pickbtn{font-size:12.5px}
  .pgrid{grid-template-columns:repeat(2,1fr) !important}
  .tscroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
  .tscroll table{min-width:600px}
  .vtab{min-width:0 !important}          /* 志愿表跟随容器，不强制 600px */
  .vtab .c-line{display:none}            /* 窄屏隐藏「住宿线」列，信息在子行里 */
  .vtab th,.vtab td{padding:6px 4px}
  .rowbar .wbtn{font-size:12px;padding:0 10px}
}
h1{font-size:20px;font-weight:700;letter-spacing:.3px}
.sub{font-size:12px;color:var(--ink3);margin-top:3px}
.card{background:var(--card);border-radius:16px;padding:16px;margin-top:14px;
box-shadow:0 1px 2px rgba(16,24,40,.04),0 6px 18px rgba(16,24,40,.05)}
.card h2{font-size:14px;font-weight:600;margin-bottom:12px;display:flex;align-items:center;gap:8px}
.tag{font-size:10.5px;font-weight:600;padding:1px 7px;border-radius:6px;background:var(--soft);color:var(--pri)}
.ctrl{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
@media(max-width:640px){.ctrl{grid-template-columns:repeat(2,1fr)}}
label{display:block;font-size:11px;color:var(--ink3);margin-bottom:4px}
input[type=number]{width:100%;height:38px;border:1px solid var(--line);border-radius:10px;
padding:0 10px;font-size:15px;font-weight:700;color:var(--ink);background:#FFFDF6;font-family:inherit}
input[type=number]:focus{outline:2px solid var(--soft);border-color:var(--pri2)}
.hero{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end;margin-top:14px}
.big{font-size:40px;font-weight:700;letter-spacing:-1.5px;line-height:1}
.big .u{font-size:13px;font-weight:500;color:var(--ink3);margin-left:2px;letter-spacing:0}
.kv{font-size:11px;color:var(--ink3)}
.kv b{display:block;font-size:15px;color:var(--ink);font-weight:600;margin-top:2px}
.brk{height:1px;background:var(--line);margin:14px 0}
table{width:100%;border-collapse:collapse;font-size:13px}
th{font-size:11px;color:var(--ink3);font-weight:600;text-align:left;padding:6px 4px;border-bottom:1px solid var(--line)}
td{padding:9px 4px;border-bottom:1px solid var(--line);vertical-align:middle}
tr:last-child td{border-bottom:none}
.no{display:inline-flex;width:22px;height:22px;border-radius:7px;align-items:center;justify-content:center;
font-size:11.5px;font-weight:700}
.nm{font-weight:600}
.meta{font-size:10.5px;color:var(--ink3);margin-top:1px}
.pill{display:inline-block;padding:1px 7px;border-radius:8px;font-size:11px;font-weight:700}
.rush{color:var(--rush);background:var(--rushbg)}.strive{color:var(--strive);background:var(--strivebg)}.steady{color:var(--steady);background:var(--steadybg)}
.safe{color:var(--safe);background:var(--safebg)}.fb{color:var(--fb);background:var(--fbbg)}
.btn{width:22px;height:22px;border-radius:6px;border:1px solid var(--line);background:#fff;color:var(--ink2);
font-size:12px;cursor:pointer;line-height:1;font-family:inherit}
.btn:hover{background:var(--soft);border-color:var(--pri2);color:var(--pri)}
.btn:disabled{opacity:.3;cursor:not-allowed}
.chk{width:16px;height:16px;accent-color:#F79009;cursor:pointer}
.checks{display:grid;gap:8px;font-size:13px}
.chk-row{display:flex;gap:8px;align-items:flex-start}
.dot{width:18px;height:18px;border-radius:6px;flex:0 0 18px;font-size:11px;font-weight:700;
display:flex;align-items:center;justify-content:center}
.ok{background:var(--safebg);color:var(--safe)}.no2{background:var(--warnbg);color:#B45309}
.note{font-size:11px;color:var(--ink3);margin-top:10px;line-height:1.6}
/* 对比表固定左列：横向滚动时维度名不动 */
#cmpInline table th:first-child,
#cmpInline table td:first-child{position:sticky;left:0;z-index:2;background:#fff}
#cmpInline thead th:first-child{background:#F8FAFD;z-index:3}
@media (max-width:520px){
  .rowbar .wbtn{height:28px!important;font-size:11.5px!important;padding:0 9px!important}
  .card h2{font-size:15px}
  .vtab th, .vtab td{font-size:11px}
}
@media print{
  @page{size:A4 landscape;margin:10mm}
  html,body{background:#fff}
  body > *:not(.wrap){display:none !important}
  .wrap > *:not(#baseCard){display:none !important}
  #baseCard > *:not(#cmpInline){display:none !important}
  #baseCard{box-shadow:none;border:none;padding:0;margin:0;background:#fff}
  #cmpInline{display:block !important;margin:0}
  #cmpInline .tscroll{overflow:visible;max-height:none}
  #cmpInline table{font-size:10px;min-width:0!important;width:100%}
  #cmpInline thead th:first-child, #cmpInline tbody th:first-child{position:static}
  #cmpInline th,#cmpInline td{padding:4px 6px}
}
.rowbar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;font-size:11px;color:var(--ink3)}
.wbtn{height:30px;padding:0 12px;border-radius:9px;border:none;background:linear-gradient(135deg,#2C63E8,#4B8BFF);
color:#fff;font-size:12.5px;font-weight:600;cursor:pointer;font-family:inherit}
.wbtn.ghost{background:#F1F4FA;color:var(--ink2)}
.sim{background:var(--soft);border-radius:12px;padding:12px;font-size:13px;color:#1F4DD8;margin-top:12px}
.sim b{font-size:17px}
/* 可选学校按钮 */
.pickbtn{border:none;background:none;padding:0;font:inherit;font-weight:600;color:var(--ink);
cursor:pointer;text-align:left;border-bottom:1px dashed #C9D5E8}
.pickbtn:hover{color:var(--pri);border-color:var(--pri)}
/* 指标生卡 */
.ind{border:1.2px dashed #F5C77E;background:linear-gradient(180deg,#FFFDF8,#FFF9EE);
border-radius:14px;padding:14px}
.ind .hh{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:600;margin-bottom:10px}
.ind .body{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.ind .big2{font-size:17px;font-weight:700;color:var(--pri)}
.ind .stat{font-size:11px;color:var(--ink3)}
.ind .stat b{display:block;font-size:14px;color:var(--ink);margin-top:1px}
/* 弹层 */
.modal{position:fixed;inset:0;background:rgba(16,24,40,.45);display:none;z-index:50;
align-items:flex-end;justify-content:center;padding:0}
.modal.on{display:flex}
.sheet{background:#fff;width:100%;max-width:860px;max-height:82vh;border-radius:18px 18px 0 0;
display:flex;flex-direction:column;overflow:hidden}
.sheet-h{padding:12px 14px;border-bottom:1px solid var(--line);display:flex;gap:8px;align-items:center}
.sheet-h input{flex:1;height:38px;border:1px solid var(--line);border-radius:10px;padding:0 12px;
font-size:14px;font-family:inherit;outline:none}
.sheet-h input:focus{border-color:var(--pri2);box-shadow:0 0 0 3px var(--soft)}
.sheet-h .x{width:56px;height:38px;border:none;background:#F1F4FA;border-radius:10px;
font-size:13px;color:var(--ink2);cursor:pointer;font-family:inherit}
.plist{overflow-y:auto;-webkit-overflow-scrolling:touch}
.prow{display:flex;gap:10px;align-items:center;padding:11px 14px;border-bottom:1px solid var(--line);
cursor:pointer}
.prow:hover,.prow.act{background:var(--soft)}
.prow.cur{background:#F2F6FF;box-shadow:inset 3px 0 0 var(--pri)}
.prow .l{flex:1;min-width:0}
.prow .t{font-size:13.5px;font-weight:600}
.prow .s{font-size:10.5px;color:var(--ink3);margin-top:2px}
.prow .r{text-align:right;font-size:12px;color:var(--ink2);white-space:nowrap}
.prow .r b{display:block;font-size:14px;color:var(--ink)}
.empty{padding:28px;text-align:center;color:var(--ink3);font-size:13px}
.warnbar{background:#FFF1F0;border-left:3px solid #D92D36;border-radius:8px;
  padding:9px 12px;font-size:12.5px;color:#8A1F24;line-height:1.6;margin-bottom:10px}
.warnbar b{color:#D92D36}
.ppanel{overflow-y:auto;padding:16px 18px 28px}
.ppanel h3{font-size:18px;font-weight:700;margin-bottom:2px}
.ppanel .sub2{font-size:11.5px;color:var(--ink3);margin-bottom:14px}
.pgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:14px}
.pcell{background:#F8FAFD;border-radius:10px;padding:9px 11px}
.pcell .k{font-size:10.5px;color:var(--ink3)}
.pcell .v{font-size:14px;font-weight:600;margin-top:2px}
.psec{font-size:12px;font-weight:600;color:var(--ink2);margin:14px 0 6px}
.prow2{display:flex;justify-content:space-between;font-size:12.5px;padding:6px 0;border-bottom:1px solid var(--line)}
.prow2:last-child{border-bottom:none}
.pbtn{display:inline-flex;align-items:center;gap:5px;height:34px;padding:0 14px;border-radius:9px;
border:1px solid var(--line);background:#fff;color:var(--pri);font:600 12.5px inherit;cursor:pointer;text-decoration:none}
.pbtn:hover{background:var(--soft)}
.back{font-size:12.5px;color:var(--pri);cursor:pointer;margin-bottom:12px;display:inline-block}
</style>
</head>
<body>
<div class="wrap">
  <h1>深圳中考志愿参谋 <span style="font-size:11px;font-weight:600;color:var(--pri);background:var(--soft);padding:2px 8px;border-radius:6px;vertical-align:3px">Beta</span> <span id="verBadge" style="font-size:11px;font-weight:500;color:var(--ink3);background:#F1F4F8;padding:2px 8px;border-radius:6px;vertical-align:3px;letter-spacing:.3px"></span></h1>
  <div class="sub" id="subTitle">2027 届 · 630 分制 · <b id="catName">AC 类</b> · 全部本地计算，不上传任何数据</div>

  <div class="card" style="background:linear-gradient(135deg,#EDF2FF 0%,#F8FAFF 100%);border:1px solid #DDE6FB">
    <h2>📌 使用说明 <span class="tag">Beta 版</span></h2>
    <div style="font-size:12.5px;line-height:1.9;color:var(--ink2)">
      <b style="color:var(--ink)">做什么</b>：输入校排名 + 预估分，自动生成「1 个指标生 + 12 个平行志愿」，并给出走读勾选建议、志愿体检、2027 供需冲击测算。<br>
      <b style="color:var(--ink)">数据</b>：2026 年官方招生计划 <b>100/100 校</b>（合计 80,333 人，与官方公布数一致），逐校 AC / D 分类的住宿与走读人数 + 2022–2026 五年录取线<br><b style="color:var(--ink)">学校画像</b>：<b>100 所全覆盖</b>——建校年、所属区、地址、宿舍（几人间）、食堂（个数 / A 级）、高考出口（特控率 / 600 分率 / 600 分以上人数 / 出口评级）、同分数段横向对比。<br>
      <b style="color:var(--ink)">指标名额</b>：6 所初中 × 96 所公办高中的<b>到校名额全部取自 2026 年官方原表</b>（附件 3），换校即变；表里没有的即为 0。<br>
      <b style="color:var(--ink)">怎么用</b>：① 选<b>初中学校</b>（决定年级人数、本校竞争力、指标名额）→ 填校排名 → ② 改预估分（<b>自动重排</b>，无需点按钮）→ ③ 看 ⑥ 体检和 ⑦ 本档详解 → ④ 手动微调（换学校/勾走读）。<br>
      <b style="color:#B45309">注意</b>：本工具非官方，录取结果以教育局公布为准。位次法锚点取自<b>海湾中学 2026 届分段表</b>；其他初中通过「本校竞争力」折算成全市等效位次，<b>竞争力是按升学率推算的，误差随差距放大</b>。<br>
      <b style="color:var(--ink)">反馈</b>：发现问题请截图发我，注明分数和出问题的位置。
    </div>
  </div>

  <div class="card" id="baseCard">
    <div id="deadlineBar" style="margin-bottom:12px"></div>
    <h2>⓪ 学校概况 <span class="tag">下拉选校 · 2–5 所对比</span></h2>
    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px">
      <select id="baseSel" onchange="onBaseSel()" style="max-width:340px;flex:0 1 340px">
        <option value="">— 选择学校（按 2026 排名）—</option>
      </select>
      <span class="meta" id="baseHint" style="font-size:11px">选中即在下方显示画像</span>
    </div>
    <div id="baseInline" style="margin-top:10px"></div>
    <div class="rowbar" style="margin-top:12px;padding-top:10px;border-top:1px dashed var(--line)">
      <button class="wbtn" onclick="openPicker('cmp',0)" style="height:30px;font-size:12px;background:var(--safe);border-color:var(--safe);color:#fff;font-weight:600">＋ 加入对比</button>
      <button class="wbtn ghost" onclick="clearCmp()" style="height:30px;font-size:12px">清空对比</button>
      <button class="wbtn" onclick="toggleCmpTable()" id="cmpBtn" style="height:30px;font-size:12px;background:var(--pri);border-color:var(--pri);color:#fff;font-weight:600">开始对比</button>
      <button class="wbtn ghost" onclick="printCmpTable()" style="height:30px;font-size:12px">打印 / 存 PDF</button>
      <span class="meta" id="cmpTip">已选 0 所 · 选 2–5 所</span>
    </div>
    <div id="cmpChips" style="display:flex;gap:6px;flex-wrap:wrap;min-height:18px;margin-top:8px"></div>
    <div id="cmpInline" style="margin-top:10px"></div>
  </div>

  <div class="card">
    <h2>① 输入 <span class="tag">改数字即时重算</span></h2>
    <div class="ctrl" style="margin-bottom:10px">
      <div style="grid-column:span 2">
        <label>考生类别</label>
        <div style="display:flex;gap:6px">
          <button data-cat="AC" onclick="setCat('AC')" style="flex:1;height:38px;border-radius:10px;
            border:1px solid var(--pri);background:var(--pri);color:#fff;font:600 13px inherit;cursor:pointer">AC 类（深户）</button>
          <button data-cat="D" onclick="setCat('D')" style="flex:1;height:38px;border-radius:10px;
            border:1px solid var(--line);background:#fff;color:var(--ink2);font:600 13px inherit;cursor:pointer">D 类（非深户）</button>
        </div>
      </div>
      <div style="grid-column:1/-1"><label>初中学校</label>
        <select id="school" onchange="setSchool(this.value)" style="width:100%;height:38px;border-radius:10px;
          border:1px solid var(--line);background:#fff;font-size:13px;padding:0 10px">
          <option value="海湾中学" selected>海湾中学（宝安）</option>
          <option value="宝安中学">宝安中学（集团）初中部（宝安）</option>
          <option value="宝一外">宝安第一外国语学校 初中部（宝安）</option>
          <option value="宝中外">宝安中学（集团）外国语学校 宝中外（宝安）</option>
          <option value="南外文华">南山外国语学校（集团）文华学校（南山）</option>
          <option value="南实南海">南山实验教育集团南海中学（南山）</option>
          <option value="other">其他（自己填年级人数和竞争力）</option>
        </select>
        <div class="meta" id="schoolTip" style="font-size:10px;margin-top:3px"></div>
        <div class="meta" id="kAdjTip" style="font-size:10px;margin-top:2px"></div></div>
      <div><label>校排名</label><input id="rank" type="number" value="1" min="1" oninput="setRank(this.value)">
        <div id="rankErr" class="errline"></div>
        <div class="meta" style="font-size:10px;margin-top:3px">建议填<b>稳定校排</b>；改这里会同步预估分</div></div>
      <div><label>年级人数</label><input id="size" type="number" value="900" min="1" oninput="onSizeChange(this.value)"></div>
    </div>
    <div class="ctrl" style="grid-template-columns:1fr 1fr">
      <div><label>预估分</label><input id="est" type="number" value="600" oninput="setEst(this.value)">
        <div id="estErr" class="errline"></div><div class="meta" style="font-size:10px;margin-top:3px">改这里会自动反推校排名（两栏始终一致）</div></div>
      <div><label>不确定度 σ <span class="meta" id="sigmaHint" style="font-weight:400">（按档位自动）</span></label>
          <input id="sigma" type="number" value="9" min="1" max="30" oninput="setSigma(this.value)"></div>
    </div>
    <div class="hero">
      <div><div class="kv">预估中考总分</div><div class="big" id="bigEst">600<span class="u">/630</span></div></div>
      <div><div class="kv">预测区间</div><div class="kv"><b id="range">—</b></div></div>
      <div><div class="kv">校内百分位</div><div class="kv"><b id="pIn">—</b></div></div>
      <div><div class="kv">全市 <span id="catKv">AC</span> 类位次 <span id="kNote" style="font-size:10px;color:var(--ink3)"></span></div><div class="kv"><b id="pCity">—</b></div></div>
    </div>
    <div class="brk"></div>
    <div class="rowbar" style="margin-bottom:8px">
      <span class="meta" style="color:var(--safe)">✓ 改分数或校排名后自动重排</span>
      <span class="pill" id="tierPill" style="background:var(--soft);color:var(--pri);align-self:center">—</span>
      <span id="walkTip"></span>
    </div>
    <div style="margin-top:10px;display:flex;gap:12px;align-items:center;flex-wrap:wrap">
      <label style="font-size:12.5px;color:var(--ink2);display:flex;align-items:center;gap:6px;cursor:pointer">
        <input type="checkbox" id="noVoc" onchange="toggleVoc(this.checked)">
        排除中职 / 艺体校
      </label>
      <label style="font-size:12.5px;color:var(--ink2);display:flex;align-items:center;gap:6px;cursor:pointer;margin-left:18px">
        <input type="checkbox" id="rent" onchange="toggleRent(this.checked)">
        愿意租房，通勤不设限
      </label>
      <span class="meta">勾选后不再排除罗湖/福田/盐田等远处学校，走读增益按全部学校排序</span>
    </div>
    <div style="margin-top:8px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
      <label style="font-size:12.5px;color:var(--ink2)">本校全市竞争力</label>
      <select id="ks" onchange="setK(this.value)" style="height:28px;border-radius:8px;border:1px solid var(--line);font-size:12px;padding:0 8px;background:#fff">
        <option value="1.05">1.05×（海湾中学）</option>
        <option value="1.18">1.18×（宝一外）</option>
        <option value="1.35">1.35×（宝中外）</option>
        <option value="1.44">1.44×（宝安中学）</option>
        <option value="1.48">1.48×（南实南海）</option>
        <option value="1.58">1.58×（南外文华）</option>
        <option value="1.7">1.7×　明显强于本档</option>
        <option value="1.0">1.0×　全市平均</option>
        <option value="0.85">0.85×　弱于平均</option>
      </select>
      <span class="meta">档位按<b>全市</b>百分位判定：校内排名 ÷ 本校竞争力 = 全市百分位</span>
    </div>
    <div style="margin-top:8px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
      <label style="font-size:12.5px;color:var(--ink2);display:flex;align-items:center;gap:6px;cursor:pointer">
        <input type="checkbox" id="shiftOn" checked onchange="toggleShift(this.checked)">
        按 2027 竞争度下修预估分
      </label>
      <span class="meta" id="shiftTip">—</span>
    </div>
    <div class="note" id="methodNote"></div>
    <div class="note">
    <b>换浏览器 / 打不开最新方案？</b>本页把方案存在浏览器本地，旧存档会覆盖新方案——点 ④ 卡片底部的「恢复定稿方案」即可。内置方案版本：<span id="bver" style="color:var(--pri)"></span>
    <br><span id="storeTip" style="color:var(--ink3)"></span></div>
  </div>

  <div class="card">
    <h2>② 2027 供需冲击 <span class="tag">按 19.3 万考生测算</span></h2>
    <div class="ctrl" style="grid-template-columns:repeat(4,1fr)">
      <div><label>2027 考生数</label><input id="n27" type="number" value="193000" step="1000" oninput="render()"></div>
      <div><label>2026 考生数</label><input id="n26" type="number" value="153000" step="1000" oninput="render()"></div>
      <div><label>2027 新增公办学位</label><input id="addAll" type="number" value="9900" step="500" oninput="render()"></div>
      <div><label>其中前 30 所</label><input id="addTop" type="number" value="2700" step="500" oninput="render()"></div>
    </div>
    <div class="meta" style="margin-top:6px">2026 公办计划 <b>80,333</b> 人（100 校实测合计）→ 2027 约 <b id="plan27">—</b> 人；录取率 = 计划 ÷ 考生数，四个输入框改完即时重算</div>
    <div style="display:flex;gap:6px;margin-top:8px;flex-wrap:wrap">
      <span class="meta">考生数预设：</span>
      <button class="wbtn ghost" style="height:28px;padding:0 10px;font-size:12px" onclick="setN27(193000)">19.3 万（默认·+4 万）</button>
      <button class="wbtn ghost" style="height:28px;padding:0 10px;font-size:12px" onclick="setN27(175000)">17.5 万（乐观）</button>
      <button class="wbtn ghost" style="height:28px;padding:0 10px;font-size:12px" onclick="setN27(160000)">16.0 万（保守）</button>
    </div>
    <div id="supBox" style="margin-top:12px"></div>
  </div>

  <div class="card">
    <h2>③ 指标生志愿 <span class="tag">只能填 1 个 · 录取即锁定</span></h2>
    <div class="ind">
      <div class="hh"><span class="pill fb">名额分配批</span>
        <span style="color:var(--ink3);font-weight:400;font-size:11.5px">在第一批之前录取，被录后 12 个志愿全部作废</span></div>
      <div id="indAlts" style="margin:10px 0 4px"></div>
      <div class="meta" style="margin:12px 0 6px;padding-top:10px;border-top:1px dashed var(--line)">当前已选：</div>
      <div class="body">
        <div style="flex:1;min-width:200px">
          <button class="pickbtn" id="indName" onclick="openPicker('ind',0)" style="font-size:17px">点此选择学校 ▾</button>
          <div class="meta" id="indMeta" style="margin-top:4px">从全部公办普高里选，可搜索</div>
        </div>
        <div><div class="stat">控制线<b id="indCtrl">—</b></div></div>
        <div><div class="stat">本校名额<b id="indQuota">—</b></div></div>
        
        
        <div><button class="btn" onclick="clearInd()" title="清空">✕</button></div>
      </div>
    </div>
    <div id="indWhy" class="note" style="background:#F8FAFD;margin-top:10px;line-height:1.8"></div>
    <div id="indSchoolNote"></div>
    <div class="note" id="indNote">控制线 = 该校前三年 AC 线（折算 630）均值 − 20，是<b>资格线不是录取线</b>；新建公办普高没有往年线，按官方口径用「当年全市公办普高第一批最低线」补齐后再降 20。<br><b>为什么这样选</b>：全市高中按统招线自然成档（592–587 是四大、584–579 是红岭/宝中/育才档……），每档 4–6 所。你的<b>预估分落在哪一档，就在那一档里挑</b>，同时把高一档和低一档的学校一并列出——想冲就点高一档的，想稳就点低一档的。档位按全市百分位判定，已按本校竞争力折算。</div>
      <div style="margin-top:14px;padding-top:12px;border-top:1px dashed var(--line)">
        <button class="wbtn" onclick="openLiyong()" style="height:30px;font-size:12px;background:var(--pri);border-color:var(--pri);color:#fff;font-weight:600">
          查看 2026 指标生使用情况
        </button>
        <span class="meta" style="font-size:11px;margin-left:8px">全部学校 · 按 2026 排名 · 各区名额与使用情况</span>
      </div>
    </div>
  </div>

    

  <div class="card">
    <h2>④ 12 个平行志愿 <span class="tag" id="cnt">—</span></h2>
    <div class="rowbar" style="margin-bottom:8px">
      <button class="wbtn ghost" style="height:28px;font-size:12px" onclick="toggleCustom()">＋ 添加池外学校</button>
      <span class="meta">2027 年新增校、或不在库里但你确定要填的学校，可手动加入</span>
    </div>
    <div id="customForm" style="display:none;background:#F8FAFD;border-radius:10px;padding:10px;margin-bottom:10px">
      <div class="ctrl" style="grid-template-columns:2fr 1fr 1fr;gap:8px">
        <div><label style="font-size:11px">学校名称</label><input id="cName" type="text" placeholder="如：XX 中学 2027 新校区"></div>
        <div><label style="font-size:11px">预估线（2026 口径）</label><input id="cLine" type="number" placeholder="480"></div>
        <div><label style="font-size:11px">指标控制线（可空）</label><input id="cCtrl" type="number" placeholder="留空按 线−20"></div>
      </div>
      <div style="display:flex;gap:8px;margin-top:8px">
        <button class="wbtn" style="height:30px;font-size:12px" onclick="doAddCustom()">确认加入</button>
        <button class="wbtn ghost" style="height:30px;font-size:12px" onclick="toggleCustom()">取消</button>
      </div>
    </div>
    <div class="tscroll"><table class="vtab" style="table-layout:fixed;width:100%;min-width:0">
      <thead><tr>
      <th style="width:26px">#</th><th>学校（点击可换）</th>
      <th style="width:66px">26年分数线<br><span style="font-weight:400;font-size:9px">与预估分差</span></th>
      <th style="width:36px">档位</th><th style="width:72px">走读</th><th style="width:38px"></th>
    </tr></thead><tbody id="tb"></tbody></table></div>
    <div class="note">勾选「走读」= 第一批的“接受走读调剂”。<b>走读勾选框下的小字就是勾选理由</b>：<b>低 N 分</b> = 走读线比住宿线低多少。<b>正式政策上限 4 个</b>，本工具为了方便做敏感性分析<b>不做拦截</b>，只在校验区提示；填报时请自行压回 4 个。</div>
    <div class="rowbar" style="margin-top:14px;padding-top:12px;border-top:1px solid var(--line)">
      <button class="wbtn" style="background:var(--safe);border-color:var(--safe);color:#fff" onclick="saveFinal()">保存定稿方案</button>
      <button class="wbtn ghost" onclick="restoreFinal()">恢复定稿方案</button>
      <span class="meta" id="finalTip">未保存定稿</span>
      <button class="wbtn" style="margin-left:auto;background:var(--pri);border-color:var(--pri);color:#fff;font-weight:600" onclick="openPlanData()">已填报学校对比</button>
    </div>
    <div class="meta" style="margin-top:6px">改<b>预估分 / 校排名 / 学校 / AC·D 类别 / 年级人数</b>都会重排这 12 个志愿和指标生志愿；调到满意后点保存，之后怎么试算都能一键恢复。</div>
    <div id="planWarn"></div>
  </div>

  <div class="card">
    <h2>⑤ 走读增益排名 <span class="tag">该勾哪 4 个</span></h2>
    <div class="tscroll"><table><thead><tr><th style="width:44px">志愿</th><th>学校</th><th style="width:62px">所在区</th><th style="width:72px">住宿线</th><th style="width:72px">走读线</th><th style="width:72px">降分</th><th style="width:88px">通勤</th></tr></thead>
    <tbody id="gain"></tbody></table></div>
    <div class="note" id="walkNote">走读占比取自 <b>2026 年招生计划表</b>的「总人数 / 住宿生 / 走读生」，并扣掉备注里 D 类那部分（AC 走读 = 总走读 − D 走读）。<br>
    <b>多数学校在 6.4–6.6%</b>（深实验 6.47%、宝安中学 6.54%、红岭 6.53%），但差异极大：<b>深中 15.07%、南头中学 36.30%、龙华中学 28.52%、燕川 13.41%</b>。全市 AC 类走读约 6.25%（3498/55987）。<br>
    计划表未覆盖的学校退回 2025 口径，标 <b>*</b>。κ = 0.6 × min(1, 占比 ÷ 6.25%)——占比越高，走读名额越多、越容易兑现。<br>
    <b>走读的价值集中在「卡线志愿」上</b>：表里的「勾了多赚」就是这个志愿走读线比住宿线低多少分——越是卡线的学校，这一栏越大。政策上限 4 个，超过请回到 ⑤ 按这一栏取舍。</div>
  </div>

</div>

<div class="modal" id="lyModal" onclick="if(event.target===this)closeLiyong()">
  <div class="sheet" style="max-width:1000px">
    <div class="sheet-h">
      <b style="font-size:14px">2026 指标生（名额分配）使用情况</b>
      <span class="meta" id="lySub" style="margin-left:8px"></span>
      <button class="x" onclick="closeLiyong()">关闭</button>
    </div>
    <div id="lyBody" style="padding:12px 14px;overflow:auto"></div>
  </div>
</div>

<div class="modal" id="planModal" onclick="if(event.target===this)closePlanData()">
  <div class="sheet" style="max-width:940px">
    <div class="sheet-h">
      <b style="font-size:14px">已填报学校对比</b>
      <span class="meta" id="planSub" style="margin-left:8px"></span>
      <button class="x" onclick="closePlanData()">关闭</button>
    </div>
    <div id="planBody" style="padding:12px 14px;overflow:auto"></div>
  </div>
</div>

<div class="modal" id="modal" onclick="if(event.target===this)closePicker()">
  <div class="sheet">
    <div class="sheet-h">
      <input id="q" type="search" placeholder="输入学校名 / 区域 / 分数筛选…" oninput="renderPicker(this.value)">
      <button class="x" id="exitBtn" onclick="closePicker()">返回</button>
    </div>
    <div class="plist" id="plist"></div>
    <div class="ppanel" id="ppanel" style="display:none"></div>
  </div>
</div>



  

  <div class="card">
    <h2>⑥ 志愿体检 <span class="tag" id="verdict">—</span></h2>
    <div class="checks" id="checks"></div>
    <div class="sim" id="sim"></div>
  </div>

  <div class="card">
    <h2>⑦ 本档填报详解 <span class="tag" id="tgTag">—</span></h2>
    <div id="tierGuide"></div>
    <div id="pickTrace"></div>
  </div>

  <div class="card">
    <h2>⑧ 情景模拟 <span class="tag">给定分数，看平行志愿落到哪</span></h2>
    <div class="ctrl" style="grid-template-columns:1fr 1fr;max-width:420px">
      <div><label>假如中考考到</label><input id="simScore" type="number" value="580"></div>
      <div><label>&nbsp;</label><button class="wbtn" style="width:100%;height:38px" onclick="runSim()">模拟落点</button></div>
    </div>
    <div class="sim" id="simOut" style="margin-top:12px">—</div>
    <table style="margin-top:12px"><thead><tr>
      <th style="width:44px">志愿</th><th>学校</th><th style="width:74px">线</th><th style="width:96px">与模拟分</th><th>结果</th></tr></thead>
      <tbody id="simTb"></tbody></table>
    <div class="note">下表按你填的模拟分逐个志愿标出差距：<b style="color:#D92D36">红色 = 还差多少分</b>，<b style="color:var(--safe)">绿色 = 高出多少分</b>。
    落点按<b>平行志愿“分数优先、遵循志愿”</b>逐条检索：分数 ≥ 该志愿线即被该校录取，后面的志愿全部作废。只模拟第一批 12 个平行志愿，不含指标生。</div>
  </div>

<script>
__APP_UI__
</script>
</body>
</html>
"""

import datetime
BUILD_ID = datetime.datetime.now().strftime("%Y%m%d-%H%M")

out_html = (HTML.replace("__APP_UI__", _UI_JS).replace("__DATA__", DATA).replace("__PROF__", PROF)
                .replace("__BUILD__", BUILD_ID).replace("__BUILD_ID__", BUILD_ID)
                .replace("__FACTS__", _FACTS_JS).replace("__LIYONG__", _LIYONG_JS).replace("__IND26__", _IND26_JS).replace("__IND25__", _IND25_JS).replace("__IND25T__", _IND25T_JS).replace("__GAP26__", _GAP_JS))
io.open("志愿参谋.html", "w", encoding="utf-8").write(out_html)
io.open("app.html", "w", encoding="utf-8").write(out_html)

# index.html 只做「加载器」：每次都带时间戳去取 app.html，绕过微信/浏览器缓存
SHELL = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
<title>深圳中考志愿参谋 Beta</title>
<style>
html,body{margin:0;height:100%;background:#F2F5FA}
#boot{display:flex;align-items:center;justify-content:center;height:100vh;
font:14px/1.7 "Microsoft YaHei","PingFang SC",system-ui,sans-serif;color:#5C6B82;text-align:center;padding:24px}
#boot a{color:#1F4DD8}
</style>
</head>
<body>
<div id="boot">正在加载最新版本…</div>
<script>
(function(){
  var EXPECTED = "__BUILD_ID__";     // 构建时写入：本次发布应有的版本号
  var tries = 0, MAX = 3;
  function load(){
    tries++;
    var url = 'app.html?v=' + EXPECTED + '&t=' + Date.now() + '&r=' + Math.random().toString(36).slice(2);
    fetch(url, {cache:'reload', headers:{'Cache-Control':'no-cache','Pragma':'no-cache'}})
      .then(function(r){ if(!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then(function(html){
        var got = (html.match(/window\.__APP_BUILD__\s*=\s*"([^"]+)"/) || [])[1];
        // 拿到的是旧版本（CDN 忽略了查询串）→ 换参数再取一次
        if (got && got !== EXPECTED && tries < MAX){ load(); return; }
        document.open(); document.write(html); document.close();
      })
      .catch(function(e){
        document.getElementById('boot').innerHTML =
          '加载失败：' + e.message + '<br><br>' +
          '<a href="app.html?v=' + Date.now() + '">点这里直接打开</a>';
      });
  }
  load();
})();
</script>
</body>
</html>
"""
io.open("index.html", "w", encoding="utf-8").write(SHELL.replace("__BUILD_ID__", BUILD_ID))

# 静态托管的缓存头（Netlify / Vercel 生效；GitHub Pages 忽略，靠上面的加载器兜底）
io.open("_headers", "w", encoding="utf-8").write(
    "/index.html\n  Cache-Control: no-cache, no-store, must-revalidate\n"
    "/app.html\n  Cache-Control: no-cache, no-store, must-revalidate\n")

print("written 志愿参谋.html / app.html / index.html(loader)  build", BUILD_ID, len(DATA), "bytes data")
