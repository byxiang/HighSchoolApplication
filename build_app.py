# -*- coding: utf-8 -*-
"""生成单文件可运行 H5：志愿参谋.html（双击即用，无需服务器）"""

import json as _json
_FACTS = _json.load(open("data/facts.json", encoding="utf-8"))
_FACTS_JS = _json.dumps(_FACTS, ensure_ascii=False)
_LIYONG_JS = _json.dumps(_json.load(open("data/liyong_2026.json", encoding="utf-8")), ensure_ascii=False)
_IND26_JS = _json.dumps(_json.load(open("data/indicator_2026.json", encoding="utf-8")), ensure_ascii=False)
_IND25_JS = _json.dumps(_json.load(open("data/indicator_2025.json", encoding="utf-8")), ensure_ascii=False)
_IND25T_JS = _json.dumps(_json.load(open("data/indicator_2025_total.json", encoding="utf-8")), ensure_ascii=False)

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
    for _n, _v in _M.items():
        _has = _v[0] is not None or _v[1] is not None
        _y = _fy.get(_n)
        if _has and (_y is None or _y + 3 > 2026):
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
    <h2>学校概况 <span class="tag">下拉选校 · 2–5 所对比</span></h2>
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
      <span class="meta" id="cmpTip">已选 0 所 · 选 2–5 所</span>
    </div>
    <div id="cmpChips" style="display:flex;gap:6px;flex-wrap:wrap;min-height:18px;margin-top:8px"></div>
    <div id="cmpInline" style="margin-top:10px"></div>
  </div>

  <div class="card">
    <h2>① 输入 <span class="tag">改数字即时重算</span></h2>
    <div id="deadlineBar" style="margin-bottom:10px"></div>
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

<div class="modal" id="cmpModal" onclick="if(event.target===this)closeCmpTable()">
  <div class="sheet" style="max-width:1100px">
    <div class="sheet-h">
      <b style="font-size:14px">学校对比</b>
      <span class="meta" id="cmpSub" style="margin-left:8px"></span>
      <button class="x" onclick="closeCmpTable()">关闭</button>
    </div>
    <div id="cmpBody" style="padding:12px 14px;overflow:auto"></div>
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
const DATA = __DATA__;
const PROF = __PROF__;
const BUILD = "__BUILD__";

const FACTS = __FACTS__;
const LIYONG = __LIYONG__;
const IND26 = __IND26__;
const IND25 = __IND25__;
const IND25T = __IND25T__;
// 2027 年深圳中考文化课考试首日（预计，官方公布后修改此常量即可）
const EXAM_DATE = '2027-06-26';
// 志愿填报截止（预计）
const PLAN_DEADLINE = '2027-05-28';

// 推算值：非校方公布，由分科数据或第三方推算，展示时加 * 号
const DERIVED_TK = { '北大附深': '特控率由第三方推算', '省实深圳': '特控率由物理/历史分科数据推算' };

window.__APP_BUILD__ = "__BUILD_ID__";
// 用户定稿方案（600 分口径）
const DEFAULT_PLAN = ["深中","深实验","深外","红岭中学","育才中学","南外",
                      "深二高","育才一中","深实验光明","省实深圳","深理工附中","龙津中学"];
// 走读：按增益最大的 4 个（深中 +24 / 深实验 +19 / 深外 +17 / 红岭 +12）
const DEFAULT_WALK = [0,1,2,3];
const DEFAULT_IND = "深中";
const GAPS = [2,3,3,3,3,4,4,5,6,7,9,12];
const K = 0.6;              // κ 上限（对应 ≥ 全市均值的走读占比）
const BASE26 = 80333;       // 2026 全市公办普高招生计划
const WR_BASE = 0.0625;     // 2025 全市 AC 类走读占比 3498/55987
const WR_FALLBACK = 0.048;  // 未匹配学校的经验中位数
const Q_DEFAULT = 4;

/* ===== 推荐规则（见 志愿填报推荐_SKILL.md） ===== */
// 分数带 → 录取线年际波动 σ_L（2022–2026 回归）
const SIGMA_L = [[585,2.4],[570,3.7],[555,6.4],[540,11.3],[520,15.1],[0,15.6]];
function sigmaL(line){ for (const [lo,s] of SIGMA_L) if (line>=lo) return s; return 15.6; }
// 12 个志愿的目标录取概率与对应 z 值
const TGT = [0.32,0.42,0.50,0.58,0.65,0.72,0.79,0.85,0.90,0.95,0.975,0.995];
const Z   = [-0.468,-0.202,0,0.202,0.385,0.583,0.806,1.036,1.282,1.645,1.960,2.576];
// 档位规则：校内百分位 → 档位；前 10 名占位上限
// 分数段对应的「预估分不确定度 σ」：段越低，同分人数越密、发挥波动跨过的学校越多
const TIER_SIGMA = { 'A+': 9, 'A': 12, 'B+': 14, 'B': 16 };
function tierSigma(tier){ return TIER_SIGMA[tier] || 12; }
const TIERS = {
  'A+':{range:'全市前 5%',   top10:5},
  'A' :{range:'全市 5–25%',  top10:6},
  'B+':{range:'全市 25–50%', top10:7},
  'B' :{range:'全市 50% 以后',top10:7},
};
const BA_RE = /宝安|新安|南科大附中|松岗|龙津|燕川|西乡|福海|第七高级|石岩/;
const SOUTH_RE = /南山|深大附|南外|育才|南头|华侨城/;
// 真实近距离（不考虑租房）：宝安 / 南山
// 相邻行政区（地铁/公交可接受的范围）
const DIST_ADJ = {
  '宝安': ['南山', '光明', '龙华', '福田'],
  '南山': ['宝安', '福田', '罗湖', '龙华'],
};
function homeDistrict(){
  return String(districtOf(state.school) || '宝安区').replace('区', '');
}
// 通勤三档：同区 / 相邻区 / 远
function commuteOf(name){
  const p = (typeof PROF !== 'undefined') && PROF[name];
  const home = homeDistrict();
  if (!p || !p.d) return 'unknown';
  if (p.d === home) return 'same';
  if ((DIST_ADJ[home] || []).includes(p.d)) return 'adj';
  return 'far';
}
function walkNear(name){
  const c = commuteOf(name);
  if (c === 'unknown') return BA_RE.test(name) || SOUTH_RE.test(name);
  return c === 'same' || c === 'adj';
}
// 走读是否可选：勾选「愿意租房」则不再限制距离
function walkReach(name){ return state.rent ? true : walkNear(name); }
const VOC = /职校|一职|二职|美术学校|艺术高中|行知|盐港|综合高中/;   // 中职/艺体/综合高中
function isVoc(name){ return VOC.test(name); }
// 四档划分（按 预估分 − 住宿线，阈值随 σ 缩放）：冲 / 稳 / 保 / 兜
function bucketOf(d){
  const sg = state.sigma || 9;
  return d < 0 ? 0 : d < 0.7*sg ? 1 : d < 2*sg ? 2 : 3;
}
const RANK_TAG = (n) => n ? `<span style="display:inline-block;background:#EEF3FF;color:var(--pri);border:1px solid #D6E4FF;border-radius:6px;padding:1px 6px;font-size:10.5px;font-weight:700;margin-right:6px;vertical-align:2px">第 ${n}</span>` : '';
const BUCKET_NAME = ['冲','稳','保','兜'];
// 各档位的四档配比（合计必须 = 12）：每档都必须有冲和兜
const MIX = {
  'A+': [1, 3, 5, 3],
  'A' : [2, 3, 4, 3],
  'B+': [3, 3, 3, 3],
  'B' : [3, 2, 3, 4],
};
// 梯队聚集窗口：以学生“能排到第几所”为锚点，向上下延伸（低档位窗口更宽）
function bandFor(tier, est){
  let above = 0;
  for (const r of CUR) if (r[2] > est) above++;      // 比你线高的学校数
  const anchor = Math.min(CUR.length, above + 1);
  const w = {'A+':[10,18], 'A':[12,22], 'B+':[16,28], 'B':[20,34]}[tier] || [15,25];
  return [Math.max(1, anchor - w[0]), Math.min(CUR.length, anchor + w[1])];
}
// 档位按「全市百分位」判定（官方等级线：A+ 前 5%、A 5–25%、B+ 25–50%）
function tierOf(p){ const c = cityPct(p);
  return c<=0.05?'A+':c<=0.25?'A':c<=0.50?'B+':'B'; }

function recommendAll(){
  const estRaw = +document.getElementById('est').value || 600;
  const S = estRaw - compShift();          // 与全站一致：按 2027 竞争度下修后再排
  const sg = +document.getElementById('sigma').value || 9;
  const rank = +document.getElementById('rank').value;
  const size = +document.getElementById('size').value;
  state.estRaw = estRaw;
  state.est = S; state.sigma = sg; state.rank = rank;   // 先同步，避免用到旧值
  const p = rank/size, tier = tierOf(p), rule = TIERS[tier];
  const band = bandFor(tier, S);
  const city10 = CUR[Math.min(9, CUR.length-1)][2];

  const used = new Set(); const out = [];
  let lastLine = Infinity, lastRaw = Infinity, top10 = 0;
  // 走读：住宿线够不着、但走读线够得着时，按走读线参与比较（官方最多 4 个）
  const walkPick = new Set();
  const effMap = new Map();
  const WALK_MAX = 4;
  const BAD = /留学|出国班|国际课程/;
  // 按配比生成 12 个位置的“目标档位”序列
  const seq = [];
  (MIX[tier] || MIX['A']).forEach((c,b)=>{ for (let j=0;j<c;j++) seq.push(b); });
  while (seq.length < 12) seq.push(3);
  function pick(gapMin, target, want, noBand){
    let best=null, bd=1e9, bestEff=null, bestWalk=false;
    for (const r of CUR){
      if (used.has(r[0]) || BAD.test(r[0])) continue;
      if (state.noVoc && isVoc(r[0])) continue;          // 排除中职/艺体
      // 有效线：住宿线够不着（>S）但走读线够得着时，按走读线比较，并占用一个走读名额
      let eff = r[2];
      const walkable = r[3] && r[3] < r[2] && walkReach(r[0]);
      if (walkable && r[2] > S && r[3] <= S && walkPick.size < WALK_MAX) eff = r[3];
      if (eff >= lastLine) continue;                    // 有效线严格递减
      if (r[2] >= lastRaw) continue;                    // 住宿线也必须递减，避免倒挂
      if (lastLine !== Infinity && lastLine - eff < gapMin) continue;
      if (want != null && bucketOf(S - r[2]) !== want) continue;   // 配比约束
      const isTop10 = r[2] >= city10;
      if (isTop10 && top10 >= rule.top10) continue;     // 前 10 名限量
      let dist = Math.abs(eff-target);
      // 通勤偏好：同区 > 相邻区 > 远（相邻区按 DIST_ADJ 判定，如宝安↔南山/光明/龙华/福田）
      const _cm = commuteOf(r[0]);
      if (_cm === 'same') dist -= 1.8;
      else if (_cm === 'adj') dist -= 0.8;
      // 出口加权：同档次（与目标线相差 ≤3 分）时大幅倾斜到出口强的学校；
      // 跨档次只保留很小的权重，避免用出口把分数线排序搅乱
      const _gk = gkScoreOf(r[0]);
      if (_gk != null){
        const sameTier = Math.abs(r[2] - target) <= 3;
        dist -= (_gk / 100) * (sameTier ? 4.5 : 1.2);
      }
      // 梯队聚集：优先本档对应区段，明显偏离则加罚（末两格放开，保证兜底深度）
      if (!noBand){
        if (r[1] >= band[0] && r[1] <= band[1]) dist -= 2.2;
        else if (r[1] > band[1]) dist += Math.min(6, (r[1]-band[1]) * 0.18);
        else dist += Math.min(6, (band[0]-r[1]) * 0.12);
      }
      if (dist < bd){ bd=dist; best=r; bestEff=eff; bestWalk=(eff !== r[2]); }
    }
    if (best){ effMap.set(best[0], bestEff); if (bestWalk) walkPick.add(best[0]); }
    return best;
  }
  // 目标线：把 z 序列线性映射到「S+4 ~ 可用最低线（且不深于 S−42）」这段可用区间。
  // 直接用 z 定目标线，在低分段会因为 σ_L 大而下降过快，10 个位置就触底填不满。
  let minLine = 1e9;
  for (const r of CUR){ if (!BAD.test(r[0]) && r[2] < minLine) minLine = r[2]; }
  const TOP_BASE = S + 4;
  // 第一志愿上探：抵消下修（+shift）+ 6 分，使其高于预测区间上沿
  const CHONG_BOOST = compShift() + 2;   // 抵消下修后再上探 2 分 → 第一志愿约高于原始预估分 6 分
  // 主区间收窄到 S−22：让更多志愿落在预测区间内（原来 S−42 会把大半志愿推到区间之下）
  // 最后两位再单独加深，保证兜底深度
  // 铺底深度随 σ 自适应：σ 越大（低分段），兜底铺得越深
  const _sg = state.sigma || 9;
  const BOT = Math.max(minLine, S - Math.round(2.4 * _sg));
  // 冲档顶部：至少让「冲」那几个位置都有学校可冲，但不无限上探（封顶 S+30）
  const nChong = (MIX[tier] || MIX['A'])[0];
  const ups = [...new Set(CUR.filter(r => !BAD.test(r[0]) && r[2] > S).map(r => r[2]))].sort((a,b)=>a-b);
  const need = Math.min(ups.length, nChong + 1);
  const topCeil = need ? ups[need-1] : TOP_BASE;
  const TOP = Math.min(Math.max(TOP_BASE, topCeil), S + 30);
  const z0 = Z[0], z1 = Z[Z.length-1];
  for (let i=0;i<12;i++){
    let target = TOP + (BOT - TOP) * ((Z[i]-z0)/(z1-z0));
    // 第一志愿（冲）单独上探：不再受下修影响，落在预测区间上沿之上几分
    if (i < Math.max(1, nChong)) target += CHONG_BOOST;
    if (i >= 10) target -= (i - 9) * 8;      // 第 11、12 位额外下沉 8 / 16 分，守住兜底
    const gapMin = 1;
    const nb = i >= 10;
    let best = pick(gapMin, target, seq[i], nb) || pick(1, target, seq[i], nb) || pick(1, target);
    if (!best) break;
    used.add(best[0]); out.push(best);
    if (best[2] >= city10) top10++;
    lastLine = (effMap.get(best[0]) != null) ? effMap.get(best[0]) : best[2];
    lastRaw = best[2];
  }
  state.vols = out;
  state.mix = seq.slice(0, out.length);

  // 补满 12 个：按配比/档位选不满时（低分段常见），用剩余学校里离当前末端最近的补齐，
  // 最后整体按分数线降序重排。用户明确要求「12 个一定要填满」。
  if (out.length < 12){
    let last = out.length ? out[out.length-1][2] : S;
    let guard = 0;
    while (out.length < 12 && guard++ < 40){
      const rem = CUR.filter(r => !used.has(r[0]) && !BAD.test(r[0]) &&
                                  !(state.noVoc && isVoc(r[0])));
      if (!rem.length) break;
      rem.sort((a,b)=> Math.abs(a[2]-(last-1)) - Math.abs(b[2]-(last-1)));
      const pick1 = rem[0];
      used.add(pick1[0]); out.push(pick1);
      last = Math.min(last, pick1[2]);
    }
    out.sort((a,b)=> b[2] - a[2]);
    state.vols = out;
  }

  // 指标生：走统一的候选排序；优先选已经在这 12 个志愿里的学校（保证双填）
  const cands = indCandidates();
  state.indAlts = cands.slice(0,5).map(x=>x.r[0]);
  // 「保确定性」：只要本档存在「校线 ≤ 你的预估分」的学校，就锁定其中层次最高的那所；
  // 该档全部高于预估分时，才退而取 reach 最小（最接近）的一所。
  const _pi = pickIndicator();          // 只用来提供「档位信息」，不再决定选哪所
  // 选中 = 候选评分第一名：这样「看到的第一个推荐」就是实际选中的，
  // 也允许指标生冲高（不再限制在预估分所在档内）
  let _pickInd = (cands[0] && cands[0].r) || null;
  if (!_pickInd && _pi && _pi.r){
    // 候选为空时退到 pickIndicator，但必须仍然满足 reach 上限——
    // 否则会出现「指标校线比你高 40 分」这种根本不可能命中的推荐
    const _rr = IND_REACH[tier] || IND_REACH['A'];
    const _rch = _pi.r[2] - S;
    if (_pi.r[5] <= S && _rch <= _rr[1] && _rch >= _rr[0]) _pickInd = _pi.r;
  }
  state.ind = _pickInd;
  state.indBandInfo = _pi ? {idx: _pi.band.idx, ti: _pi.ti, cum: _pi.band.cum, top: _pi.band.top,
                             bottom: _pi.band.bottom, qsum: _pi.band.qsum, size: _pi.band.length} : null;
  const inPlan = new Set(out.map(v=>v[0]));
  // 兜底：指标校必须出现在 12 志愿里（双填）。同分时也要能插进去——
  // 直接把「首个线 ≤ 指标校线」的位置替换成指标校，再重排，保证单调不增。
  if (state.ind && !inPlan.has(state.ind[0])){
    const L = state.ind[2];
    let idx = out.findIndex(v => v[2] <= L);
    if (idx < 0) idx = out.length - 1;          // 指标校线低于全部志愿 → 顶替末位
    if (idx >= 0){
      out[idx] = state.ind;
      out.sort((a, b) => b[2] - a[2]);
      state.vols = out;
    }
  }

  // 走读：只勾通勤可达（宝安/南山）且增益最大的，最多 4 个
  const gains = out.map((v,i)=>{
    if (!v[3] || v[3] >= v[2]) return null;   // 无走读线或走读线与住宿线同分（全走读校）→ 勾了无增量
    if (!v[3]) return null;
    if (!walkReach(v[0])) return null;               // 通勤不可达直接不勾
    const a = pStay(v[2]), b = 1-(1-a)*(1-pWalk(v[3])*K*Math.min(1,(v[4]||WR_FALLBACK)/WR_BASE));
    if (b - a < 0.01) return null;                   // 增益 <1pp 的不勾，腾出位置
    return {i, g:b-a};
  }).filter(Boolean).sort((x,y)=> y.g - x.g);
  // 刚从存档恢复时不要覆盖用户上次的勾选（只有一次机会）
  if (state.keepWalk) { state.keepWalk = false; }
  else {
    const gs = gains.slice(0, 4).map(x => x.i);
    const must = out.map((v, i) => walkPick.has(v[0]) ? i : -1).filter(i => i >= 0);
    const set = new Set(must);
    for (const i of gs){ if (set.size >= 4) break; set.add(i); }
    state.walk = set;
  }

  state.tier = tier;
  render();
  return {tier, rule};
}

function erf(x){const s=x<0?-1:1;x=Math.abs(x);
  const t=1/(1+0.3275911*x);
  const y=1-((((1.061405429*t-1.453152027)*t+1.421413741)*t-0.284496736)*t+0.254829592)*t*Math.exp(-x*x);
  return s*y;}
const N = z => 0.5*(1+erf(z/Math.SQRT2));

// 只查锚点表，不加任何校际修正（供 bodyBoost 与主流程共用）
function tabScore(r750){
  const tab = [[1,600],[4,597],[17,590],[46,580],[113,570],[200,548],[310,510],[465,450],[600,418],[750,388]];
  if (r750 <= 1) return 600;
  for (let i=0;i<tab.length-1;i++){
    const [r0,s0]=tab[i],[r1,s1]=tab[i+1];
    if (r750<=r1) return s0+(s1-s0)*(r750-r0)/(r1-r0);
  }
  const n = tab.length, [rA,sA] = tab[n-2], [rB,sB] = tab[n-1];
  const slope = (sB - sA) / (rB - rA);
  return Math.max(300, sB + slope * (r750 - rB));
}
// 校内百分位 → 全市等效位次（750 人届口径）
function pToR750(p){
  const k = (typeof state !== 'undefined' && state.kSchool) ? state.kSchool : 1.05;
  return p * 750 * (1.05 / k);
}

function suggestScore(rank, size, raw){
  const tab = [[1,600],[4,597],[17,590],[46,580],[113,570],[200,548],[310,510],[465,450],[600,418],[750,388]];
  const sz = +size || 750;
  // 先按本校竞争力折算成「全市等效位次」，再进锚点表。
  // 用「相对海湾」的写法：海湾（1.05）折算系数正好为 1，其 465 名 ↔ 449 分的校准不受影响；
  // 更强的初中（k > 1.05）等效位次变小 → 同等校排名换算出的总分上修。
  const k = (typeof state !== 'undefined' && state.kSchool) ? state.kSchool : 1.05;
  const pIn0 = Math.max(0, Math.min(1, (rank || 1) / sz));   // 校内百分位（加成用）
  rank = rank * 750 / sz * (1.05 / k);
  const _fin = v => { const x = v + bodyBoost(pIn0) + tierFix(pIn0); return raw ? Math.min(630, x) : Math.min(630, Math.round(x)); };
  if (rank <= 1) return _fin(600);
  for (let i=0;i<tab.length-1;i++){
    const [r0,s0]=tab[i],[r1,s1]=tab[i+1];
    if (rank<=r1) return _fin(s0+(s1-s0)*(rank-r0)/(r1-r0));
  }
  // 超出锚点表（750 名）后按最后一段斜率继续线性外推
  const n = tab.length, [rA,sA] = tab[n-2], [rB,sB] = tab[n-1];
  const slope = (sB - sA) / (rB - rA);
  return _fin(sB + slope * (rank - rB));
}
// 校内累积占比 → 全市累积占比
// 用 2026 官方计划累计反推（分数线 ≥ 该分的学校 AC 计划累计 ÷ 全市 AC 考生）：
//   590+ 海湾 2.27% / 全市 2.02% = 1.12×
//   580+ 海湾 6.13% / 全市 6.48% = 0.95×
//   570+ 海湾 15.1% / 全市 13.67% = 1.10×
// 即海湾整体约为全市平均的 1.05–1.10 倍，并非显著强校。
// state.kSchool 为竞争力倍数：本校累积占比 ÷ 该倍数 = 全市累积占比
// 分数 → 校排（suggestScore 的逆函数，同一张锚点表，保证来回一致）
function rankForScore(sc, size){
  const sz = Math.max(1, +size || 900);
  // 用二分反解 suggestScore，保证「改分数 ↔ 反推校排」严格互逆
  // （加了中后段加成后，原解析解不再成立）
  if (sc >= suggestScore(1, sz, true)) return 1;
  if (sc <= suggestScore(sz, sz, true)) return sz;
  let lo = 1, hi = sz;
  while (lo < hi){
    const mid = (lo + hi) >> 1;
    if (suggestScore(mid, sz, true) > sc) lo = mid + 1; else hi = mid;
  }
  return lo;
}
// 改校排 → 同步预估分；改预估分 → 反推校排（两者始终一致）
function showErr(id, msg){
  const el = document.getElementById(id);
  if (!el) return;
  if (msg){ el.textContent = msg; el.classList.add('on'); }
  else { el.textContent = ''; el.classList.remove('on'); }
}
function onSizeChange(v){
  const size = Math.max(1, parseInt(v, 10) || 900);
  const r = +document.getElementById('rank').value || 1;
  if (r > size){
    setRank(size);
    showErr('rankErr', `原校排名 ${r} 已超出新的年级人数（${size} 人），已按第 ${size} 名计算`);
  } else { showErr('rankErr', ''); autoRecommend(); }
}
// 输入变化后自动重排（防抖 240ms，避免连续输入时闪烁）
let _autoT = null;
function autoRecommend(){
  if (_autoT) clearTimeout(_autoT);
  _autoT = setTimeout(() => {
    _autoT = null;
    try { recommendAll(); } catch(e) { render(); }
  }, 240);
}
function setRank(v){
  const size = +document.getElementById('size').value || 900;
  if (String(v).trim() === ''){ showErr('rankErr', ''); return; }   // 退格清空时不回写，允许继续输入
  let r = parseInt(v, 10);
  if (!Number.isFinite(r)){ showErr('rankErr', ''); return; }
  if (r > size){
    showErr('rankErr', `超出年级人数（${size} 人），校排名无效，已按第 ${size} 名计算`);
    r = size;
  } else if (r < 1){
    showErr('rankErr', '校排名最小为 1');
    r = 1;
  } else showErr('rankErr', '');
  const sc = suggestScore(r, size);
  showErr('estErr', '');
  state.rank = r; state.est = sc;
  document.getElementById('est').value = sc;
  if (String(v).trim() !== String(r)) document.getElementById('rank').value = r;   // 仅越界被夹时才回写
  autoRecommend();
}
function setEst(v){
  const size = +document.getElementById('size').value || 900;
  if (String(v).trim() === ''){ showErr('estErr', ''); return; }    // 同理，空值不兜底
  let sc = parseInt(v, 10);
  if (!Number.isFinite(sc)){ showErr('estErr', ''); return; }
  if (sc < 300) return;          // 还在输入中（1~3 位数），先不处理，避免把「5」改成「300」
  if (sc > 630){
    showErr('estErr', '超过中考总分满分 630，预估分无效，已按 630 计算');
    sc = 630;
    document.getElementById('est').value = 630;   // 越界才回写
  } else showErr('estErr', '');
  const r = Math.round(rankForScore(sc, size));
  state.est = sc; state.rank = Math.max(1, Math.min(size, r));
  document.getElementById('est').value = sc;
  document.getElementById('rank').value = state.rank;
  if (state.rank >= size && r > size)
    showErr('rankErr', `按 ${sc} 分换算的校排名超出年级人数（${size} 人），已按第 ${size} 名计算`);
  else showErr('rankErr', '');
  autoRecommend();
}
function cityPct(p){
  // 与分数换算同口径：相对海湾折算（海湾 1.05 → 系数 1）
  const k = state.kSchool || 1.05;
  return Math.min(1, Math.max(0, p * 1.05 / k));
}
function tagOf(d){ const b = bucketOf(d); return BUCKET_NAME[b]; }
function clsOf(t){ return t==='冲'?'rush':t==='稳'?'strive':t==='保'?'steady':'fb'; }
const byName0 = new Map(DATA.map(r=>[r[0],r]));
let CUR = DATA;                       // 当前类别（AC / D）的数据视图

  // 新建公办普高没有前三年录取线 → 按官方口径用「当年全市公办普高第一批最低线」补齐再降 20
  //   见《2025 中考中招政策问答（十一）》：近三年新建的公办普高，某年份无本校线时用该年份全市最低线代替
  (function fillNewSchoolCtrl(){
    const CITY_MIN_AC = 449;   // 2026 全市公办普高第一批 AC 类最低录取线
    const CITY_MIN_D  = 459;   // 同上，D 类
    CUR.forEach(r => {
      if (!r[5])  r[5]  = Math.max(1, Math.round((CITY_MIN_AC * 2 + r[2]) / 3) - 20);
      if (!r[10]) r[10] = Math.max(1, Math.round((CITY_MIN_D  * 2 + r[11]) / 3) - 20);
    });
  })();
let byName = byName0;
const state = {vols: [], walk: new Set(), est: 600, sigma: 9, rank: 1, ind: null,
               pick: null, cat: 'AC', indAlts: [], noVoc: false, rent: true, kSchool: 1.05, estRaw: 600, shiftOn: true};

function setSigma(v){
  const n = +v;
  if (!n || n < 1 || n > 30) return;
  state.sigmaAuto = false;
  state.sigma = n;
  const h = document.getElementById('sigmaHint');
  if (h) h.innerHTML = '（已手改）';
  render();
}
// ===== 初中学校预设 =====
// 人数：2027 届（2024 年入学）招生班数 × 班额推算；竞争力：以海湾中学 1.05× 为基准，
//   k = 1.05 × √(本校四大率 ÷ 海湾四大率)，海湾四大率按 2.27%（2026 届实测）计。
//   四大率均取自 2026 届公开数据（教育局不发布，来自家委会/自媒体统计），属估値。
const SCHOOLS = {
  // k = 1.05 × (公办率 ÷ 62.03%)  —— 以中位段定基线
  //   × 四大率尾部修正：四大率明显高于「同公办率学校应有的水平」时上调，最多 +0.10
  '海湾中学': { size: 900, k: 1.05, quota: 261, quotaBase: 750, pub: 62.0, top4: 2.27, top8: null, top10: 6.13,
    note: '宝安 · 年级 900 人（2026 届实考 750）；四大率 2.27%、十大率 6.13%、公办率 62.0%（本校实测）' },
  '宝安中学': { size: 800, k: 1.44, quota: 308, quotaBase: 800, pub: 82.4, top4: 5.8, top8: 26.8, top10: 29.0,
    note: '宝安 · 16 班×50 人≈800 人；四大率 5.8%、八大率 26.8%、公办率 82.4%（八大率显著高于四大，因大量尖子直升宝中高中部）' },
  '宝一外':   { size: 600, k: 1.18, quota: 201, quotaBase: 600, pub: 66.0, top4: 4.2, top8: 8.2, top10: 8.6,
    note: '宝安 · 12 班≈600 人（2026 实考 557）；四大率 4.2%、八大率 8.2%、公办率 66.0%' },
  '宝中外':   { size: 460, k: 1.35, quota: 157, quotaBase: 460, pub: 74.0, top4: 10.8, top8: null, top10: null,
    note: '宝安 · 2026 考生 460 人；四大率 10.8%（宝安第一，远超同公办率学校）、公办率约 74%' },
  '南外文华': { size: 360, k: 1.58, quota: 98, quotaBase: 360, pub: 90.0, top4: 8.0, top8: null, top10: null,
    note: '南山 · 8–9 班≈360 人；四大率约 8%、公办率 90%（南山公办第 3）' },
  '南实南海': { size: 850, k: 1.48, quota: 246, quotaBase: 800, pub: 84.8, top4: 6.0, top8: 21.5, top10: 13.0,
    note: '南山 · 2026 届 800 人（按 850 估）；四大率约 6%、八大率 21.5%、公办率 84.8%' },
};

// ===== 各初中指标生名额（2026 年官方实测）=====
// 来源：深圳市教育局《2026 年公办普通高中名额分配招生计划分配情况表（1）AC类》附件3
// 每所初中对 96 所公办高中的 AC 类「到校」名额逐项取自官方原表；
// 表里没有的高中 = 该校拿不到名额（值为 0），不是缺数据。
// 深圳规则：名额只分到校；D 类由各区统筹共享，不落到具体初中。
const QI_FULL = {
  '海湾中学': { total: 261, d: {'深中':8, '深中科技':3, '深中数理':3, '深中实验':3, '深实验':2, '深实验光明':4, '实验明理':4, '实验崇文':3, '实验卓越':3, '实验至臻':1, '深外':3, '深外龙华':3, '深外致远':2, '深外弘知':3, '深外博雅':3, '深外理工':2, '深高级':3, '深高东':4, '高级创新':3, '高级文博':4, '高级理慧':3, '高级有为':2, '三高':2, '启元中学':2, '益新中学':3, '深大附中':1, '深大附实验':2, '深二实':2, '二实明远':2, '深二高':4, '二高宝安':3, '二高深汕':3, '深二外':3, '科学高中':4, '科高龙岗':2, '七高':3, '南科大附中':3, '省实深圳':3, '深技大附中':2, '东师附深':2, '深北莫':2, '深理工附中':2, '曙光中学':3, '创新高级':3, '红岭中学':5, '福田中学':4, '北大附深':2, '西浦高中':2, '港中深明德':2, '翠园中学':2, '罗湖高级':2, '罗湖外语':3, '美术学校':1, '盐田高级':3, '南头中学':3, '育才中学':4, '育才一中':2, '侨高':3, '北师附中':2, '南外':2, '宝安中学':4, '新安中学':3, '宝一外':3, '西乡中学':3, '沙井中学':2, '松岗中学':1, '石岩外国语':2, '福海中学':2, '龙津中学':4, '燕川中学':4, '龙城高级':4, '平冈中学':2, '龙岗二高':3, '布吉中学':1, '横岗高级':3, '平湖外国语':1, '华附龙岗':3, '龙实高':1, '龙华中学':1, '观澜中学':3, '龙华高级':2, '艺术高中':1, '格致中学':2, '红山中学':2, '龙华外国语':2, '致理中学':5, '龙科高':6, '坪山高级':3, '聚龙科中':3, '光明高级':5, '光明中学':2, '中科附高':2, '人附深':3, '红岭大鹏':2} },
  '宝安中学': { total: 308, d: {'深中':9, '深中科技':4, '深中数理':4, '深中实验':4, '深实验':3, '深实验光明':5, '实验明理':4, '实验崇文':4, '实验卓越':3, '实验至臻':2, '深外':4, '深外龙华':4, '深外致远':2, '深外弘知':4, '深外博雅':4, '深外理工':2, '深高级':4, '深高东':4, '高级创新':3, '高级文博':4, '高级理慧':4, '高级有为':2, '三高':3, '启元中学':3, '益新中学':3, '深大附中':1, '深大附实验':3, '深二实':2, '二实明远':3, '深二高':4, '二高宝安':4, '二高深汕':3, '深二外':3, '科学高中':5, '科高龙岗':2, '七高':4, '南科大附中':3, '省实深圳':3, '深技大附中':2, '东师附深':2, '深北莫':3, '深理工附中':2, '曙光中学':3, '创新高级':3, '红岭中学':5, '福田中学':4, '北大附深':2, '西浦高中':3, '港中深明德':3, '翠园中学':3, '罗湖高级':2, '罗湖外语':3, '美术学校':2, '盐田高级':4, '南头中学':4, '育才中学':5, '育才一中':3, '侨高':3, '北师附中':2, '南外':3, '宝安中学':4, '新安中学':3, '宝一外':3, '西乡中学':4, '沙井中学':2, '松岗中学':1, '石岩外国语':2, '福海中学':3, '龙津中学':4, '燕川中学':4, '龙城高级':4, '平冈中学':3, '龙岗二高':4, '布吉中学':2, '横岗高级':3, '平湖外国语':1, '华附龙岗':4, '龙实高':2, '龙华中学':1, '观澜中学':4, '龙华高级':2, '艺术高中':2, '格致中学':2, '红山中学':2, '龙华外国语':2, '致理中学':6, '龙科高':7, '坪山高级':3, '聚龙科中':4, '光明高级':6, '光明中学':2, '中科附高':3, '人附深':4, '红岭大鹏':3} },
  '宝一外': { total: 201, d: {'深中':6, '深中科技':2, '深中数理':2, '深中实验':2, '深实验':2, '深实验光明':3, '实验明理':3, '实验崇文':2, '实验卓越':2, '实验至臻':1, '深外':2, '深外龙华':3, '深外致远':2, '深外弘知':3, '深外博雅':2, '深外理工':1, '深高级':3, '深高东':3, '高级创新':2, '高级文博':3, '高级理慧':2, '高级有为':1, '三高':2, '启元中学':2, '益新中学':2, '深大附中':1, '深大附实验':2, '深二实':1, '二实明远':2, '深二高':3, '二高宝安':2, '二高深汕':2, '深二外':2, '科学高中':3, '科高龙岗':1, '七高':2, '南科大附中':2, '省实深圳':2, '深技大附中':2, '东师附深':1, '深北莫':2, '深理工附中':1, '曙光中学':2, '创新高级':2, '红岭中学':3, '福田中学':3, '北大附深':1, '西浦高中':2, '港中深明德':2, '翠园中学':2, '罗湖高级':1, '罗湖外语':2, '美术学校':1, '盐田高级':3, '南头中学':2, '育才中学':3, '育才一中':2, '侨高':2, '北师附中':1, '南外':2, '宝安中学':3, '新安中学':2, '宝一外':2, '西乡中学':3, '沙井中学':1, '松岗中学':1, '石岩外国语':1, '福海中学':2, '龙津中学':3, '燕川中学':3, '龙城高级':3, '平冈中学':2, '龙岗二高':2, '布吉中学':1, '横岗高级':2, '平湖外国语':1, '华附龙岗':2, '龙实高':1, '龙华中学':1, '观澜中学':3, '龙华高级':2, '艺术高中':1, '格致中学':2, '红山中学':2, '龙华外国语':2, '致理中学':4, '龙科高':4, '坪山高级':2, '聚龙科中':3, '光明高级':4, '光明中学':1, '中科附高':2, '人附深':3, '红岭大鹏':2} },
  '宝中外': { total: 157, d: {'深中':5, '深中科技':2, '深中数理':2, '深中实验':2, '深实验':1, '深实验光明':2, '实验明理':2, '实验崇文':2, '实验卓越':2, '实验至臻':1, '深外':2, '深外龙华':2, '深外致远':1, '深外弘知':2, '深外博雅':2, '深外理工':1, '深高级':2, '深高东':2, '高级创新':2, '高级文博':2, '高级理慧':2, '高级有为':1, '三高':1, '启元中学':1, '益新中学':2, '深大附中':1, '深大附实验':1, '深二实':1, '二实明远':1, '深二高':2, '二高宝安':2, '二高深汕':2, '深二外':2, '科学高中':2, '科高龙岗':1, '七高':2, '南科大附中':2, '省实深圳':2, '深技大附中':1, '东师附深':1, '深北莫':1, '深理工附中':1, '曙光中学':2, '创新高级':2, '红岭中学':3, '福田中学':2, '北大附深':1, '西浦高中':2, '港中深明德':1, '翠园中学':1, '罗湖高级':1, '罗湖外语':2, '美术学校':1, '盐田高级':2, '南头中学':2, '育才中学':2, '育才一中':1, '侨高':2, '北师附中':1, '南外':1, '宝安中学':2, '新安中学':2, '宝一外':2, '西乡中学':2, '沙井中学':1, '松岗中学':1, '石岩外国语':1, '福海中学':1, '龙津中学':2, '燕川中学':2, '龙城高级':2, '平冈中学':1, '龙岗二高':2, '布吉中学':1, '横岗高级':2, '平湖外国语':1, '华附龙岗':2, '龙实高':1, '龙华中学':1, '观澜中学':2, '龙华高级':1, '艺术高中':1, '格致中学':1, '红山中学':1, '龙华外国语':1, '致理中学':3, '龙科高':4, '坪山高级':2, '聚龙科中':2, '光明高级':3, '光明中学':1, '中科附高':1, '人附深':2, '红岭大鹏':1} },
  '南外文华': { total: 98, d: {'深中':3, '深中科技':1, '深中数理':1, '深中实验':1, '深实验':1, '深实验光明':2, '实验明理':1, '实验崇文':1, '实验卓越':1, '实验至臻':1, '深外':1, '深外龙华':1, '深外致远':1, '深外弘知':1, '深外博雅':1, '深外理工':1, '深高级':1, '深高东':1, '高级创新':1, '高级文博':1, '高级理慧':1, '高级有为':1, '三高':1, '启元中学':1, '益新中学':1, '深大附中':1, '深大附实验':1, '深二实':1, '二实明远':1, '深二高':1, '二高宝安':1, '二高深汕':1, '深二外':1, '科学高中':1, '科高龙岗':1, '七高':1, '南科大附中':1, '省实深圳':1, '深技大附中':1, '东师附深':1, '深北莫':1, '深理工附中':1, '曙光中学':1, '创新高级':1, '红岭中学':2, '福田中学':1, '北大附深':1, '西浦高中':1, '港中深明德':1, '翠园中学':1, '罗湖高级':1, '罗湖外语':1, '盐田高级':1, '南头中学':1, '育才中学':2, '育才一中':1, '侨高':1, '北师附中':1, '南外':1, '宝安中学':1, '新安中学':1, '宝一外':1, '西乡中学':1, '沙井中学':1, '石岩外国语':1, '福海中学':1, '龙津中学':1, '燕川中学':1, '龙城高级':1, '平冈中学':1, '龙岗二高':1, '布吉中学':1, '横岗高级':1, '华附龙岗':1, '龙实高':1, '观澜中学':1, '龙华高级':1, '格致中学':1, '红山中学':1, '龙华外国语':1, '致理中学':2, '龙科高':2, '坪山高级':1, '聚龙科中':1, '光明高级':2, '光明中学':1, '中科附高':1, '人附深':1, '红岭大鹏':1} },
  '南实南海': { total: 246, d: {'深中':7, '深中科技':3, '深中数理':3, '深中实验':3, '深实验':2, '深实验光明':4, '实验明理':3, '实验崇文':3, '实验卓越':3, '实验至臻':1, '深外':3, '深外龙华':3, '深外致远':2, '深外弘知':3, '深外博雅':3, '深外理工':2, '深高级':3, '深高东':3, '高级创新':3, '高级文博':3, '高级理慧':3, '高级有为':2, '三高':2, '启元中学':2, '益新中学':3, '深大附中':1, '深大附实验':2, '深二实':2, '二实明远':2, '深二高':3, '二高宝安':3, '二高深汕':3, '深二外':3, '科学高中':4, '科高龙岗':2, '七高':3, '南科大附中':3, '省实深圳':2, '深技大附中':2, '东师附深':2, '深北莫':2, '深理工附中':2, '曙光中学':3, '创新高级':2, '红岭中学':4, '福田中学':4, '北大附深':2, '西浦高中':2, '港中深明德':2, '翠园中学':2, '罗湖高级':2, '罗湖外语':3, '美术学校':1, '盐田高级':3, '南头中学':3, '育才中学':4, '育才一中':2, '侨高':3, '北师附中':1, '南外':2, '宝安中学':4, '新安中学':3, '宝一外':3, '西乡中学':3, '沙井中学':2, '松岗中学':1, '石岩外国语':1, '福海中学':2, '龙津中学':3, '燕川中学':3, '龙城高级':3, '平冈中学':2, '龙岗二高':3, '布吉中学':1, '横岗高级':2, '平湖外国语':1, '华附龙岗':3, '龙实高':1, '龙华中学':1, '观澜中学':3, '龙华高级':2, '艺术高中':1, '格致中学':2, '红山中学':2, '龙华外国语':2, '致理中学':5, '龙科高':6, '坪山高级':2, '聚龙科中':3, '光明高级':5, '光明中学':2, '中科附高':2, '人附深':3, '红岭大鹏':2} },
};

const QI_D_POOL = {
  '宝安区': { total: 2092, share: 0.2617, d: {'深中':21, '深中科技':31, '深中数理':31, '深中实验':31, '深实验':7, '深实验光明':16, '实验明理':29, '实验崇文':31, '实验卓越':27, '实验至臻':13, '深外':12, '深外龙华':21, '深外致远':22, '深外弘知':32, '深外博雅':31, '深外理工':17, '深高级':21, '深高东':28, '高级创新':24, '高级文博':30, '高级理慧':26, '高级有为':16, '三高':21, '启元中学':14, '益新中学':15, '深大附中':6, '深大附实验':19, '深二实':13, '二实明远':18, '深二高':26, '二高宝安':16, '二高深汕':31, '深二外':30, '科学高中':29, '科高龙岗':18, '七高':31, '南科大附中':23, '省实深圳':21, '深技大附中':21, '东师附深':20, '深北莫':17, '深理工附中':9, '曙光中学':15, '创新高级':14, '红岭中学':31, '福田中学':26, '北大附深':15, '西浦高中':20, '港中深明德':16, '翠园中学':13, '罗湖高级':17, '罗湖外语':19, '美术学校':16, '盐田高级':29, '南头中学':25, '育才中学':19, '育才一中':13, '侨高':20, '北师附中':10, '南外':15, '宝安中学':23, '新安中学':24, '宝一外':22, '西乡中学':30, '沙井中学':23, '松岗中学':10, '石岩外国语':18, '福海中学':20, '龙津中学':33, '燕川中学':33, '龙城高级':28, '平冈中学':21, '龙岗二高':32, '布吉中学':17, '横岗高级':29, '平湖外国语':13, '华附龙岗':31, '龙实高':14, '龙华中学':16, '观澜中学':31, '龙华高级':18, '艺术高中':16, '格致中学':22, '红山中学':22, '龙华外国语':22, '致理中学':34, '龙科高':33, '坪山高级':25, '聚龙科中':32, '光明高级':34, '光明中学':23, '中科附高':25, '人附深':25, '红岭大鹏':19} },
  '南山区': { total: 600, share: 0.0751, d: {'深中':6, '深中科技':10, '深中数理':10, '深中实验':10, '深实验':2, '深实验光明':4, '实验明理':8, '实验崇文':9, '实验卓越':8, '实验至臻':3, '深外':3, '深外龙华':6, '深外致远':6, '深外弘知':10, '深外博雅':9, '深外理工':5, '深高级':6, '深高东':8, '高级创新':7, '高级文博':9, '高级理慧':7, '高级有为':4, '三高':6, '启元中学':4, '益新中学':4, '深大附中':2, '深大附实验':5, '深二实':3, '二实明远':5, '深二高':7, '二高宝安':4, '二高深汕':9, '深二外':9, '科学高中':8, '科高龙岗':5, '七高':10, '南科大附中':6, '省实深圳':6, '深技大附中':6, '东师附深':5, '深北莫':4, '深理工附中':2, '曙光中学':4, '创新高级':4, '红岭中学':9, '福田中学':7, '北大附深':4, '西浦高中':5, '港中深明德':4, '翠园中学':3, '罗湖高级':5, '罗湖外语':5, '美术学校':4, '盐田高级':8, '南头中学':7, '育才中学':5, '育才一中':3, '侨高':6, '北师附中':3, '南外':4, '宝安中学':6, '新安中学':7, '宝一外':6, '西乡中学':9, '沙井中学':6, '松岗中学':3, '石岩外国语':5, '福海中学':5, '龙津中学':10, '燕川中学':11, '龙城高级':8, '平冈中学':6, '龙岗二高':11, '布吉中学':5, '横岗高级':8, '平湖外国语':3, '华附龙岗':10, '龙实高':4, '龙华中学':4, '观澜中学':10, '龙华高级':5, '艺术高中':4, '格致中学':6, '红山中学':6, '龙华外国语':6, '致理中学':13, '龙科高':11, '坪山高级':7, '聚龙科中':10, '光明高级':13, '光明中学':6, '中科附高':7, '人附深':7, '红岭大鹏':5} },
};
const D_POOL_TOTAL = 7993;

const AC_CANDIDATES = 88031;      // 全市 AC 类考生（估）
const D_CANDIDATES  = 58700;      // 全市 D 类考生（估，按 AC:D ≈ 6:4）

// 六所初中所属区（决定 D 类走哪个区的共享池）
const SCHOOL_DISTRICT = {
  '海湾中学': '宝安区', '宝安中学': '宝安区', '宝一外': '宝安区', '宝中外': '宝安区',
  '南外文华': '南山区', '南实南海': '南山区',
};
function districtOf(sch){ return SCHOOL_DISTRICT[sch] || '宝安区'; }   // 全市 AC 考生数，用于「其他」初中的估算

// 把当前初中的指标名额写回 CUR 的 [6]
function applyQuota(){
  const rec = (typeof QI_FULL !== 'undefined') ? QI_FULL[(state.school || (document.getElementById('school') || {}).value || '海湾中学')] : null;
  const size = state.size || 900;
  CUR.forEach(r => {
    if (state.cat === 'D'){
      // D 类：官方不到校，按区共享池（宝安 / 南山）取数
      const pool = (typeof QI_D_POOL !== 'undefined') ? QI_D_POOL[districtOf(state.school)] : null;
      r[6] = pool ? (pool.d[r[0]] || 0) : 0;
    } else if (rec){
      r[6] = rec.d[r[0]] || 0;
    } else {
      r[6] = Math.max(1, Math.round((r[19] || 0) * 0.5 * size / AC_CANDIDATES));
    }
  });
}

// 用指定竞争力（临时）算一次分，用于展示「上修 / 下修多少分」
// 位次法说明：按所选初中的实际竞争力重新描述
function renderMethodNote(){
  const el = document.getElementById('methodNote');
  if (!el) return;
  const size = +document.getElementById('size').value || 900;
  const sch = state.school || '海湾中学';
  const k = state.kSchool || 1.05;
  const p = (typeof SCHOOLS !== 'undefined') ? SCHOOLS[sch] : null;

  if (sch === '海湾中学'){
    el.innerHTML = '位次法：用<b>海湾中学</b> 2026 年中考分段（前四名 600/599/597/597，'
      + '590+ 17 人，580+ 46 人，570+ 113 人）把校排名换算成分数；'
      + '分数法（校内得分率）会系统性低估约 10 分，这里以位次法为准。'
      + `尾部按 <b>公办率 62.0%</b> 校准（2026 届 750 人里 465 人上公办）——`
      + `换算到本届 ${size} 人，公办线约落在<b>第 ${Math.round(0.62 * size)} 名</b>（449 分），`
      + '所以末尾名次不再是“人人能上公办”。';
    return;
  }

  if (!p){
    el.innerHTML = '位次法：锚点表来自<b>海湾中学</b> 2026 年中考分段。'
      + '你选的是「其他」学校，现在按 <b>' + k + '×</b> 折算——'
      + '如果本校明显强于或弱于全市平均，请在上面「本校全市竞争力」手动改，'
      + '否则换算出来的分数会偏高或偏低。';
    return;
  }

  const base = scoreAtK(+document.getElementById('rank').value || 1, +document.getElementById('size').value || 900, 1.05);
  const now  = suggestScore(+document.getElementById('rank').value || 1, +document.getElementById('size').value || 900);
  const d = now - base;
  const cmp = d > 0 ? `上修 <b>${d} 分</b>` : (d < 0 ? `下修 <b>${-d} 分</b>` : '基本持平');
  el.innerHTML = '位次法：锚点表来自<b>海湾中学</b> 2026 年中考分段。'
    + `你选的是 <b>${sch}</b>——本校公办普高率 <b>${p.pub}%</b>（定中位段）、`
    + `四大率 <b>${p.top4}%</b>${p.top8 ? `、八大率 <b>${p.top8}%</b>` : ''}（定尾巴厚度），`
    + `复合得出竞争力 <b>${k}×</b>，把校排名折算成全市等效位次后再查表。`
    + `当前校排名下，换算出的总分比海湾中学 ${cmp}。`
    + (bodyBoost(1) > 0
        ? `<br>中后段加成：公办率比海湾每高 1 个百分点，20% 之后的学生等效分额外上浮 0.6 分`
          + `（本校上限 +${Math.round(bodyBoost(1))} 分，${Math.round((+document.getElementById('rank').value||1) / (+document.getElementById('size').value||900) * 100)}% 位当前加 ${Math.round(bodyBoost((+document.getElementById('rank').value||1) / (+document.getElementById('size').value||900)))} 分）。`
        : '')
    + (p.top8 && p.top8 > p.top4 * 3
        ? `<br><span style="color:var(--ink3)">注：八大率（${p.top8}%）远高于四大率（${p.top4}%），说明大量学生直升本校高中部——`
          + `这类学校的中上层比头部更能打，填志愿时「保」的档位可以更稳。</span>`
        : '')
    + '<br><span style="color:var(--ink3)">说明：深圳不公布各初中的分数分布，只能按升学率推算，'
    + '所以差距越大误差越大；有更准的本校数据可直接调上面的竞争力。</span>';
}

// ===== 中后段加成 =====
// 强校的优势不只在头部：公办普高率越高，说明「中后段学生也能稳上公办」。
// 这里按公办率差额给一个随百分位递增的分值补偿，只在 20% 之后生效，20% 之前为 0。
//   幅度 = 0.6 × (本校公办率 − 海湾 62.03%)，上限 +20 分
//   海湾自身为 0，不影响原有校准。
function bodyBoost(p){
  const s = (typeof SCHOOLS !== 'undefined') ? SCHOOLS[state.school] : null;
  if (!s || s.pub == null) return 0;
  const pr = Math.max(0.30, Math.min(0.98, s.pub / 100));   // 本校公办率所在的校内百分位
  const B  = Math.max(0, Math.min(20, 0.6 * (s.pub - 62.03)));
  const t  = pp => Math.max(0, Math.min(1, (pp - 0.20) / 0.80));

  if (p <= pr){
    // 公办线以上：中后段加成，但要平滑收敛到「(公办率百分位, 449 分)」这个锚点，
    // 否则强校的曲线会被整体抬高，最后一个学生也落在 449 以上 = 宣称 100% 公办率
    const C = tabScore(pToR750(pr)) + B * t(pr) - 449;
    const w = Math.pow(Math.min(1, p / pr), 2);            // 越靠近公办率百分位，修正越强
    return B * t(p) - C * w;
  }
  // 公办线以下：从 449 线性落到全校最后一名的基准分
  const floor = tabScore(pToR750(1));
  const target = 449 + (floor - 449) * ((p - pr) / Math.max(0.02, 1 - pr));
  return target - tabScore(pToR750(p));
}

// ===== 多档位校准（四大 / 八大 / 十大）=====
// 每个档位都给一个锚点：该档的「率」对应的校内百分位，等效分应等于该档的城市线。
//   四大 587 / 八大 582 / 十大 579 / 二十大 571 / 三十大 563
// 只使用口径一致、偏差 ≤8 分的锚点；偏差过大的（含直升/指标生降分导致录取率虚高）直接丢弃。
// 二十大、三十大没有独立的「率」数据，由「十大锚点 → 公办率锚点」的分段插值自然覆盖。
const CITY_LINE = { t4: 587, t8: 582, t10: 579, t20: 571, t30: 563 };

function tierFix(p){
  const s = (typeof SCHOOLS !== 'undefined') ? SCHOOLS[state.school] : null;
  if (!s) return 0;
  const k = (typeof state !== 'undefined' && state.kSchool) ? state.kSchool : 1.05;
  const pr = Math.max(0.30, Math.min(0.98, (s.pub || 62) / 100));
  if (p >= pr) return 0;

  const base = pp => tabScore(pp * 750 * (1.05 / k)) + bodyBoost(pp);
  const pts = [];
  // 四大率口径最可靠（主要靠统招），允许 ±12 的修正；
  // 八大 / 十大含直升与指标生降分，口径噪声大，只接受 ±8 以内，超出的视为率虚高、丢弃。
  const push = (rate, line, tol) => {
    if (!rate) return;
    const pp = rate / 100;
    if (pp >= pr) return;                       // 超过公办率百分位，不成立
    const d = line - base(pp);
    if (Math.abs(d) <= 3) return;                 // 3 分以内视为口径噪声，不调整（保护锚点表本身）
    if (Math.abs(d) > tol) return;               // 超出容差，丢弃
    pts.push({ p: pp, d });
  };
  push(s.top4,  CITY_LINE.t4,  12);
  push(s.top8,  CITY_LINE.t8,  8);
  push(s.top10, CITY_LINE.t10, 8);
  if (!pts.length) return 0;

  pts.sort((a, b) => a.p - b.p);
  const clean = [pts[0]];
  for (let i = 1; i < pts.length; i++)
    if (pts[i].p > clean[clean.length - 1].p + 1e-6) clean.push(pts[i]);

  if (p <= clean[0].p) return clean[0].d;        // 头部：保持第一段修正量
  const last = clean[clean.length - 1];
  if (p >= last.p) return last.d * (1 - (p - last.p) / (pr - last.p));   // 末段线性收敛到 0
  for (let i = 0; i < clean.length - 1; i++){
    const a = clean[i], b = clean[i + 1];
    if (p <= b.p) return a.d + (b.d - a.d) * (p - a.p) / (b.p - a.p);
  }
  return 0;
}

function scoreAtK(rank, size, k){
  const saved = state.kSchool;
  state.kSchool = k;
  const v = (typeof suggestScore === 'function') ? suggestScore(rank, size) : 0;
  state.kSchool = saved;
  return v;
}

function setSchool(v){
  state.school = v;
  const sizeEl = document.getElementById('size');
  const tipEl  = document.getElementById('schoolTip');
  const preset = SCHOOLS[v];
  if (preset){
    sizeEl.value = preset.size;
    sizeEl.disabled = true;
    sizeEl.style.opacity = .7;
    state.kSchool = preset.k;
    if (tipEl){
      let t = preset.note;
      if (preset.quota){
        const cov = Math.round(preset.quota / preset.quotaBase * 100);
        t += `。指标生名额共 <b>${preset.quota} 个</b>（2026 届 ${preset.quotaBase} 人时，96 所公办高中加总）`
           + `，约覆盖校内前 <b>${cov}%</b>（名额随考生数同比放大，覆盖率基本不变）`;
      } else {
        t += '。指标生总名额未公开（7 所重点高中合计 32 个为实测）';
      }
      tipEl.innerHTML = t;
    }
  } else {
    sizeEl.disabled = false;
    sizeEl.style.opacity = 1;
    state.kSchool = 1.05;
    if (tipEl) tipEl.innerHTML = '自己填年级人数；竞争力默认 1.05×，可按本校往年四大率自行调整';
  }
  applyQuota();
  syncKSelect();
  // 人数变了要重算排名映射，再重排
  const r = +document.getElementById('rank').value || 1;
  if (r > (+sizeEl.value || 900)) document.getElementById('rank').value = sizeEl.value;
  const rk0 = +document.getElementById('rank').value || 1;
  const sz0 = +sizeEl.value || 900;
  // 刚从存档恢复：保留恢复的分数与 12 个志愿，不要按新校重新生成
  if (state.keepPlan){
    state.keepPlan = false;
    render();
    return;
  }

  const sc = suggestScore(rk0, sz0);
  document.getElementById('est').value = sc;

  render();
  autoRecommend();
}

// 让竞争力下拉始终能显示当前值（各校 k 值不在固定选项里时动态补一个）
function syncKSelect(){
  const sel = document.getElementById('ks');
  if (!sel) return;
  const cur = String(state.kSchool || 1.05);
  let hit = null;
  for (const o of sel.options) if (o.value === cur) hit = o;
  if (!hit){
    hit = document.createElement('option');
    hit.value = cur;
    hit.textContent = cur + '×（按初中校自动设定）';
    sel.appendChild(hit);
  }
  sel.value = cur;
}

function setK(v){ state.kSchool = +v || 1.05; render(); }
function toggleRent(v){
  state.rent = v;
  render();
}

// 手动加入池外学校（2027 新校 / 库里没有的学校）——用行内表单，不用 prompt（微信内可能被拦）
function toggleCustom(){
  const f = document.getElementById('customForm');
  f.style.display = (f.style.display === 'none' ? 'block' : 'none');
  if (f.style.display === 'block') document.getElementById('cName').focus();
}
function doAddCustom(){
  const nameEl = document.getElementById('cName');
  const name = (nameEl.value || '').trim();
  if (!name){ nameEl.focus(); return; }
  const line = Math.max(300, Math.min(630, parseInt(document.getElementById('cLine').value, 10) || 480));
  const cRaw = parseInt(document.getElementById('cCtrl').value, 10);
  const ctrl = Number.isFinite(cRaw) ? cRaw : line - 20;
  insertCustom(name, line, ctrl);
  nameEl.value = ''; document.getElementById('cLine').value = ''; document.getElementById('cCtrl').value = '';
  toggleCustom();
}
function insertCustom(name, line, ctrl){
  if (state.vols.length >= 12) state.vols.pop();      // 满了就顶掉末位
  // [0]名 [1]排名 [2]线 [3]走读线 [4]AC走读占比 [5]控制线 [6]AC名额 [7]D名额
  // [8]走读人数 [9]AC计划 [10]D线 [11]D走读线 [12]σ [13]累计位次 [14][15] [16]D走读占比
  // [17]26排名 [18]25排名 [19]AC计划 [20]D计划
  const row = [name, 999, line, 0, 0.065, ctrl, 4, 1, 0, 500,
               line + 18, 0, 10, 0, 0, 0, 0.065, 999, 999, 500, 120];
  const idx = state.vols.findIndex(v => v[2] < line);
  if (idx < 0) state.vols.push(row); else state.vols.splice(idx, 0, row);
  render();
}

function toggleVoc(v){
  state.noVoc = v;
  render();
  if (v && state.vols.some(x=>isVoc(x[0]))){
    // 勾选后不清空已有志愿，只提示；重算推荐时才会排除
    document.getElementById('planWarn').innerHTML =
      '<div class="warnbar">已开启排除中职/艺体，但当前方案里仍有中职校——改一下校排或预估分即可自动重排剔除。</div>';
  }
}

function setCat(c){
  if (state.cat === c) return;
  state.cat = c;
  // D 类视图：线换成 2026 实测 D 类线，控制线同步平移，名额换成“宝安区的 D 类名额”（按区共享）
  CUR = (c === 'D')
    ? DATA.map(r => {
        const d = r.slice();
        d[2] = r[10];                       // D 类线
        d[3] = r[11];                       // D 走读线
        d[5] = r[5] + (r[10] - r[2]);       // D 控制线
        d[6] = r[7];                        // D 名义额
        d[9] = r[20] || r[9];               // D 类招生计划
        d[4] = r[16] || r[4];               // D 类走读占比（缺则退回整体口径）
        return d;
      }).sort((a, b) => b[2] - a[2])        // 按 D 类线重新排序（分档依赖降序）
    : DATA;
  if (c === 'D'){
    // 全市位次、26 年排名、25 年排名都按 D 类线重算（D 类线已降序排列）
    CUR.forEach((r, i) => { r[1] = i + 1; r[17] = i + 1; });
    applyQuota();
    // 25 年 D 排名：只在校内数据里排，缺 2025 线的新校留 0
    const byD25 = CUR.filter(r => r[14]).slice().sort((a, b) => b[14] - a[14]);
    byD25.forEach((r, i) => { r[18] = i + 1; });
    CUR.filter(r => !r[14]).forEach(r => { r[18] = 0; });
  }
  byName = new Map(CUR.map(r=>[r[0],r]));
  state.vols = state.vols.map(v => byName.get(v[0]) || v);
  state.ind  = state.ind ? (byName.get(state.ind[0]) || null) : null;
  document.querySelectorAll('[data-cat]').forEach(b=>{
    const on = b.dataset.cat === c;
    b.style.background = on ? 'var(--pri)' : '#fff';
    b.style.color = on ? '#fff' : 'var(--ink2)';
    b.style.borderColor = on ? 'var(--pri)' : 'var(--line)';
  });
  document.getElementById('catName').textContent = (c === 'D') ? 'D 类（非深户）' : 'AC 类（深户）';
  document.getElementById('catKv').textContent = (c === 'D') ? 'D' : 'AC';
  document.getElementById('indNote').innerHTML = (c === 'D')
    ? '控制线 = 该校前三年 <b>D 类</b>线（折算 630）均值 − 20。名额为 <b>宝安区的 D 类名额分配名额</b>——D 类名额按区共享，海湾的 D 类考生和全区一起竞争，所以名额数比 AC 类大得多（全市 D 考生中宝安约占 21%）。'
    : '控制线 = 该校前三年 AC 线（折算 630）均值 − 20，是<b>资格线不是录取线</b>；名额按 2025 招生计划估算（深中 8、实验 2、外语 3、高级 4、红岭 5、宝中 4、新安 6 为实测，其余 est=总计划×0.41%）。<b>建议填比第一批第 1 志愿高一档的学校</b>——它决定了你的分数上限。';
  document.getElementById('walkNote').innerHTML = (c === 'D')
    ? '走读占比使用 <b>D 类口径</b>（2025 计划表备注中的 D 类住宿 / 走读拆分）。<b>D 类走读比例普遍略高于 AC 类</b>：深实验 AC 4.6% / D 5.6%，深外 AC 5.9% / D 6.3%，红岭 AC 4.6% / D 5.0%。原因是 D 类总盘子小，走读配额摊下去反而占比更高。'
    : '走读占比使用 <b>AC 类口径</b>，<b>逐校实测</b>：取自 <b>2026 年招生计划表</b>的「总人数 / 住宿生 / 走读生」，并扣掉备注中 D 类那部分（AC 走读 = 总走读 − D 走读）。<br>多数学校在 6.4–6.6%（深实验 6.47%、宝安中学 6.54%、红岭 6.53%），但差异极大：<b>深中 15.1%、南头中学 36.3%、龙华中学 28.5%、燕川 13.4%</b>。<b>计划表未覆盖的学校退回 2025 口径，标 *</b>。占比越高，走读名额越多，走读的价值越大，因此 κ = 0.6 × min(1, 占比 ÷ 6.25%)。<br>走读的价值集中在你“卡线”的志愿上；末位兜底本来就是 100%，勾了也没有增量。通勤距离是硬约束。';
  autoRecommend();
}

function clearWalk(){ state.walk.clear(); render(); }
function clearInd(){ state.ind = null; render(); }

/* ---------- 学校选择器 ---------- */
/* ---------- 已填报学校对比弹层 ---------- */
// 几人间文字：优先事实表，其次结构化字段；全走读显示「走读」
function bedTxt(nm){
  const f = (typeof FACTS === 'object' && FACTS[nm]) ? FACTS[nm] : {};
  if (f.noDorm) return '全走读';
  const b = f.beds != null ? f.beds : ((PROF[nm] || {}).beds);
  if (b == null) return '—';
  return b + ' 人间';
}
function openPlanData(){
  const box = document.getElementById('planBody');
  const sub = document.getElementById('planSub');
  const vols = state.vols || [];
  if (!vols.length){ box.innerHTML = '<div class="meta">还没有志愿</div>'; sub.textContent = ''; return; }
  const indName = state.ind ? state.ind[0] : null;
  const inVols = indName ? vols.some(v => v[0] === indName) : false;

  // 行：指标生单独一行（未双填时），否则在对应志愿上打标
  const rows = [];
  if (indName && !inVols) rows.push({ name: indName, no: '指标', ind: true });
  vols.forEach((v, i) => rows.push({ name: v[0], no: String(i + 1), ind: (indName === v[0]) }));

  const yrs = ['2022','2023','2024','2025','2026'];
  const cell = (k, v) => `<td style="text-align:center">${v}</td>`;

  const body = rows.map(r => {
    const nm = r.name;
    const rr = byName.get(nm) || [];
    const p = PROF[nm] || {};
    const isD = state.cat === 'D';
    // 分数线 / 招生计划 / 走读人数：按当前类别取；排名与出口固定用 AC 口径
    const lineScore = isD ? (rr[10] || '—') : (rr[2] || '—');
    const walkScore = isD ? (rr[11] || 0) : (rr[3] || 0);
    const planN = isD ? (rr[20] || 0) : (rr[19] || 0);
    const walkN = isD ? (rr[22] || 0) : (rr[21] || 0);
    const quotaN = isD ? (rr[7] || 0) : (rr[6] || 0);
    const quotaLabel = isD ? '到区名额' : '本校指标名额';
    const rank = p.rank || {};
    const rk = yrs.map(y => rank[y] || '—');
    const rkStr = rk.map((x, i) => {
      const yr = yrs[i];
      // 2023 年蓝色着重；最后一列（2026）深色加粗
      const col = yr === '2023' ? 'var(--pri)' : (i === rk.length - 1 ? 'var(--ink)' : 'var(--ink3)');
      const bold = (yr === '2023' || i === rk.length - 1) ? 700 : 400;
      const bg = yr === '2023' ? 'background:#EEF3FF;border-radius:4px;padding:0 3px;' : '';
      return `<span style="color:${col};font-weight:${bold};${bg}">${x}</span>`;
    }).join('<span style="color:var(--ink3)">→</span>');
    const tk = p.tk == null ? '—' : p.tk.toFixed(1) + '%';
    const p6 = p.p600 == null ? '—' : p.p600.toFixed(1) + '%';
    // 毕业人数 ≈ 600 分以上人数 ÷ 600 分率；再乘特控率得到特控上线人数
    const gradN = (p.n600 && p.p600) ? Math.round(p.n600 / (p.p600 / 100)) : null;
    const tkN = (gradN && p.tk != null) ? Math.round(p.tk / 100 * gradN) : null;
    const tkCell = tk + (tkN ? `<div class="meta" style="font-size:10px">${tkN} 人</div>` : '');
    const p6Cell = p6 + (p.n600 ? `<div class="meta" style="font-size:10px">${p.n600} 人</div>` : '');
    const plan = planN;
    const quota = quotaN ? quotaN + ' 个' : '—';
    const walk = walkScore ? `${walkScore} 分` : '无';
    const tag = r.ind
      ? '<span style="background:#FEF3C7;color:#92400E;border-radius:4px;padding:0 5px;font-size:10px;margin-left:4px">指标</span>'
      : '';
    const posn = r.no === '指标'
      ? '<span style="color:#92400E;font-weight:700">指标生</span>'
      : `<span style="font-weight:700">${r.no}</span>`;
    return `<tr>
      <td style="text-align:center;white-space:nowrap">${posn}</td>
      <td style="white-space:nowrap"><b>${nm}</b>${tag}</td>
      <td style="text-align:center;white-space:nowrap">${p.d || '—'}</td>
      <td style="text-align:center;white-space:nowrap"><b>${lineScore}</b><div class="meta" style="font-size:10px">${planN - walkN} 人</div></td>
      <td style="text-align:center;white-space:nowrap">${walk}<div class="meta" style="font-size:10px">${walkN} 人</div></td>
      <td style="text-align:center;white-space:nowrap;font-size:11px">${rkStr}</td>
      <td style="text-align:center;white-space:nowrap">${tkCell}</td>
      <td style="text-align:center;white-space:nowrap">${p6Cell}</td>
      <td style="text-align:center;white-space:nowrap">${dormStars(nm)}<div class="meta" style="font-size:10px">${bedTxt(nm)}</div></td>
      <td style="text-align:center;white-space:nowrap">${ctStars(nm)}<div class="meta" style="font-size:10px">${ctLabel(p, nm).replace(/<[^>]+>/g,'')}</div></td>
      <td style="text-align:center;white-space:nowrap">${plan} 人<div class="meta" style="font-size:10px">${quotaLabel} ${quota}</div></td>
    </tr>`;
  }).join('');

  box.innerHTML = `
    <div class="tscroll">
      <table style="font-size:12px">
        <thead><tr>
          <th style="width:44px">#</th>
          <th>学校</th><th style="width:52px">区</th>
          <th style="width:70px">26 住宿线<br><span style="font-weight:400;font-size:9px" id="hdCat">AC 类</span></th>
          <th style="width:70px">26 走读线<br><span style="font-weight:400;font-size:9px" id="hdCat2">AC 类</span></th>
          <th style="width:150px">近 5 年全市排名<br><span style="font-weight:400;font-size:9px">22→26</span></th>
          <th style="width:74px">特控率<br><span style="font-weight:400;font-size:9px">2026 高考</span></th>
          <th style="width:80px">600 分率<br><span style="font-weight:400;font-size:9px">2026 高考</span></th>
          <th style="width:66px">住宿</th><th style="width:76px">食堂</th>
          <th style="width:96px">26 年招生计划<br><span style="font-weight:400;font-size:9px" id="hdQuota">本校指标名额</span></th>
        </tr></thead>
        <tbody>${body}</tbody>
      </table>
    </div>
    <div class="note" style="margin-top:10px">
      排名为全市<b>AC 类住宿线</b>排名（2022–2026，分数已折算 630）；26 分为 2026 年 AC 类住宿线；走读线为空表示 2026 年无走读计划。<br>
      <b>特控率、600 分率、招生计划均为 2026 年口径</b>：特控率与 600 分率取自 <b>2026 届高考</b>公开数据（特控线即原一本线；600 分率为 600 分以上人数 ÷ 该校毕业人数）；<b>特控率下方的数字</b>为特控上线人数（由「600 分以上人数 ÷ 600 分率」推出毕业人数后乘以特控率估算，非校方公布），<b>600 分率下方</b>为 600 分以上人数；<b>招生计划</b>为 2026 年招生计划表合计（AC＋D）。住宿 / 食堂星级为本站内部多因子评分，仅用于横向比较。<br>
      指标生一行为<b>名额分配批次</b>志愿，与第一批 12 个平行志愿<b>互不影响</b>；标「指标」表示该校同时出现在两批里（双填）。
    </div>`;

  const nInd = rows.filter(r => r.no === '指标').length;
  const catTxt = state.cat === 'D' ? 'D 类' : 'AC 类';
  sub.textContent = catTxt + ' ｜ ' + `${vols.length} 个平行志愿` + (nInd ? ' ＋ 1 个指标生' : (indName ? '（指标生已双填）' : ''));
  const e1 = document.getElementById('hdCat'), e2 = document.getElementById('hdCat2'), e3 = document.getElementById('hdQuota');
  if (e1) e1.textContent = catTxt;
  if (e2) e2.textContent = catTxt;
  if (e3) e3.textContent = state.cat === 'D' ? '到区名额' : '本校指标名额';
  document.getElementById('planModal').classList.add('on');
}
function closePlanData(){
  document.getElementById('planModal').classList.remove('on');
}

function openPicker(type, idx){
  state.pick = {type, idx};
  // 记住当前这格已选的学校，用来在列表里定位
  const cur = (type === 'ind')
    ? (state.ind ? state.ind[0] : null)
    : (state.vols[idx] ? state.vols[idx][0] : null);
  state.pickCur = cur;
  document.getElementById('modal').classList.add('on');
  const q = document.getElementById('q');
  q.value = ''; renderPicker('');
  // 把当前学校滚到列表可视区中间
  setTimeout(()=>{
    const el = document.querySelector('#plist .prow.cur');
    const box = document.getElementById('plist');
    if (el && box){
      box.scrollTop = Math.max(0, el.offsetTop - box.clientHeight/2 + el.offsetHeight/2);
    }
    q.focus();
  }, 20);
}
function closePicker(){
  document.getElementById('modal').classList.remove('on');
  document.getElementById('ppanel').style.display = 'none';
  document.getElementById('plist').style.display = 'block';
  state.pick=null;
}
function pickList(mode){
  let list = CUR.slice();
  if (mode === 'ind'){
    list = list.filter(r => r[5]);                       // 有控制线才可报名额分配
    list.sort((a,b)=> b[5]-a[5] || b[2]-a[2]);           // 控制线高的在前
  } else {
    list.sort((a,b)=> b[2]-a[2]);
  }
  return list;
}
function renderPicker(qraw){
  const mode = state.pick ? state.pick.type : 'vol';
  const q = (qraw||'').trim();
  const est = state.est;
  const chosen = new Set(state.vols.map(r=>r[0]));
  if (state.ind) chosen.add(state.ind[0]);
  let list = pickList(mode);
  if (q){
    list = list.filter(r => r[0].includes(q) || String(r[2]).includes(q) || String(r[5]||'').includes(q));
  }
  const box = document.getElementById('plist');
  if (!list.length){ box.innerHTML = '<div class="empty">没找到匹配的学校，换个关键字试试</div>'; return; }
  const cmpSel = (mode === 'cmp') ? (state.cmp || []) : [];
  const cmpBar = (mode === 'cmp')
    ? `<div style="position:sticky;top:0;z-index:2;background:#fff;padding:6px 2px 8px;border-bottom:1px solid var(--line);font-size:11.5px;color:var(--ink2)">
         已选 <b style="color:var(--pri)">${cmpSel.length}</b>/5：${cmpSel.length ? cmpSel.join('、') : '未选择（点学校名加入或移除）'}
         ${cmpSel.length ? '<span onclick="state.cmp=[];renderCmpChips();renderPicker(document.getElementById(\'q\').value||\'\')" style="float:right;color:var(--ink3);cursor:pointer">清空</span>' : ''}
       </div>`
    : '';
  box.innerHTML = cmpBar + list.map(r=>{
    const d = est - r[2];
    const inPlan = chosen.has(r[0]);
    let right;
    if (mode === 'ind'){
      right = `控制线 <b>${r[5]||'—'}</b><span class="s">本校名额 ${r[6]||'—'} 个</span>`;
    } else {
      right = `<b>${r[2]}</b><span class="s">${d>0?'+':''}${d}${r[3]?' · 走读 '+r[3]:''}${r[3]?' · 占比 '+((r[4]||WR_FALLBACK)*100).toFixed(1)+'%'+(r[4]?'':'*'):''}</span>`;
    }
    const inCmp = (mode === 'cmp') && (state.cmp || []).indexOf(r[0]) >= 0;
    const noPlanTag = (mode === 'cmp' || mode === 'base');   // 对比/详情模式不需要志愿标识
    const isCur = state.pickCur && r[0] === state.pickCur;
    const planIdx = (state.vols || []).findIndex(v => v[0] === r[0]);
    const walkOn = planIdx >= 0 && state.walk && state.walk.has(planIdx);
    return `<div class="prow${isCur?' cur':''}" onclick="choose('${r[0].replace(/'/g,"\\'")}')">
      <div class="l"><div class="t">${RANK_TAG(r[1])}${r[0]}${inCmp?' <span class="pill" style="font-size:9.5px;background:var(--safe);color:#fff;font-weight:600">已加入</span>':''}${noPlanTag?'':(isCur?' <span class="pill" style="font-size:9.5px;background:var(--pri);color:#fff">当前</span>':(inPlan?' <span class="pill" style="font-size:9.5px;background:var(--safe);color:#fff;font-weight:600">已选</span>':''))}${(!noPlanTag && planIdx>=0 && walkOn)?' <span class="pill" style="font-size:9.5px;background:#EDF2FF;color:var(--pri);border:1px solid #D6E4FF">走读</span>':''}</div>
      <div class="s">${PROF[r[0]] && PROF[r[0]].y ? PROF[r[0]].y + ' 年建校' : ''}${PROF[r[0]] && PROF[r[0]].d ? ' · ' + dName(PROF[r[0]]) : ''}</div></div>
      <div class="r">${right}</div>
      <span onclick="event.stopPropagation();showProfile('${r[0].replace(/'/g,"\\'")}')"
        style="font-size:10.5px;color:var(--pri);border:1px solid var(--line);border-radius:7px;padding:3px 7px;white-space:nowrap">详情</span></div>`;
  }).join('');
}
function choose(name){
  const r = byName.get(name); if (!r) return;
  const _t = state.pick ? state.pick.type : 'vol';
  if (_t === 'cmp'){ toggleCmp(name); return; }
  if (_t === 'base'){
    const el = document.getElementById('baseName');
    if (el) el.innerHTML = '已选 <b>' + name + '</b> · 详情已弹出';
    closePicker(); showProfile(name); return;
  }
  if (state.pick.type === 'ind'){ state.ind = r; }
  else {
    const i = state.pick.idx;
    state.vols[i] = r;
    // 保持走读勾选位置不变
  }
  closePicker(); render();
}

/* ---------- 学校画像 ---------- */
// 出口评级：按特控率/600分率归一
// 出口评分（0–100）：把各维度归一到 0–1 后取平均，缺项不拉低
//   特控率按 100% 归一；600 分率按 80% 归一（80% 已是顶尖水平）
function dName(p){
  const d = p && p.d;
  if (!d) return '';
  return d === '深汕' ? '深汕特别合作区' : d + '区';
}
function gkScoreOf(name){
  const p = PROF[name]; if (!p) return null;
  const parts = [];
  if (p.tk != null) parts.push(Math.min(1, p.tk / 100));
  if (p.p600 != null) parts.push(Math.min(1, p.p600 / 80));
  if (!parts.length) return null;
  return parts.reduce((a, b) => a + b, 0) / parts.length * 100;
}
// 数据口径：0=无 1=仅600分率 2=仅特控率 3=两项都有（只有同口径才能互比）
function gkCov(name){
  const p = PROF[name]; if (!p) return 0;
  return (p.tk != null ? 2 : 0) + (p.p600 != null ? 1 : 0);
}
function gkLevel(p){
  const parts = [];
  if (p.tk != null) parts.push(Math.min(1, p.tk / 100));
  if (p.p600 != null) parts.push(Math.min(1, p.p600 / 80));
  if (!parts.length) return '<span class="meta">无公开数据</span>';
  const v = parts.reduce((a, b) => a + b, 0) / parts.length * 100;
  const tag = parts.length === 1 ? '<span class="meta">（单项口径）</span>' : '';
  if (v >= 78) return '<b style="color:#D92D36">第一梯队</b>' + tag;
  if (v >= 62) return '<b style="color:#B45309">第二梯队</b>' + tag;
  if (v >= 45) return '第三梯队' + tag;
  if (v >= 25) return '第四梯队' + tag;
  return '<span style="color:var(--ink3)">第五梯队</span>' + tag;
}
function dormLabel(p){
  if (p.noDorm || p.beds === 0) return '<span style="color:#B45309">无宿舍 · 全走读</span>';
  if (p.beds == null) return '<span class="meta">待补</span>';
  return p.beds + ' 人间' + (p.dormNote ? '' : '');
}
// ── 食宿评分：只读事实表 FACTS，不再从描述文本里猜 ──
// 原则：事实缺失（null）给中性分，不当作「差」；描述文本只负责展示。
function dormScore(name){
  const f = FACTS[name] || {};
  if (f.noDorm) return null;
  let s = 0; const parts = [];
  const b = f.beds;
  const r = b == null ? 22 : b <= 4 ? 40 : b === 5 ? 33 : b === 6 ? 27 : b <= 8 ? 18 : 10;
  s += r; parts.push('房型 ' + r);
  const w = f.bath == null ? 13 : f.bath === 3 ? 22 : f.bath === 2 ? 17 : 8;
  s += w; parts.push('卫浴 ' + w);
  let fa = 0;
  fa += f.ac === true ? 9 : 4;
  fa += f.wash === true ? 9 : 4;
  s += fa; parts.push('设施 ' + fa);
  const n = f.new === 2 ? 12 : f.new === 0 ? 2 : 7;
  s += n; parts.push('新旧 ' + n);
  s += f.elev === true ? 8 : 4; parts.push('电梯 ' + (f.elev === true ? 8 : 4));
  return { score: Math.min(100, s), parts };
}
function ctScore(name){
  const f = FACTS[name] || {};
  if (!f.ctN) return null;
  let s = 0; const parts = [];
  let q = f.ctN >= 4 ? 18 : f.ctN === 3 ? 15 : f.ctN === 2 ? 12 : 8;
  let capBonus = 4;
  if (f.cap != null) capBonus = (f.capKind === 'm2' ? f.cap >= 4000 : f.cap >= 3000) ? 12 : (f.cap >= 2000 ? 8 : 5);
  s += Math.min(30, q + capBonus); parts.push('规模 ' + Math.min(30, q + capBonus));
  const a = f.aLevel === true ? 18 : f.aLevel === false ? 10 : 15;
  s += a; parts.push('A级 ' + a);
  const v = f.variety == null ? 16 : f.variety === 3 ? 30 : f.variety === 2 ? 22 : 14;
  s += v; parts.push('菜式 ' + v);
  const m = f.selfRun === true ? 14 : f.selfRun === false ? 9 : 12;
  s += m; parts.push('管理 ' + m);
  let t = 0;
  t += f.night === true ? 4 : 2;
  t += f.smart === true ? 4 : 1;
  s += t; parts.push('特色 ' + t);
  return { score: Math.min(100, s), parts };
}
// 星级按全市分位：前 10% 五星、10-28% 四星半 …… 保证区分度且不受绝对值尺度影响
const DORM_RANK = (function(){
  const arr = DATA.map(r => ({ n: r[0], s: (dormScore(r[0]) || {}).score }))
                  .filter(x => x.s != null).sort((a, b) => b.s - a.s);
  const m = {};
  arr.forEach((x, i) => { const p = i / arr.length;
    m[x.n] = p < 0.10 ? 5 : p < 0.28 ? 4.5 : p < 0.50 ? 4 : p < 0.72 ? 3.5 : p < 0.90 ? 3 : 2.5; });
  return m;
})();
const CT_RANK = (function(){
  const arr = DATA.map(r => ({ n: r[0], s: (ctScore(r[0]) || {}).score }))
                  .filter(x => x.s != null).sort((a, b) => b.s - a.s);
  const m = {};
  arr.forEach((x, i) => { const p = i / arr.length;
    m[x.n] = p < 0.10 ? 5 : p < 0.28 ? 4.5 : p < 0.50 ? 4 : p < 0.72 ? 3.5 : p < 0.90 ? 3 : 2.5; });
  return m;
})();
function starOf(v){
  const full = Math.floor(v), half = v - full >= 0.5;
  return '★★★★★'.slice(0, full) + (half ? '☆' : '') + '☆☆☆☆☆'.slice(0, 5 - full - (half ? 1 : 0));
}
function dormStars(name){
  const r = dormScore(name);
  if (!r) return '—';
  return starOf(DORM_RANK[name] || 3);
}
function dormBreakdown(name){
  const r = dormScore(name);
  return r ? r.score + ' 分（' + r.parts.join('、') + '）' : '';
}
function ctLabel(p, name){
  if (!p.ctN) return '<span class="meta">待补</span>';
  const f = (typeof FACTS === 'object' && name) ? (FACTS[name] || {}) : {};
  const A = f.aLevel === true || p.ctA;
  return p.ctN + ' 个食堂' + (A ? ' · A 级' : (f.aLevel === false ? ' · 非 A 级' : ''));
}
function ctStars(name){
  const r = ctScore(name);
  if (!r) return '<span class="meta">待补</span>';
  return starOf(CT_RANK[name] || 3);
}
function ctBreakdown(name){
  const r = ctScore(name);
  return r ? r.score + ' 分（' + r.parts.join('、') + '）' : '';
}


// 同类对比：同一分档内的学校横向比较出口/住宿/食堂
function bandCompare(name){
  // 以「本校在全部学校按线排序中的位置」为中心，取前后各 4 所（共 9 所）。
  // 原来按分数段取，本校处在段首/段尾时后面就断了；改成固定窗口保证两侧都有内容。
  const all = CUR.filter(x => (x[2] || 0) > 0).slice().sort((a, b) => b[2] - a[2]);
  const idx = all.findIndex(x => x[0] === name);
  const WIN = 4, TOTAL = WIN * 2 + 1;
  if (idx < 0) return '<div class="prow2"><span class="meta">暂无同档学校</span></div>';
  const start = Math.max(0, Math.min(idx - WIN, all.length - TOTAL));
  const band = all.slice(start, start + TOTAL);
  const rows = band.map(x => {
    const p = PROF[x[0]] || {};
    const on = x[0] === name;
    const gk = gkScoreOf(x[0]);
    return `<tr style="${on ? 'background:#FFF9E8;font-weight:600' : ''}">
      <td>${on ? '▶ ' : ''}${x[0]}</td>
      <td>${x[2]}</td>
      <td>${x[24] || '—'}</td>
      <td>${x[23] || '—'}</td>
      <td>${p.tk != null ? p.tk + '%' : '—'}</td>
      <td>${p.p600 != null ? p.p600 + '%' : '—'}</td>
      <td>${(p.noDorm || p.beds === 0) ? '走读' : (p.beds != null ? p.beds + '人间' : '—')}</td>
      <td>${p.ctN ? p.ctN + '个' : '—'}</td>
      <td>${gk != null ? gk.toFixed(0) : '—'}</td></tr>`;
  }).join('');
  return `<div class="tscroll"><table style="font-size:11.5px">
      <thead><tr><th>学校</th><th>26线</th><th>23线</th><th>23排名</th><th>特控率</th><th>600分率</th><th>宿舍</th><th>食堂</th><th>出口分</th></tr></thead>
      <tbody>${rows}</tbody></table></div>
    <div class="meta" style="margin-top:4px">附近 ${band.length} 所（按 26 年线排序，本校前后各 ${WIN} 所），分数线 ${band[0][2]}–${band[band.length-1][2]} 分。出口分 = 特控率与 600 分率归一后的平均（0–100）。<br>
      <b>「23排名」= 2023 年 AC 录取排名</b>。特控率 / 600 分率 是 2026 年高考成绩，对应的正是 <b>2023 年入学</b>那批学生——
      把入口排名和出口成绩放在一起看，才能判断这所学校是「加工能力强」还是「当年生源本来就强」。</div>`;
}
function showProfile(name, targetId){
  // 详情页：隐藏搜索框与退出，只在最左侧保留「返回学校列表」
  const bb = document.getElementById('backBtn'); if (bb) bb.style.display = '';
  const q = document.getElementById('q'); if (q) q.style.display = 'none';
  const ex = document.getElementById('exitBtn'); if (ex) ex.style.display = '';   // 详情视图里保留「返回」
  const r = byName.get(name); if (!r) return;
  const p = PROF[name] || {};
  const hist = p.hist || {}, rk = p.rank || {};
  const yrs = [2022, 2023, 2024, 2025, 2026];
  const mapUrl = 'https://uri.amap.com/search?keyword=' +
    encodeURIComponent(name + ' 深圳') + '&city=深圳';
  const rowLine = yrs.map(y=>{
    const v = hist[String(y)];
    return `<div class="prow2"><span class="c3">${y} 年</span>
      <span>${v ? '<b>'+v+'</b> 分 · 全市第 '+((rk[String(y)])||'—')+' 位' : '—'}</span></div>`;
  }).join('');
  const cell = (k,v)=>`<div class="pcell"><div class="k">${k}</div><div class="v">${v||'待补'}</div></div>`;
  let box;
  if (targetId){
    box = document.getElementById(targetId);
    if (!box) return;
    box.style.display = 'block';
  } else {
    document.getElementById('plist').style.display = 'none';
    box = document.getElementById('ppanel');
    box.style.display = 'block';
  }
  box.innerHTML = `
    <h3>${RANK_TAG(r[1])}${name}</h3>
    <div class="sub2">${p.d ? dName(p) + (p.perm ? '<b style="color:#B45309">（借址）*</b>' : '') + ' · ' : ''}公办${p.y ? ' · ' + p.y + ' 年建校' : ''}${p.scale ? ' · ' + p.scale : ''}</div>
    ${p.perm ? '<div class="meta" style="margin-top:4px;color:#B45309">* 现借址办学，永久校区：' + p.perm + '</div>' : ''}
    <div class="pgrid">
      ${cell('2026 AC 住宿线', r[2] + ' 分')}
      ${cell('2026 AC 走读线', r[3] || '无走读')}
      ${cell('招生计划合计', (r[19] + r[20]) + ' 人')}
      ${cell('AC 类招生', r[19] + ' 人<div class="meta">住宿 ' + (r[19]-r[21]) + ' · 走读 ' + r[21] + '</div>')}
      ${cell('D 类招生', r[20] + ' 人<div class="meta">住宿 ' + (r[20]-r[22]) + ' · 走读 ' + r[22] + '</div>')}
      ${cell('学费', '公办免费')}
      ${cell('本校名额（AC）', r[6] + ' 个')}
      ${cell('宝安区名额（D）', r[7] + ' 个')}
      ${cell('AC 走读占比', r[4] ? (r[4]*100).toFixed(1) + '%' : '待补')}
      ${cell('D 走读占比', r[16] ? (r[16]*100).toFixed(1) + '%' : '待补')}
      ${cell('五年线波动 σ', '±' + r[12] + ' 分')}
    </div>
    <a class="pbtn" href="${mapUrl}" target="_blank" rel="noopener">🗺 在高德地图中查看位置</a>
    <div class="psec">近五年录取线与全市排位（AC 类，2022–2026 已折算 630）</div>
    ${rowLine}
    <div class="psec">高考出口（2025–2026 届，公开口径）</div>
    <div class="pgrid">
      ${cell('特控率（一本率）', p.tk != null ? '<b style="color:var(--pri)">' + p.tk + '%</b>' : '未公开')}
      ${cell('600 分率', p.p600 != null ? '<b>' + p.p600 + '%</b>' : '未公开')}
      ${cell('600 分以上人数', p.n600 != null ? p.n600 + ' 人' : '未公开')}
      ${cell('出口评级', gkLevel(p))}
      ${cell('2023 录取排名', (function(){ const rr = byName.get(name); return rr && rr[23] ? rr[23] : '—'; })())}
    </div>
    <div class="meta" style="margin-top:6px;line-height:1.6">
      口径：<b>600 分率 = 600 分以上普通类人数 ÷ 普通类应届毕业人数</b>（纯文化，不含艺体、国际课程）。
      深圳公办高中不统一发布高考喜报，以上均为学校喜报 / 家委会统计的网传口径，各校之间可能存在统计范围差异。
      标注「纯文化」的学校只统计文化类考生。带 <b>*</b> 的数值为推算值，非校方公布。
    </div>
    <div class="prow2"><span style="line-height:1.6;color:var(--ink2)">${p.gk || p.mnote || '待补'}</span></div>
    <div class="psec">同类对比 · 同一分数段</div>
    ${bandCompare(name)}
    ${(p.cls || p.mgmt) ? `<div class="psec">班型与管理</div>
    <div class="prow2"><span class="c3">班型 / 分班</span><span style="text-align:right;max-width:72%;line-height:1.5">${p.cls || '待补'}</span></div>
    <div class="prow2"><span class="c3">管理风格</span><span style="text-align:right;max-width:72%;line-height:1.5">${p.mgmt || '待补'}</span></div>` : ''}
    ${p.metro ? `<div class="prow2"><span class="c3">最近站点</span><span style="text-align:right;max-width:72%;line-height:1.5">${p.metro}</span></div>` : ''}
    <div class="psec">住宿与食堂</div>
    <div class="pgrid">
      ${cell('宿舍', dormLabel(p))}
      ${cell('食堂', ctLabel(p, name))}
      ${cell('住宿条件', dormStars(name) + '<div class="meta" style="font-size:11px;line-height:1.4">' + dormBreakdown(name) + '</div>')}
      ${cell('食堂条件', ctStars(name) + '<div class="meta" style="font-size:11px;line-height:1.4">' + ctBreakdown(name) + '</div>')}
    </div>
    <div class="psec">校园</div>
    <div class="prow2"><span class="c3">地址</span><span style="text-align:right;max-width:72%">${p.addr || '待补'}</span></div>
    <div class="prow2"><span class="c3">宿舍</span><span style="text-align:right;max-width:72%;line-height:1.5">${p.dorm || '待补'}</span></div>
    <div class="prow2"><span class="c3">食堂</span><span style="text-align:right;max-width:72%;line-height:1.5">${p.canteen || '待补'}</span></div>
    <div class="note" style="margin-top:14px">地址、所属区、建校年、宿舍、食堂来自 pszhongkao.com 各区页面与学校招生问答（2026-10 / 11 更新）；高考出口（特控率 / 600 分率）来自学校喜报、家委统计与媒体汇总，2025–2026 届口径，<b>教育局不统一公布，属自媒体口径</b>；部分学校只公布单项，出口分按可用维度归一计算。建校年取该校区首次招生年份；录取线与排位为本项目数据计算。地图按钮按校名调起高德搜索，不是精确坐标。</div>`;
  // 每次打开详情都回到顶部：页面级滚动 + 详情容器自身滚动
  try {
    window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
    const se = document.scrollingElement || document.documentElement;
    if (se) se.scrollTop = 0;
    box.scrollTop = 0;
    const host = box.parentElement;
    if (host) host.scrollTop = 0;
  } catch (e) { window.scrollTo(0, 0); }
}
function backToPicker(){
  const bb = document.getElementById('backBtn'); if (bb) bb.style.display = 'none';
  const q = document.getElementById('q'); if (q) q.style.display = '';
  const ex = document.getElementById('exitBtn'); if (ex) ex.style.display = '';
  document.getElementById('ppanel').style.display = 'none';
  document.getElementById('plist').style.display = 'block';
}
function openProfile(name){
  if (!state.pick) state.pick = {type:'vol', idx:0};
  document.getElementById('modal').classList.add('on');
  setTimeout(()=>showProfile(name), 0);
}
function openIndPicker(){ openPicker('ind',0); }

/* ---------- 指标生模型 ---------- */
// 指标生判定（分段需求模型，不编概率）
// 谁会和你在同一所学校上抢指标？只有分数落在【控制线, 统招线）之间的人：
//   · 低于控制线 → 报了也无效
//   · 高于统招线 → 统招就能进，通常不会报它
// 这一段在本校有多少人，用位次法严格算；这些人会在该分段的全部学校里分散选择，
// 所以单校平均竞争者 ≈ 段内人数 ÷ 该分段的学校数。
// 用 suggestScore 反查「某条统招线对应的校内名次」
// 直接对 suggestScore 做二分，保证与「名次→分数」完全同源，不会有 ±3 名的舍入错位
function lineRank(line){
  const size = state.size || 900;
  let lo = 1, hi = size;
  while (lo < hi){
    const mid = (lo + hi) >> 1;
    if (suggestScore(mid, size) <= line) hi = mid; else lo = mid + 1;
  }
  return lo;
}
function indBand(r){
  const size = state.size || 900;
  const frac = state.cat === 'D' ? Math.min(1, (r[7] || 0) / 30) : 1;
  const ctrl = r[5], line = r[2];
  const rLine = lineRank(line);
  const rCtrl = Math.max(rLine, lineRank(ctrl));
  const bandN = Math.max(0, Math.round((rCtrl - rLine) * frac));       // 段内校内人数
  const nSch = Math.max(1, CUR.filter(x => x[2] >= ctrl && x[2] < line).length);
  const demand = Math.round(bandN / nSch);                              // 单校平均竞争者
  return {ctrl, line, q: (state.cat === 'D' ? (r[7] || 0) : (r[6] || 0)),
          rLine, rCtrl, bandN, nSch, demand};
}
function indStatus(r){
  if (!r || !r[5]) return null;
  const b = indBand(r);
  const rank = state.rank, okLine = state.est >= b.ctrl;
  const status = !okLine ? 'fail' : (rank < b.rLine ? 'secure' : 'compete');
  const ahead = Math.max(0, rank - b.rLine);
  return Object.assign({rank, okLine, status, ahead,
                        needGive: Math.max(0, ahead - b.q)}, b);
}
// 指标生判定短标签（用于卡片徽标 / 备选按钮）
function indStatLabel(r, compact){
  const st = indStatus(r);
  if (!st) return '—';
  if (st.status === 'fail') return compact ? '未达线' : '拿不到（未达控制线）';
  const sRank = r[1] || 999;
  const qCap = sRank <= 20 ? Math.round(st.q * 1.2) : (sRank <= 50 ? st.q * 2 : st.q * 3);
  if (st.rank > qCap)
    return compact ? `需进前${qCap}名` : `名额不足：名额 ${st.q} 个，需校排前 ${qCap} 名（你在第 ${st.rank} 名）`;
  return compact ? `名额内(${st.q}个)` : `在名额可覆盖范围内（名额 ${st.q} 个 / 你在第 ${st.rank} 名）`;
}
function indHitRate(r){      // 兼容旧调用：名额内视为 1，名额外视为 0
  const st = indStatus(r);
  if (!st) return null;
  return st.status === 'in' ? 1 : 0;
}

/* ---------- 概率 ---------- */
function pStay(l){ return N((state.est-l)/(state.sigma||9)); }
function pWalk(w){ return w? N((state.est-w)/(state.sigma||9)) : 0; }
function wrOf(i){ const v=state.vols[i]; return (v && v[4]) || WR_FALLBACK; }
function kappaOf(i){ return K * Math.min(1, wrOf(i)/WR_BASE); }
function pEff(i){
  const v=state.vols[i]; const a=pStay(v[2]);
  if (!state.walk.has(i) || !v[3]) return a;
  return 1-(1-a)*(1-pWalk(v[3])*kappaOf(i));
}

// 2027 竞争度下修：位次压力 = 考生增幅 ÷ 学位增幅；默认 1.123 时下修 3 分
function compShift(){
  if (state.shiftOn === false) return 0;      // 用户可关掉下修
  const g = id => { const el = document.getElementById(id); return el ? (+el.value || 0) : 0; };
  const n27 = g('n27') || 193000, n26 = g('n26') || 153000, addAll = g('addAll');
  const kR = (n27 / n26) / ((BASE26 + addAll) / BASE26);
  return Math.max(0, Math.round(3 * (kR - 1) / 0.123));
}
function toggleShift(on){ state.shiftOn = !!on; render(); }
function recompute(){
  const rank=+document.getElementById('rank').value||1;
  const size=+document.getElementById('size').value||900;
  const sigma=+document.getElementById('sigma').value||9;
  const estRaw=+document.getElementById('est').value||600;
  const shift = compShift();      // 恒定按 2027 竞争度下修
  const est = estRaw - shift;
  state.estRaw=estRaw; state.est=est;
  state.sigma=sigma; state.rank=rank; state.size=size;
  const p = rank/size;
  const tier = tierOf(p);
  if (state.sigmaAuto !== false){
    const auto = tierSigma(tier);
    if (auto !== sigma){
      state.sigma = auto;
      const el = document.getElementById('sigma');
      if (el) el.value = auto;
    }
  }
  const sigmaUse = state.sigma || sigma;
  document.getElementById('bigEst').innerHTML = estRaw+'<span class="u">/630</span>';
  document.getElementById('range').textContent =
    Math.round(estRaw - sigmaUse) + ' – ' + Math.round(estRaw + sigmaUse);
  document.getElementById('pIn').textContent = (p*100).toFixed(2)+'%';
  document.getElementById('pCity').textContent = '前 '+(cityPct(p)*100).toFixed(1)+'%';
  const kEl = document.getElementById('kNote');
  if (kEl) kEl.textContent = '（按本校竞争力 ×' + (state.kSchool||1.05) + ' 折算）';
  const sug = suggestScore(rank,size);
  const el = document.getElementById('suggest');
  if (el){                                  // 该展示已移除，保留兼容
    el.textContent = sug+' 分';
    el.style.color = Math.abs(sug-est)>=6 ? '#B45309' : '';
  }
  // 竞争力的分数效果：同等校排名，比海湾中学上修 / 下修多少分
  (function kAdj(){
    const el = document.getElementById('kAdjTip');
    if (!el) return;
    const sch = state.school || '海湾中学';
    const k = state.kSchool || 1.05;
    if (sch === '海湾中学' || Math.abs(k - 1.05) < 1e-6){ el.innerHTML = ''; return; }
    // 基准必须按「校内百分位」对齐：各校年级人数不同，同一个绝对名次
    // 对应的百分位并不相同（宝安 800 人的第 100 名 = 12.5%，海湾 900 人的第 100 名 = 11.1%）。
    // 直接用同一个 rank 比，会把人数差异混进「竞争力」里，出现强校反而显示「下修」。
    const pPct = rank / size;
    // 基准必须完全切到「海湾语境」：中后段加成 / 档位校准 / 竞争力都依赖 state.school，
    // 只换 k 不换 school 会把本校的加成混进基准，导致强校反而显示「下修」
    const _s0 = state.school, _k0 = state.kSchool;
    state.school = '海湾中学'; state.kSchool = 1.05;
    const base = suggestScore(Math.max(1, Math.round(pPct * 900)), 900);
    state.school = _s0; state.kSchool = _k0;
    const cur  = suggestScore(rank, size);
    const d = cur - base;
    if (Math.abs(d) < 1){ el.innerHTML = ''; return; }
    el.innerHTML = `<b style="color:${d > 0 ? 'var(--safe)' : '#B45309'}">`
      + `同一校内百分位（${(pPct*100).toFixed(1)}%，即第 ${rank}/${size} 名）下，${d > 0 ? '上修' : '下修'} ${Math.abs(d)} 分</b>`
      + `<span style="color:var(--ink3)">（本校竞争力 ${k}×）</span>`;
  })();

  renderMethodNote();

  const tp = document.getElementById('tierPill');
  // 只显示真实生效的约束 + 当前方案的实际分差，不再写死区间
  const gaps = [];
  for (let i=1;i<state.vols.length;i++) gaps.push(state.vols[i-1][2]-state.vols[i][2]);
  const gmin = gaps.length ? Math.min(...gaps) : 0;
  const gmax = gaps.length ? Math.max(...gaps) : 0;
  // 只留档位本身；细节（分档依据、限位、分差）在 ⑦ 本档详解里
  tp.textContent = tier + ' 档 · ' + TIERS[tier].range;
}

/* ---------- 情景模拟：给定分数，按平行志愿规则找落点 ---------- */
// 某志愿的「实际可比分数线」：勾了走读且该校有走读线时，按走读线算（住宿满才检索走读，走读线更低）
function effLineOf(i){
  const v = state.vols[i];
  if (!v) return 99999;
  const on = state.walk && state.walk.has(i);
  return (on && v[3] && v[3] < v[2]) ? v[3] : v[2];
}
function landingAt(score){
  // 只做平行志愿（第一批）的落点检索；指标生不在这里模拟
  let idx = -1;
  for (let i = 0; i < state.vols.length; i++){
    if (score >= effLineOf(i)) { idx = i; break; }
  }
  return {idx,
          school: idx >= 0 ? state.vols[idx] : null,
          line: idx >= 0 ? effLineOf(idx) : null,
          walk: idx >= 0 ? (state.walk && state.walk.has(idx) && state.vols[idx][3] &&
                            state.vols[idx][3] < state.vols[idx][2]) : false};
}

function runSim(){
  const s = +document.getElementById('simScore').value || 0;
  const L = landingAt(s);
  const est = state.est;
  let html = `假如考到 <b>${s}</b> 分（比预估${s>=est?'高':'低'} ${Math.abs(s-est)} 分）：<br>`;
  html += L.school
    ? `· 平行志愿：<b>录到第 ${L.idx+1} 志愿 · ${L.school[0]}</b>（${L.walk ? '走读线' : '该校线'} ${L.line}${L.walk ? `，住宿线 ${L.school[2]}` : ''}）`
    : `· 平行志愿：<b style="color:#D92D36">全部落空 —— 滑档</b>，只能等后续批次或补录`;
  document.getElementById('simOut').innerHTML = html;

  // 逐志愿列出：以模拟分为基准，标出每个志愿还差多少 / 多多少
  const tb = document.getElementById('simTb'); tb.innerHTML = '';
  const landedIdx = L.school ? L.idx : -1;
  const rows = state.vols.map((v, i) => {
    const on = state.walk.has(i) && v[3];
    const ln = on ? v[3] : v[2];
    const df = s - ln;
    const col = df < 0 ? '#D92D36' : 'var(--safe)';
    const txt = df < 0 ? `差 ${-df} 分` : (df === 0 ? '正好压线' : `多 ${df} 分`);
    let outcome;
    if (df < 0) outcome = '<span class="meta">未达线</span>';
    else if (i === landedIdx) outcome = '<b style="color:var(--safe)">录取</b>';
    else outcome = '<span class="meta">已达线 · 前面已录</span>';
    return `<tr style="${i === landedIdx ? 'background:#F3FBF6' : ''}">
      <td>${i + 1}</td>
      <td>${v[0]}</td>
      <td>${ln}${on ? ' <span class="meta">走读</span>' : ''}</td>
      <td style="color:${col};font-weight:700">${txt}</td>
      <td>${outcome}</td></tr>`;
  }).join('');
  tb.innerHTML = rows;
}

/* ---------- 2027 供需冲击 ---------- */
function supplyModel(){
  const n27 = +document.getElementById('n27').value || 193000;
  const n26 = +document.getElementById('n26').value || 153000;
  const addAll = +document.getElementById('addAll').value || 0;
  const addTop = +document.getElementById('addTop').value || 0;
  const size = +document.getElementById('size').value || 900;
  // 学位：前 30 所均摊 addTop，其余均摊 (addAll-addTop)
  const n = DATA.length, k = 30;
  // 用「AC 计划 + D 计划」的真实总计划做基数（DATA 已完整覆盖 100 校，合计即 80,333）
  const planOf = r => (r[19] || 0) + (r[20] || 0);
  let raw = 0;
  DATA.forEach(r=> raw += planOf(r));
  const scale = raw ? BASE26 / raw : 1;
  let planTop = 0, planRest = 0;
  DATA.forEach((r,i)=> (i<k ? planTop += planOf(r) : planRest += planOf(r)));
  planTop *= scale; planRest *= scale;
  const gTop = planTop ? addTop / planTop : 0;
  const gRest = planRest ? Math.max(0, addAll - addTop) / planRest : 0;
  let acc26 = 0, acc27 = 0;
  const cum26 = [], cum27 = [];
  DATA.forEach((r,i)=>{
    const p = planOf(r) * scale;
    acc26 += p; acc27 += p * (1 + (i < k ? gTop : gRest));
    cum26.push(acc26); cum27.push(acc27);
  });
  return {n27, n26, addAll, addTop, size, gTop, gRest, cum26, cum27,
          planTop, planRest, tot26: acc26, tot27: acc27};
}

// —— 按分数定位（与志愿检索同口径，避免「校排 → 百分位」与「校排 → 分数」互相打架）——
function rankAtScore(sc){          // 该分数对应的 2026 全市累计位次
  let acc = 0;
  for (const r of DATA){ if (r[2] >= sc) acc += (r[19]||0) + (r[20]||0); else break; }
  return acc;
}
function schoolAtScore(sc){        // 该分数能上的最高一所
  for (const r of DATA) if (r[2] <= sc) return r;
  return null;
}
function landingByRank(cum, rk){
  for (let i=0;i<cum.length;i++) if (cum[i] >= rk) return {i, sch: DATA[i]};
  return {i: -1, sch: null};
}

function setN27(v){ document.getElementById('n27').value = v; render(); }
function applyShift(){
  // 已默认按 2027 下修，这里改成「落到 2026 口径」：先关掉自动下修，再手动减分，避免重复扣
  const S = supplyModel();
  const a = Math.round((state.rank||1)*S.n26/S.size), b = Math.round((state.rank||1)*S.n27/S.size);
  const x = landingByRank(S.cum26, a), y = landingByRank(S.cum27, b);
  const d = (x.sch && y.sch) ? Math.max(1, x.sch[2] - y.sch[2]) : 3;
  const el = document.getElementById('est');
  el.value = Math.max(300, (+el.value) - d);
  state.est = +el.value;
  render();
}

function renderSupply(){
  const box = document.getElementById('supBox');
  if (!box) return;
  const S = supplyModel();
  const p27 = document.getElementById('plan27');
  if (p27) p27.textContent = Math.round(S.tot26 + S.addAll).toLocaleString();
  const rank = state.rank || 1;
  // 考生占比不变假设：海湾考生固定，全市变大 → 同校排的全市位次等比放大
  const rk26 = Math.round(rank * S.n26 / S.size);
  const rk27 = Math.round(rank * S.n27 / S.size);
  const L26 = landingByRank(S.cum26, rk26);
  const L27 = landingByRank(S.cum27, rk27);
  const rate26 = S.tot26 / S.n26 * 100;
  const rate27 = S.tot27 / S.n27 * 100;
  const top26 = S.cum26[29] / S.n26 * 100, top27 = S.cum27[29] / S.n27 * 100;
  const dy = L26.sch && L27.sch ? (L26.sch[2] - L27.sch[2]) : 0;
  const drop = L27.i - L26.i;
  const growthCand = (S.n27 / S.n26 - 1) * 100;
  const growthTop = S.gTop * 100;
  // 分档影响：按实际算，不写死
  function impact(rk){
    // 校排 → 海湾分数 → 全市位次/落点（分数与位次两条线必须同源，否则高分段对不上）
    const sc = suggestScore(rk, S.size);
    // 位次压力 = 考生增幅 ÷ 学位增幅；默认 1.123 时等效掉 3 分，压力越大掉得越多
    const kR = (S.n27/S.n26) / (S.tot27/S.tot26);
    const sc27 = sc - Math.max(0, Math.round(3 * (kR - 1) / 0.123));
    const x = {i: DATA.indexOf(schoolAtScore(sc)),   sch: schoolAtScore(sc)};
    const y = {i: DATA.indexOf(schoolAtScore(sc27)), sch: schoolAtScore(sc27)};
    const a = rankAtScore(sc), b = rankAtScore(sc27);
    return {rk, sc, sc27, a, b, x, y, drop: (x.sch && y.sch) ? y.i - x.i : 0,
            dy: (x.sch && y.sch) ? (x.sch[2]-y.sch[2]) : 0,
            tier: tierOf(rk/S.size)};
  }
  const iAp = impact(Math.max(2, Math.round(S.size*0.03)));
  const iA  = impact(Math.max(6, Math.round(S.size*0.13)));
  const word = o => o.drop > 0
    ? `掉 ${o.drop} 所（约 ${o.dy} 分）`
    : o.drop === 0 ? '基本持平' : `反升 ${Math.abs(o.drop)} 所`;
  box.innerHTML = `
    <div class="pgrid" style="grid-template-columns:repeat(auto-fit,minmax(120px,1fr))">
      <div class="pcell"><div class="k">公办普高录取率</div><div class="v">${rate26.toFixed(1)}% → <b style="color:${rate27<rate26?'#D92D36':'#0E9F6E'}">${rate27.toFixed(1)}%</b></div></div>
      <div class="pcell"><div class="k">前 30 所录取率</div><div class="v">${top26.toFixed(1)}% → <b style="color:${top27<top26?'#D92D36':'#0E9F6E'}">${top27.toFixed(1)}%</b></div></div>
      <div class="pcell"><div class="k">考生增幅</div><div class="v">+${growthCand.toFixed(1)}%</div></div>
      <div class="pcell"><div class="k">前 30 学位增幅</div><div class="v">+${growthTop.toFixed(1)}%</div></div>
      <div class="pcell"><div class="k">你的全市位次</div><div class="v">${rk26} → <b style="color:#D92D36">${rk27}</b></div></div>
      <div class="pcell"><div class="k">位次法落点</div><div class="v">${L26.sch?L26.sch[0]:'—'} → <b style="color:#D92D36">${L27.sch?L27.sch[0]:'滑档'}</b></div></div>
    </div>
    <div class="sim">
      <b>净影响</b>：同校排名在下年对应第 <b>${rk27}</b> 名（2026 年为 ${rk26} 名），
      按 2027 学位供给落在 <b>${L27.sch?L27.sch[0]:'滑档'}</b>，比 2026 口径 <b>${drop>0?'低 '+drop+' 所 / 约 '+dy+' 分':drop===0?'持平':'高 '+Math.abs(drop)+' 所'}</b>。<br>
      <span style="font-size:12px;color:#5B7AD0">考生 +${growthCand.toFixed(1)}%，前 30 学位 +${growthTop.toFixed(1)}%，净位次压力 <b>×${((S.n27/S.n26)/(S.tot27/S.tot26)).toFixed(3)}</b>。学位增速只要跟不上考生增速，同校排就会往下沉；差的倍数越大，沉得越多。</span>
    </div>
    <div class="tscroll" style="margin-top:12px"><table><thead><tr>
      <th>校排名</th><th>档位</th><th>折算分数</th><th>2027 等效分<div class="meta" style="font-weight:400">竞争上移后</div></th>
      <th>2026 落点</th><th>2027 落点</th><th>变化</th></tr></thead><tbody>
      ${(()=>{const rk0=Math.max(1, state.rank||1), kk=(state.kSchool||1.05);
        const d=Math.max(4, Math.round(rk0*0.3));
        const mine=[Math.max(1,rk0-d), rk0, Math.min(S.size, rk0+d)];
        const bnd=[0.05, 0.25, 0.50].map(f=>Math.round(S.size*f*kk));
        return mine.concat(bnd).filter(v=>v>=1 && v<=S.size);})()
        .filter((v,i,a)=>a.indexOf(v)===i && v<=S.size).sort((p,q)=>p-q).map(rk=>{
        const o = impact(rk);
        const isMe = rk === Math.max(1, state.rank||1);
        return `<tr${isMe?' style="background:#EAF0FF"':''}>
          <td style="font-weight:700">${rk}${isMe?' <span class="pill" style="font-size:9px;background:var(--pri);color:#fff">你</span>':''}</td>
          <td><span class="pill ${o.tier==='A+'?'rush':o.tier==='A'?'steady':'safe'}" style="font-size:10px">${o.tier}</span></td>
          <td>${o.sc} 分</td><td style="color:var(--ink2)">${o.sc27} 分</td>
          <td>${o.x.sch?o.x.sch[0]:'滑档'}</td>
          <td style="font-weight:600">${o.y.sch?o.y.sch[0]:'滑档'}</td>
          <td style="color:${o.drop>0?'#D92D36':'#0E9F6E'}">${o.drop>0?'↓ '+o.drop+' 所 · '+o.dy+' 分':o.drop===0?'持平':'↑ '+Math.abs(o.drop)+' 所'}</td></tr>`;
      }).join('')}
    </tbody></table></div>
    <div class="meta" style="margin-top:8px;line-height:1.75"><b>口径说明</b>：「落点」= 按该分数<b>能上的最高一所</b>（分数 ≥ 该校线的第一所），代表<b>上限</b>而不是预测——实际录取取决于你把哪些学校填进 12 个志愿、以及志愿顺序。所以这张表用来回答「我这个名次在 2027 大概落在哪个层级」，具体到哪一所请看上方 ④ 12 个平行志愿。<br>「折算分数」= 海湾校排经位次法换算的 2026 口径分数；「2027 等效分」= 同一校排在竞争加剧后相当于今年的多少分（默认 −3 分，随考生数/学位数联动）。</div>
    <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">
      <span class="meta">按 2027 竞争度自动下修后计算（位次压力越大，下修越多）</span>
    </div>
    <div class="note" style="margin-top:10px;background:#FFFDF5;border-left:3px solid #F5C77E;padding:10px 12px;border-radius:8px">
      <b>2027 年新增 / 扩招的学校，目前不在推荐池里。</b><br>
      2027 年招生计划通常要到 <b>2027 年 5 月</b>才随中考报名一起公布，现在没有任何官方名单。已知的变化是：
      <br>· <b>4 所学校永久校区启用</b>（深大附中盐田、深理工附中、曙光中学、创新高级）——2026 年已在借址招生，2027 年搬入新校区后大概率扩招
      <br>· <b>3 所改扩建各 +900 学位</b>（二高、七高、科高），合计 +2700
      <br>· 全市 2027 年新增公办学位约 <b>9900 个</b>（即上方默认值）
      <br><b>怎么处理</b>：新校第一年没有历史分数线，通常线偏低、适合放兜底位。等 2027 年 5 月计划公布后，点 ④ 卡片的「＋ 添加池外学校」手动补进去，填上你估的线即可。
    </div>
    <div class="note" style="margin-top:8px">
      <b>对 A+（前 5%）</b>：按当前参数，校排 ${iAp.rk}（全市 ${iAp.a} → ${iAp.b} 名）落在 ${iAp.y.sch?iAp.y.sch[0]:'—'}，<b>${word(iAp)}</b>。头部学位是绝对数，位次后移几百名仍在四大/八大名额内，所以 A+ 的<b>冲稳段几乎不受影响</b>；要盯的是<b>保底段</b>——中段被抬高后，原本 98% 的兜底会掉档，保底建议再往下压 3–5 分。<br>
      <b>对 A（全市 5–25%）</b>：校排 ${iA.rk}（全市 ${iA.a} → ${iA.b} 名）落在 ${iA.y.sch?iA.y.sch[0]:'—'}，<b>${word(iA)}</b>。这一段每分人数最密，位次放大后直接换成“掉几所”。应对：<b>冲的志愿减 1 个、保底下沉、优先选招生计划有增量的学校</b>（新校区、改扩建校的扩招名额就是你相对别人的优势）。<br>
      <span style="color:#8A6D1F">口径：录取按绝对位次（累计学位数）而非百分比。新增学位若集中在新校/末位，头部和中段的竞争度并不会因此缓解 —— 这正是“总量 +9900”却仍觉得更卷的原因。四个输入都可改成你掌握的实际计划数。</span>
    </div>`;
}

/* ---------- 本档填报详解 ---------- */
const TIER_GUIDE = {
  'A+': {
    feat: '目标校线差只有 2–3 分，学校密到 1 分一所。前 10 所挤在 13 分里——填满等于拿多个位置赌同一件事。',
    sigma: '2.4 分（最稳定）', gap: '2–4 分', mix: '冲 1–2 / 稳 3–5 / 保 3–4 / 兜 1–2',
    indTip: '可冲高：指标校线可比你高 2–5 分（前 20 名学校降分空间只有这么多）。但名额通常只有 4–8 个，校排必须在校内前列才轮得到——超出名额的只能算彩票。',
    walkTip: '勾在前 4 志愿（线最接近预估分的那几所）。末位兜底本来就稳，勾了收益不大。',
    risk: '最大风险是“前 10 名占位过密”，而不是滑档。',
  },
  'A': {
    feat: '可选学校最多的一档，也是指标生“跳一档”红利最大的区间。每分人数最密，一分之差能差出 2–3 所。',
    sigma: '3.7 分', gap: '3–5 分', mix: '冲 2 / 稳 3 / 保 4 / 兜 3',
    indTip: '宜求稳：选一所线比你低 3–10 分的学校，把名额当保险——这一段学校密，冲高的边际收益不如锁定一所稳妥的。',
    walkTip: '勾在 1–4 志愿——这一段走读线普遍比住宿线低 15–21 分，收益最高。',
    risk: '最大风险是“稳保段扎堆”——两所只差 1 分的学校占掉两个位置。',
  },
  'B+': {
    feat: '这一档的核心是“保住公办”，不是冲名校。指标生一旦落空，可能直接掉到民办。',
    sigma: '6.4 分（开始不稳）', gap: '6–10 分', mix: '冲 3 / 稳 3 / 保 3 / 兜 3',
    indTip: '可略冲：线比你高 3–8 分（这一段学校降分空间较大）。名额越多越好，优先名额 ≥3 的。',
    walkTip: '走读价值很高（低 16–22 分），这一段正是卡线区间。4 个位尽量用满。',
    risk: '最大风险是“指标生落空 + 第一批滑档”的双重打击，兜底必须厚。',
  },
  'B': {
    feat: '第一目标是确保普高学籍。可选学校少，录取线年际波动极大（σ_L 15 分），今年的线明年可能完全不一样。',
    sigma: '15 分（极不稳定）', gap: '8–12 分', mix: '冲 3 / 稳 2 / 保 3 / 兜 4',
    indTip: '以求稳为主：选线比你低 3–10 分的学校，确保有学籍。这一段降分空间大（约 15 分），但名额少，仍要看校排。',
    walkTip: '走读增益最大（可到 +38pp）。这一档最容易靠走读捡漏，4 个位一定用满。',
    risk: '最大风险是滑档到民办/中职。若预估分接近公办线（485），务必同步准备第二方案。',
  },
};

function renderTierGuide(){
  const box = document.getElementById('tierGuide');
  if (!box) return;
  const size = state.size || 900, rank = state.rank || 1, S = state.est;
  const kk = state.kSchool || 1.05;
  // 本市最高录取线以下的学校才算「冲」；预估分≥最高线时没有可冲的学校
  const g0 = TIER_GUIDE[tierOf(rank/size)] || TIER_GUIDE['A'];
  const topLine = (CUR[0] || [])[2] || 600;
  const noChase = S >= topLine;
  const mixShow = noChase ? '冲 0 / 稳 2–3 / 保 5–6 / 兜 2–3' : g0.mix;
  const p = rank / size, tier = tierOf(p), g = TIER_GUIDE[tier] || TIER_GUIDE['A'];
  const ind = state.ind;
  const v = state.vols;
  // 结构统计
  const cnt = {'冲':0,'稳':0,'保':0,'兜':0};
  v.forEach(x => cnt[tagOf(S - (x[2] || 0))]++);
  const gaps = [];
  for (let i=1;i<v.length;i++) gaps.push(v[i-1][2]-v[i][2]);
  const gmin = gaps.length?Math.min(...gaps):0, gmax = gaps.length?Math.max(...gaps):0;
  const lastP = v.length ? pEff(v.length-1) : 1;

  // 指标生结论
  let indTxt = '本档无符合条件的指标生学校';
  if (ind){
    const reach = ind[2] - S;
    const rt = reach === 0 ? '与你预估持平' : (reach > 0 ? `比你预估高 ${reach} 分` : `比你预估低 ${-reach} 分`);
    indTxt = `<b>${ind[0]}</b> · 控制线 ${ind[5]} · 名额 ${ind[6]||'—'} · 统招线 ${ind[2]}（${rt}）· ${indStatLabel(ind)}`;
  }
  // 走读结论
  const wl = [...state.walk].map(i => ({n:v[i]?v[i][0]:'', g:Math.round((pEff(i)-pStay(v[i][2]))*100)}));
  const walkTxt = wl.length
    ? wl.map(x=>`${x.n} <b style="color:var(--safe)">低 ${x.d||x.g} 分</b>`).join(' · ')
    : '当前没有勾选';

  document.getElementById('tgTag').textContent = tier + ' 档 · ' + (TIERS[tier]||{}).range;

  box.innerHTML = `
    <div class="psec">① 你的定位</div>
    <div class="pgrid">
      <div class="pcell"><div class="k">校排名 / 年级</div><div class="v">${rank} / ${size}</div></div>
      <div class="pcell"><div class="k">校内百分位</div><div class="v">${(p*100).toFixed(2)}%</div></div>
      <div class="pcell"><div class="k">档位</div><div class="v">${tier}（${(TIERS[tier]||{}).range}）</div></div>
      <div class="pcell"><div class="k">预估分</div><div class="v">${S} 分</div></div>
    </div>

    <div class="psec">② 这一档的特征</div>
    <div class="prow2"><span class="c3" style="min-width:92px">目标校</span><span style="text-align:right;max-width:78%;line-height:1.6">${g.feat}</span></div>
    <div class="prow2"><span class="c3" style="min-width:92px">录取线波动</span><span>σ_L ≈ ${g.sigma}</span></div>
    <div class="prow2"><span class="c3" style="min-width:92px">建议结构</span><span>${mixShow}${noChase
      ? `<div class="meta" style="margin-top:3px;text-align:right;line-height:1.55">全市最高线是 <b>${(CUR[0]||[])[0]}</b>（${topLine} 分），已在你的预估 <b>${S}</b> 之下——没有更高的学校可冲，故从「冲 1–2」改为「稳 2–3 / 保 5–6 / 兜 2–3」</div>`
      : ''}</span></div>
    <div class="prow2"><span class="c3" style="min-width:92px">相邻分差</span><span>${g.gap}</span></div>

    <div class="prow2"><span class="c3" style="min-width:92px">档位边界</span><span>按 ${size} 人 × 竞争力 ${kk} 折算：
      <b>A+</b> ≤ ${Math.round(size*0.05*kk)} 名 ·
      <b>A</b> ≤ ${Math.round(size*0.25*kk)} 名 ·
      <b>B+</b> ≤ ${Math.round(size*0.50*kk)} 名 ·
      <b>B</b> ${Math.round(size*0.50*kk)} 名以后</span></div>

    <div class="psec">③ 指标生怎么填</div>
    <div class="prow2"><span style="line-height:1.7">${indTxt}</span></div>
    <div class="prow2"><span class="c3" style="min-width:92px">策略</span><span style="text-align:right;max-width:78%;line-height:1.6">${g.indTip}</span></div>
    <div class="prow2"><span class="c3" style="min-width:92px">降档保尖子班</span><span style="text-align:right;max-width:78%;line-height:1.6">
      另一种用法：把指标填一所<b>比统招水平低 1 档（约低 5–10 分）</b>的学校，凭高于该校线的分数进去，<b>分班时更容易进重点班</b>——
      宁做鸡头不做凤尾。代价是学校层次降一档；若你更看重班型而非校牌，这是值得考虑的选项。</span></div>

    <div class="psec">④ 走读怎么勾</div>
    <div class="prow2"><span style="line-height:1.7">已勾 ${wl.length} 个：${walkTxt}</span></div>
    <div class="prow2"><span class="c3" style="min-width:92px">策略</span><span style="text-align:right;max-width:78%;line-height:1.6">${g.walkTip}</span></div>

    <div class="psec">⑤ 你当前方案对照</div>
    <div class="pgrid">
      <div class="pcell"><div class="k">冲 / 稳 / 保 / 兜</div><div class="v">${cnt['冲']} / ${cnt['稳']} / ${cnt['保']} / ${cnt['兜']}</div></div>
      <div class="pcell"><div class="k">实际分差</div><div class="v">${gmin}–${gmax} 分</div></div>
      <div class="pcell"><div class="k">末位命中</div><div class="v" style="color:${lastP>=0.97?'var(--safe)':lastP>=0.9?'var(--warn)':'var(--rush)'}">${Math.round(lastP*100)}%</div></div>
      <div class="pcell"><div class="k">志愿数</div><div class="v">${v.length} / 12</div></div>
    </div>
    <div class="note" style="margin-top:6px"><b>本档最大风险：</b>${g.risk}</div>`;
}

// 顶部：距中考天数
function renderDeadline(){
  const el = document.getElementById('deadlineBar');
  if (!el) return;
  const now = new Date();
  const exam = new Date(EXAM_DATE + 'T09:00:00');
  const end = new Date(PLAN_DEADLINE + 'T23:59:59');
  const dExam = Math.ceil((exam - now) / 86400000);
  const dPlan = Math.ceil((end - now) / 86400000);
  const fmt = n => n < 0 ? '已结束' : n + ' 天';
  const urgent = dExam >= 0 && dExam <= 100;
  const bg = urgent ? 'var(--rushbg)' : 'var(--soft)';
  const col = urgent ? 'var(--rush)' : 'var(--pri)';
  el.innerHTML = `<div style="background:${bg};border-radius:10px;padding:8px 12px;display:flex;align-items:center;gap:12px;flex-wrap:wrap">
    <span style="font-weight:700;color:${col};font-size:15px">距中考 ${fmt(dExam)}</span>
    <span class="meta" style="font-size:11px">预计 ${EXAM_DATE} 开考（以官方公布为准）</span>
    <span style="width:1px;height:14px;background:var(--line)"></span>
    <span class="meta" style="font-size:11px">距志愿填报截止 ${fmt(dPlan)}（预计 ${PLAN_DEADLINE}）</span>
  </div>`;
}

// ③ 2026 指标生使用率（名额到区）
function renderLiyong(){
  const box = document.getElementById('liyongBox');
  if (!box || typeof LIYONG === 'undefined') return;
  const dist = ['宝安区','南山区'];
  const pct = (a,b) => b ? Math.round(a/b*100) + '%' : '—';

  const block = q => {
    const rows = [];
    LIYONG.schools.forEach(sc => {
      const r = (sc.rows || []).find(x => x.q === q);
      if (!r) return;
      if (r.ap == null && r.dp == null) return;   // 该区无分配数据
      rows.push({ name: sc.short, qu: sc.qu, ac: r.ap, acU: r.ap == null ? null : (r.au || 0),
                  d: r.dp, dU: r.dp == null ? null : (r.du || 0) });
    });
    if (!rows.length) return '';
    rows.sort((a,b) => {
      const ra = (a.ac == null || !a.ac) ? -1 : a.acU / a.ac;
      const rb = (b.ac == null || !b.ac) ? -1 : b.acU / b.ac;
      return rb - ra;
    });
    const body = rows.map(r => {
      const acR = (r.ac && r.acU != null) ? r.acU / r.ac : null;
      const dR = (r.d && r.dU != null) ? r.dU / r.d : null;
      const full = (acR != null && acR >= 0.999) && (dR == null || dR >= 0.999);
      const col = acR == null ? 'var(--ink3)' : (acR >= 0.999 ? 'var(--safe)' : (acR < 0.8 ? 'var(--rush)' : 'var(--strive)'));
      const status = acR == null ? '—' : (full ? '用满' : (acR < 0.8 ? '剩得多' : '有剩余'));
      return `<tr>
        <td style="white-space:nowrap"><b>${r.name}</b></td>
        <td style="text-align:center">${r.ac == null ? '—' : r.acU + ' / ' + r.ac}</td>
        <td style="text-align:center;color:${col};font-weight:700">${r.ac == null ? '—' : pct(r.acU, r.ac)}</td>
        <td style="text-align:center">${r.d == null ? '—' : r.dU + ' / ' + r.d}</td>
        <td style="text-align:center">${r.d == null ? '—' : pct(r.dU, r.d)}</td>
        <td style="text-align:center;white-space:nowrap;color:${full?'var(--safe)':'var(--ink2)'}">${status}</td>
      </tr>`;
    }).join('');
    return `<div style="margin-top:10px">
      <div class="meta" style="margin-bottom:4px"><b>${q}</b> 的名额分配（按 AC 使用率排序）</div>
      <div class="tscroll"><table style="font-size:12px">
        <thead><tr><th>高中</th><th style="width:78px">AC 录取/名额</th><th style="width:70px">AC 使用率</th><th style="width:78px">D 录取/名额</th><th style="width:70px">D 使用率</th><th style="width:64px">状态</th></tr></thead>
        <tbody>${body}</tbody>
      </table></div>
    </div>`;
  };

  box.innerHTML = dist.map(block).join('') +
    `<div class="note" style="margin-top:10px">
      2026 年全市有 <b>${LIYONG.schools.length}</b> 所高中公布了分区使用率（其余高中未公开），上表只列你所在两个区的数据。<br>
      <b>AC 名额是到校的</b>：分配到自己初中的名额，最终用满还是浪费，取决于本校填这所高中的人数与是否过控制线——这部分<b>官方不公开到校级</b>，只能看到区级合计。<br>
      <b>名额没用完不退回初中</b>，自动转入第一批普通生计划——所以利用率低的学校，第一批名额反而更多。利用率低 + 控制线离正取线远，才是真正的「捡漏」机会。
    </div>`;
}

// 本校视角：预计指标生使用率（估算，非官方）
// 逻辑：某高中分给本校 q 个名额，控制线 L；本校预估达 L 分的人数 N；
//       预计使用 = min(q, N)。达线人数由「位次法锚点 + 本校竞争力」换算。
function renderLiyongLocal(){
  const box = document.getElementById('liyongLocal');
  if (!box) return;
  const rec = (typeof QI_FULL !== 'undefined') ? QI_FULL[(state.school || (document.getElementById('school') || {}).value || '海湾中学')] : null;
  if (!rec || !rec.d){ box.innerHTML = '<div class="meta">本校暂无名额分配数据</div>'; return; }
  const size = +document.getElementById('size').value || 900;
  const rows = [];
  Object.keys(rec.d).forEach(name => {
    const q = rec.d[name] || 0;
    if (!q) return;
    const r = byName.get(name);
    if (!r) return;
    const L = r[5];               // 名额分配录取控制线
    if (!L) return;
    // 本校有多少人达到/超过控制线 L
    // rankForScore(L) = 考到 L 分对应的校排；名次 ≤ 该值的学生都达到控制线
    const rankAtL = rankForScore(L, size);
    const N = Math.max(0, Math.round(rankAtL));
    const used = Math.min(q, N);
    rows.push({ name, line: r[2], ctrl: L, q, N, used, rate: used / q });
  });
  rows.sort((a, b) => b.line - a.line);
  const show = rows.filter(x => x.line >= (state.est - 80) && x.line <= (state.est + 40)).slice(0, 18);

  const body = show.map(x => {
    const col = x.rate >= 0.999 ? 'var(--safe)' : (x.rate < 0.6 ? 'var(--rush)' : 'var(--strive)');
    const tag = x.rate >= 0.999 ? '大概率用满' : (x.rate < 0.6 ? '可能剩' : '临界');
    return `<tr>
      <td style="white-space:nowrap"><b>${x.name}</b></td>
      <td style="text-align:center">${x.ctrl}</td>
      <td style="text-align:center">${x.line}</td>
      <td style="text-align:center">${x.q}</td>
      <td style="text-align:center">${x.N}</td>
      <td style="text-align:center;color:${col};font-weight:700">${x.used}/${x.q}</td>
      <td style="text-align:center;white-space:nowrap;color:${col}">${tag}</td>
    </tr>`;
  }).join('');

  box.innerHTML = `<div class="meta" style="margin-bottom:4px"><b>${state.school}</b> 视角：预估本校可达控制线的人数与名额是否匹配（按分数线由高到低）</div>
    <div class="tscroll"><table style="font-size:12px">
      <thead><tr><th>高中</th><th style="width:64px">控制线</th><th style="width:64px">26 正取线</th><th style="width:52px">名额</th><th style="width:88px">本校达线人数</th><th style="width:70px">预计使用</th><th style="width:86px">判断</th></tr></thead>
      <tbody>${body || '<tr><td colspan="7" style="text-align:center;color:var(--ink3)">当前分数段内无名额分配学校</td></tr>'}</tbody>
    </table></div>
    <div class="note" style="margin-top:8px">
      这张表是<b>估算</b>，不是官方数据：官方只公布「名额分配到校」和考生个人录取结果，<b>不公布某所初中实际录取几个名额</b>。<br>
      估算逻辑：控制线是硬门槛，本校预估达线人数 <b>少于名额</b>时大概率剩；<b>远多于名额</b>时基本用满。达线人数由位次法锚点与本校竞争力换算，误差随本校与海湾中学的差距放大。<br>
      实际还会受「有没有人敢报」影响——达线人数够但没人填，名额照样浪费。所以本表只能看<b>天花板</b>。
    </div>`;
}

// 指标生使用情况：默认收起
function toggleLiyong(){
  const w = document.getElementById('lyWrap');
  const b = document.getElementById('lyBtn');
  if (!w) return;
  const open = w.style.display !== 'none';
  w.style.display = open ? 'none' : 'block';
  b.textContent = open ? '查看 2026 指标生使用情况 ▾' : '收起使用情况 ▴';
  if (!open){ renderLiyong(); renderLiyongLocal(); }
}

// 指标生使用情况弹层：按 2026 排名列出全部学校
const JUNIOR_DIST = { '海湾中学':'宝安','宝安中学':'宝安','宝一外':'宝安','宝中外':'宝安',
                      '南外文华':'南山','南实南海':'南山' };
function openLiyong(){
  const body = document.getElementById('lyBody');
  const curSchool = state.school || (document.getElementById('school') || {}).value || '海湾中学';
  const dShort = JUNIOR_DIST[curSchool] || '';
  const D_FULL = { '大鹏':'大鹏新区', '深汕':'深汕特别合作区' };
  const qDist = D_FULL[dShort] || (dShort ? dShort + '区' : '');
  const rec = (typeof QI_FULL !== 'undefined') ? QI_FULL[curSchool] : null;

  const rows = DATA.filter(r => !isVoc(r[0])).slice().sort((a, b) => (a[1] || 999) - (b[1] || 999));
  let nAlloc = 0, nAct = 0;

  const cellOf = (ap, au, y25) => {
    const extra = y25 ? `<div class="meta" style="font-size:9px;color:var(--ink3)">25年 ${y25}</div>` : '';
    if (ap == null) return '<span style="color:var(--ink3)">—</span>' + extra;
    if (au == null) return `${ap} 个名额<div class="meta" style="font-size:10px;color:var(--ink3)">录取未公开</div>${extra}`;
    const pv = Math.round(au / ap * 100);
    const col = pv >= 100 ? 'var(--safe)' : (pv < 80 ? 'var(--rush)' : 'var(--strive)');
    return `${au} / ${ap}<div class="meta" style="font-size:10px;color:${col};font-weight:600">${pv}%</div>${extra}`;
  };

  const y25ac = (nm) => {
    // ① 25 年全校口径（优先）
    const t = (typeof IND25T !== 'undefined') ? IND25T[nm] : null;
    if (t && t.used != null && t.plan){
      const r = t.used / t.plan * 100;
      const txt = r > 100 ? '100%+' : Math.round(r) + '%';
      return txt + '（全校' + (t.scope === 'ACD' ? '含D' : '') + '）';
    }
    // ② 25 年分区口径
    const d25 = (typeof IND25 !== 'undefined' && IND25[nm]) ? IND25[nm][qDist] : null;
    if (d25 && d25.au != null && d25.ap) return Math.round(d25.au / d25.ap * 100) + '%（本区）';
    if (d25 && d25.tot) return d25.tot.replace('%', '%（本区含D）');
    // ③ 只有全市百分比
    if (t && t.rate != null) return t.rate + '%（全市' + (t.scope === 'ACD' ? '含D' : '') + '）';
    return '';
  };
  const bodyRows = rows.map(r => {
    const nm = r[0];
    const p = PROF[nm] || {};
    const q = (rec && rec.d) ? (rec.d[nm] || 0) : 0;
    const d = (typeof IND26 !== 'undefined' && IND26.data[nm]) ? (IND26.data[nm][qDist] || {}) : {};
    if (d.ap != null) nAlloc++;
    if (d.au != null || d.du != null) nAct++;
    return `<tr>
      <td style="text-align:center;color:var(--ink3)">${r[1] || '—'}</td>
      <td style="white-space:nowrap"><b>${nm}</b></td>
      <td style="text-align:center;white-space:nowrap">${p.d || '—'}</td>
      <td style="text-align:center">${r[5] || '—'}</td>
      <td style="text-align:center"><b>${r[2] || '—'}</b></td>
      <td style="text-align:center">${q || '—'}</td>
      <td style="text-align:center;white-space:nowrap">${cellOf(d.ap, d.au, y25ac(nm))}</td>
      <td style="text-align:center;white-space:nowrap">${cellOf(d.dp, d.du)}</td>
    </tr>`;
  }).join('');

  body.innerHTML = `
    <div class="tscroll"><table style="font-size:12px">
      <thead><tr>
        <th style="width:42px">排名</th><th>学校</th><th style="width:56px">区</th>
        <th style="width:64px">控制线</th><th style="width:64px">26 正取线</th>
        <th style="width:62px">本校名额</th>
        <th style="width:110px">到区 AC 录取/名额</th><th style="width:96px">到区 D 录取/名额</th>
      </tr></thead>
      <tbody>${bodyRows}</tbody>
    </table></div>
    <div class="note" style="margin-top:10px">
      <b>排名</b>=2026 年 AC 类录取线全市排名；<b>控制线</b>=该校名额分配录取控制线；<b>本校名额</b>=分到 ${curSchool} 的 AC 指标数。<br>
      <b>到区名额</b>取官方《2026 名额分配招生计划表》按 ${qDist || '本区'} 各初中加区共享汇总，<b>${nAlloc}</b> 所高中已有名额数据。<br>
      <b>到区录取</b>仅 <b>${nAct}</b> 所高中公开（其余官方未按区公布，只能查考生个人录取结果），显示为「名额 + 录取未公开」。<br>
      百分比 = 实际录取 ÷ 到区名额；100% 用满为绿色，低于 80% 标红。<br><b>「25年 xx%」</b>是上年指标生使用率，<b>优先取全校口径</b>（AC 实际录取 ÷ AC 计划），无全校数据时退回本区口径，再退回全市百分比（媒体整理，仅部分学校公开），用于判断该校指标的「冷热」趋势——上年使用率只有三四成的学校，今年大概率也用不满；标「含D类」的表示原表未拆分 AC/D，为 ACD 合计使用率。
    </div>`;

  const sub = document.getElementById('lySub');
  if (sub) sub.textContent = curSchool + ' · 全部 ' + rows.length + ' 所 · ' + (qDist || '');
  document.getElementById('lyModal').classList.add('on');
}
function closeLiyong(){
  const m = document.getElementById('lyModal');
  if (m) m.classList.remove('on');
}

// ===== 学校概况：单校详情 + 2–5 所对比 =====
if (!state.cmp) state.cmp = [];
function toggleCmp(name){
  const i = state.cmp.indexOf(name);
  if (i >= 0) state.cmp.splice(i, 1);
  else if (state.cmp.length >= 5){ renderCmpChips(); return; }
  else state.cmp.push(name);
  renderCmpChips();
  if (typeof renderCmpInline === 'function') renderCmpInline();
  // 选择页开着时同步刷新「已加入」标记
  const modal = document.getElementById('modal');
  const q = document.getElementById('q');
  if (modal && modal.classList.contains('on') && state.pick && state.pick.type === 'cmp'){
    renderPicker(q ? q.value : '');
  }
}
// ===== 学校概况：下拉选校 + 页内画像 + 页内对比 =====
if (!state.cmp) state.cmp = [];
function renderBaseSelect(){
  const sel = document.getElementById('baseSel');
  if (!sel || sel.dataset.filled === '1') return;
  const list = DATA.filter(r => !isVoc(r[0])).slice().sort((a, b) => (a[1] || 999) - (b[1] || 999));
  sel.innerHTML = '<option value="">— 请选择 —</option>' + list.map(r =>
    `<option value="${r[0]}">第 ${r[1] || '—'} 名 · ${r[0]}</option>`).join('');
  sel.dataset.filled = '1';
}
function onBaseSel(){
  const sel = document.getElementById('baseSel');
  const nm = sel ? sel.value : '';
  const box = document.getElementById('baseInline');
  if (!box) return;
  if (!nm){ box.innerHTML = ''; return; }
  showProfile(nm, 'baseInline');
  box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}
function addCmpFromSel(){
  const sel = document.getElementById('baseSel');
  const nm = sel ? sel.value : '';
  if (!nm) return;
  if (!state.cmp.includes(nm)) toggleCmp(nm);
  if (state.showCmp) renderCmpInline();
}
function toggleCmpTable(){
  state.showCmp = !state.showCmp;
  const b = document.getElementById('cmpBtn');
  if (b) b.textContent = state.showCmp ? '收起对比' : '开始对比';
  renderCmpInline();
}
function clearCmp(){
  state.cmp = [];
  state.showCmp = false;
  const b = document.getElementById('cmpBtn');
  if (b) b.textContent = '开始对比';
  renderCmpChips();
  renderCmpInline();
}
function renderCmpInline(){
  const box = document.getElementById('cmpInline');
  if (!box) return;
  const names = (state.cmp || []).slice(0, 5);
  const tip = document.getElementById('cmpTip');
  if (!state.showCmp || names.length < 2){ box.innerHTML = ''; }
  else box.innerHTML = buildCmpTable(names);
  if (tip) tip.textContent = names.length
    ? `已选 ${names.length} 所${names.length < 2 ? '（至少 2 所才能对比）' : (state.showCmp ? '' : ' · 点「开始对比」展开')}`
    : '已选 0 所 · 选 2–5 所';
}

function renderCmpChips(){
  const box = document.getElementById('cmpChips');
  const tip = document.getElementById('cmpTip');
  if (!box) return;
  box.innerHTML = state.cmp.map(n =>
    `<span style="display:inline-flex;align-items:center;gap:5px;background:#EDF2FF;border:1px solid #D6E4FF;border-radius:14px;padding:3px 9px;font-size:11.5px;color:var(--pri)">
       ${n}<span onclick="toggleCmp('${n.replace(/'/g, "\\'")}')" style="cursor:pointer;font-weight:700;font-size:13px">×</span>
     </span>`).join('');
  if (tip) tip.textContent = state.cmp.length
    ? `已选 ${state.cmp.length} 所${state.cmp.length < 2 ? '（至少 2 所）' : ' · 可生成对比'}` : '已选 0 所 · 选 2–5 所';
}
function buildCmpTable(namesIn){
  const names = namesIn;
  const cell = (fn) => names.map(n => `<td>${fn(n)}</td>`).join('');
  const row = (label, fn, opt) => `<tr><th style="text-align:left;white-space:nowrap;background:#F8FAFD;font-weight:600;color:var(--ink)">${label}</th>${cell(fn)}</tr>`;
  const P = n => PROF[n] || {};
  const F = n => (typeof FACTS === 'object' && FACTS[n]) ? FACTS[n] : {};
  const yn = v => v === true ? '有' : v === false ? '无' : '待补';
  const dscore = n => { try { const r = dormScore(n); return r ? Math.round(r.score) : null; } catch(e){ return null; } };
  const cscore = n => { try { const r = ctScore(n); return r ? Math.round(r.score) : null; } catch(e){ return null; } };

  return `
    <div class="tscroll"><table style="font-size:12px;min-width:${160 + names.length * 190}px">
      <thead><tr>
        <th style="text-align:left;background:#F8FAFD;color:var(--ink)">学校名</th>
        ${names.map(n => `<th style="font-size:12.5px;color:var(--ink);font-weight:700">${n}<div style="font-weight:400;font-size:10px;color:var(--ink3);margin-top:1px">${(P(n).d || '') + (P(n).d ? '区' : '')}</div></th>`).join('')}
      </tr></thead>
      <tbody>
        ${row('2026 住宿线', n => `<b>${byName.get(n) ? byName.get(n)[2] : '—'}</b>`)}
        ${row('2026 走读线', n => { const r = byName.get(n); return r && r[3] ? r[3] : '—'; })}
        ${row('名额分配控制线', n => { const r = byName.get(n); return r && r[5] ? r[5] : '—'; })}
        ${row('5 年排名（22→26）', n => {
          const rk = P(n).rank || {};
          const ys = [2022, 2023, 2024, 2025, 2026];
          const vals = ys.map(y => {
            const v = rk[String(y)] || '—';
            if (y === 2023)
              return `<span style="color:var(--pri);font-weight:700;background:#EEF3FF;border-radius:4px;padding:0 3px">${v}</span>`;
            return `<span style="font-weight:${y === 2026 ? 700 : 400};color:${y === 2026 ? 'var(--ink)' : 'var(--ink2)'}">${v}</span>`;
          });
          return `${vals.join(' <span style="color:var(--ink3)">/</span> ')}<div class="meta" style="font-size:9.5px">2022 → 2026（<span style="color:var(--pri)">2023 加亮</span>）</div>`;
        })}
        ${row('特控率', n => P(n).tk != null ? '<b>' + P(n).tk + '%</b>' : '—')}
        ${row('600 分率', n => P(n).p600 != null ? '<b>' + P(n).p600 + '%</b>' : '—')}
        ${row('2026 招生（AC/D）', n => { const r = byName.get(n); return r ? `${r[9] || '—'} / ${r[20] || '—'}` : '—'; })}
        ${row('本校指标名额', n => { const r = byName.get(n); return r ? (r[6] || '—') : '—'; })}
        ${row('宿舍', n => `<div style="max-width:230px;white-space:normal;line-height:1.55">${P(n).dorm || '待补'}</div>`)}
        ${row('食堂', n => `<div style="max-width:230px;white-space:normal;line-height:1.55">${P(n).canteen || '待补'}</div>`)}
        ${row('建校年份', n => P(n).y || '—')}
        ${row('班型 / 分班', n => `<div style="max-width:200px;white-space:normal;line-height:1.5">${P(n).cls || '待补'}</div>`)}
        ${row('管理风格', n => `<div style="max-width:200px;white-space:normal;line-height:1.5">${P(n).mgmt || '待补'}</div>`)}
        ${row('最近站点', n => `<div style="max-width:200px;white-space:normal;line-height:1.5">${P(n).metro || '待补'}</div>`)}
        ${row('地址', n => `<div style="max-width:200px;white-space:normal;line-height:1.5">${P(n).addr || '—'}</div>`)}
      </tbody>
    </table></div>
    <div class="note" style="margin-top:10px">分数线与排名为 2026 年口径；宿舍/食堂评分为本站多因子评分（满分 100），仅用于横向比较；「本校指标名额」随考生所在初中变化。</div>`;
}
function openCmpTable(){
  renderCmpInline();
  const box = document.getElementById('cmpInline');
  if (box && box.innerHTML) box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}
function closeCmpTable(){
  const m = document.getElementById('cmpModal');
  if (m) m.classList.remove('on');
}

function render(){
  recompute();
  if (typeof renderBaseSelect === 'function'){ renderBaseSelect(); renderCmpChips(); renderCmpInline(); }
  const ft = document.getElementById('finalTip');
  if (ft){
    const rf = readFinal();
    ft.textContent = rf && rf.t
      ? '定稿已保存：' + rf.v.length + ' 个志愿' + (rf.ind ? ' · 指标 ' + rf.ind : '')
        + ' · ' + new Date(rf.t).toLocaleString('zh-CN',{month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'})
      : '未保存定稿';
    ft.style.color = rf ? 'var(--safe)' : 'var(--ink3)';
  }

  renderInd();
  const tb=document.getElementById('tb'); tb.innerHTML='';
  state.vols.forEach((v,i)=>{
    const on = state.walk.has(i);
    // 档位/分数都按「实际生效的线」：勾了走读且该校有走读线 → 按走读线
    const d = state.est - v[2];
    const dw = (on && v[3]) ? state.est - v[3] : null;
    const tag = tagOf(state.est - effLineOf(i)), cls=clsOf(tag);
    const pe = pEff(i);
    const tr=document.createElement('tr');
    tr.innerHTML = `
      <td><span class="no ${cls}">${i+1}</span></td>
      <td><button class="pickbtn" onclick="openPicker('vol',${i})">${v[0]} ▾</button>${isVoc(v[0])?'<span class="pill fb" style="font-size:9px;margin-left:4px">中职</span>':''}${(()=>{
        const ties = CUR.filter(x => x[2] === v[2] && x[0] !== v[0] && !state.vols.some(y=>y[0]===x[0])).map(x=>x[0]);
        return ties.length ? `<span class="pill fb" style="font-size:9px;margin-left:4px" title="与这些学校 2026 年录取线相同，可互换">同分：${ties.slice(0,2).join('/')}</span>` : '';
      })()}
          <div class="meta" style="line-height:1.45;white-space:normal;word-break:break-word"><b>${v[2]}</b> 住宿${v[3]?' / <b>'+v[3]+'</b> 走读':''} · 招生 ${(v[20]||0) === 0
              ? `不限 <b>${v[19]||0}</b> 人<span class="meta">（中职/国际班，不分 AC/D）</span>`
              : `${state.cat === 'D' ? 'D' : 'AC'} 类 <b>${state.cat === 'D' ? (v[20]||0) : (v[19]||0)}</b> 人`}
            <br>走读占比 ${v[3] ? `<b>${(wrOf(i)*100).toFixed(1)}%</b>${v[4]?'':'（估）'}` : '<span style="color:var(--ink3)">无走读</span>'} · <b style="color:var(--ink2)">26年第${v[17]||'—'}</b> · <b style="color:var(--ink2)">25年第${v[18]||'—'}</b></div></td>
      <td style="line-height:1.35">${
        (() => {
          const useW = on && v[3];
          const ln = useW ? v[3] : v[2];
          const df = state.est - ln;
          const col = df < 0 ? 'var(--rush)' : df === 0 ? '#B45309' : 'var(--safe)';
          return `<b>${ln} <span class="meta" style="font-weight:600">${useW ? '走读' : '住宿'}</span></b><div class="meta" style="color:${col};font-weight:600">${df > 0 ? '+' : ''}${df}</div>`;
        })()}</td>
      <td><span class="pill ${cls}">${tag}</span></td>
      <td>${v[3]?`<input class="chk" type="checkbox" ${on?'checked':''} onchange="toggleWalk(${i},this.checked)">
        <div class="meta" style="font-size:9.5px;line-height:1.3;margin-top:2px;color:${on?'var(--safe)':(walkReach(v[0])?'var(--ink3)':'#C2410C')}"
          title="${walkReach(v[0])?'可走读':'距离太远（非宝安/南山），走读不现实'}">
          ${walkReach(v[0])
            ? ((v[2]-v[3]) === 0 ? '全走读' : `低${v[2]-v[3]}分${(state.rent && !walkNear(v[0]))?'·租房':''}`)
            : `距离<br>太远`}</div>`:'<span class="meta">无</span>'}</td>
      <td><button class="btn" onclick="move(${i},-1)" ${i===0?'disabled':''}>↑</button>
          <button class="btn" onclick="move(${i},1)" ${i===state.vols.length-1?'disabled':''}>↓</button></td>`;
    tb.appendChild(tr);
  });
  // 四档统计：冲 / 稳 / 保 / 兜，并对比目标配比
  const mixCnt = {'冲':0,'稳':0,'保':0,'兜':0};
  state.vols.forEach(v => { mixCnt[tagOf(state.est - v[2])]++; });
  const mixTarget = MIX[tierOf(state.rank/state.size)] || MIX['A'];
  const mixActual = [mixCnt['冲'], mixCnt['稳'], mixCnt['保'], mixCnt['兜']];
  const mixOk = mixTarget.every((c,i) => mixActual[i] === c);
  const mixTxt = '冲 ' + mixActual[0] + ' 稳 ' + mixActual[1] + ' 保 ' + mixActual[2] +
                 ' 兜 ' + mixActual[3] +
                 (mixOk ? ' ✓' : '（目标 ' + mixTarget.join('/') + '）');
  // 梯队集中度：本档学生应集中在对应全市排名区段
  const band = bandFor(tierOf(state.rank/state.size), state.est);
  const inBand = state.vols.filter(v => v[1] >= band[0] && v[1] <= band[1]).length;
  const top20 = state.vols.filter(v => v[1] <= 20).length;
  document.getElementById('cnt').textContent =
    (state.cat === 'D' ? 'D 类 · ' : 'AC 类 · ') +
    state.vols.length + ' / 12 个 · ' + mixTxt +
    ' · 前 20 校 ' + top20 + ' 所 · 本档区间(' + band[0] + '–' + band[1] + ') ' + inBand + ' 所' +
    ' · 走读 ' + state.walk.size + ' 个';
  document.getElementById('walkTip').textContent = state.walk.size>4 ? `已勾 ${state.walk.size} 个（政策上限 4，工具不拦截）` : '';
  // 方案风险提示
  const warn = [];
  // 走读超过政策上限（正式填报只能勾 4 个）
  if (state.walk.size > 4)
    warn.push(`走读勾了 <b>${state.walk.size} 个</b>，超过政策上限 <b>4 个</b>——正式填报只能勾 4 个，请回到卡片 ⑤ 按增益排序取舍`);
  if (state.vols.length < 12)
    warn.push(`只组出 <b>${state.vols.length} 个</b>志愿——该分数段的公办可选学校已用尽`);
  const lastP = state.vols.length ? pEff(state.vols.length-1) : 1;
  if (lastP < 0.5)
    warn.push(`<b>12 个志愿全部低于 50% 命中</b>（末位仅 ${Math.round(lastP*100)}%）：你的预估分已在公办普高最低线以下，这份志愿表实质上是"全部冲"——务必同时准备民办 / 中职方案`);
  else if (lastP < 0.9)
    warn.push(`末位志愿命中率仅 <b>${Math.round(lastP*100)}%</b>，滑档风险实质存在`);
  if (state.est < 500)
    warn.push(`预估分已接近公办普高线（2026 最低 AC 线约 485），公办选择极少，<b>务必同时准备民办 / 中职方案</b>`);
  if (state.cat === 'AC' && state.walk.size === 0 && state.vols.length)
    warn.push(`该分数段内<b>没有可走读的学校</b>（宝安/南山以外通勤不可达），走读勾选为空属正常`);
  if (state.cat === 'AC' && state.vols.length){
    const gs = state.vols.map((v,i)=> (v[3] && walkReach(v[0])) ? (pEff(i)-pStay(v[2])) : 0);
    const mx = Math.max(...gs, 0);
    if (state.walk.size < 4 && mx < 0.03 && mx > 0)
      warn.push(`走读对你价值有限——你选的学校住宿线已经很好够，走读降分幅度不大（最高一档只低 <b>${Math.round(mx*100)}</b> 分），只勾了 ${state.walk.size} 个，属于正常`);
  }
  // 前 10 名挤占：从体检移到风险条，避免和「稳/保占位」混在一起看
  if (state.vols.length){
    const city10v = CUR[Math.min(9, CUR.length-1)][2];
    const inTop = state.vols.filter(x=>x[2] >= city10v).length;
    const cap = (TIERS[tierOf(state.rank/state.size)] || TIERS['A']).top10;
    if (inTop > cap)
      warn.push(`前 10 名占了 <b>${inTop} 所</b>（本档建议 ≤${cap}）—— 前 10 所挤在 13 分里，填太多等于拿多个位置赌同一件事`);
  }
  // 分数低于库里所有公办普高线 → 12 个志愿都够不着，必须明说，不能假装填满
  if (state.vols.length){
    const pu = CUR.filter(x => !isVoc(x[0]) && !/留学|出国班|国际课程/.test(x[0]));
    const minLine = pu.length ? Math.min.apply(null, pu.map(x => x[2])) : 0;
    const lowest = pu.find(x => x[2] === minLine);
    if (minLine && state.est < minLine)
      warn.unshift(`你的预估 <b>${state.est}</b> 分低于本库所有公办普高录取线（最低 <b>${lowest[0]} ${minLine}</b> 分）——`
        + `下面 12 个志愿<b>全部够不着</b>，这份志愿表实质上是「全部冲」。建议以民办高中、中职（第二批）为主。`);
  }
  document.getElementById('planWarn').innerHTML =
    warn.length ? `<div class="warnbar">${warn.join('<br>')}</div>` : '';
  const nv = document.getElementById('noVoc');
  if (nv) nv.checked = !!state.noVoc;
  const nr = document.getElementById('rent');
  if (nr) nr.checked = !!state.rent;
  const ksr = document.getElementById('ks');
  if (ksr) ksr.value = String(state.kSchool || 1.05);
  const so = document.getElementById('shiftOn'); if (so) so.checked = state.shiftOn !== false;
  const st = document.getElementById('shiftTip');
  if (st){
    const sh = compShift();
    st.innerHTML = state.shiftOn === false
      ? '已关闭：预估分直接与 2026 分数线比较（相当于假设 2027 分数线不涨）'
      : `当前下修 <b>${sh}</b> 分：按考生增幅 ÷ 学位增幅推算 2027 分数线会整体上移`;
  }
  renderChecks();
  renderTierGuide();
  renderGain();
  renderSupply();
  runSim();
  save();
}

// 指标生评分权重：分数档越高越"敢跳"（看重学校层次），越低越求稳（看重命中率）
const INDW = {
  // 高分段：以"学校档次"为主、命中率为辅 —— 决定的是"敢不敢冲"
  'A+': {lvl: 3.0, hit: 150,  dual: 0,   reach: 8},
  'A' : {lvl: 3.0, hit: 150,  dual: 40,  reach: 8},
  // 中低分段：以"命中率"为主 —— 决定的是"先保住公办"
  'B+': {lvl: 1.2, hit: 1000, dual: 80,  reach: 3},
  'B' : {lvl: 0.6, hit: 1400, dual: 120, reach: 0},
};

// 指标生 reach 上限：依据「冲高 5–10 分」的通用建议 + 各档定位
const IND_REACH = {
  'A+': [-2,  8],   // 尖子生：冲四大/十大头部
  'A' : [-3, 10],   // 中等优生：可冲 5–10 分
  'B+': [-4, 12],   // 临界生：冲高博公办，其次保普高
  'B' : [-6, 15],   // 边缘生：优先确保学籍，但指标不中无损失，仍可博
};
// 目标校层级决定"实际能拿到的降分"（校内竞争越激烈降得越少）——只做软惩罚，不再硬性排除
function indMaxDiscount(rank){
  if (rank <= 10) return 5;
  if (rank <= 30) return 6;
  if (rank <= 50) return 8;
  return 15;
}

// ===== 指标生分档：把学校按统招线分档（每档 4–6 所、跨度 ≤3 分）=====
// 每档的「累计名额」决定你的校排能落到哪一档：
//   校排 ≤ 第1档累计名额 → 目标在第1档（四大）
//   校排超出第1档 → 落到第2档（红岭/宝中…），以此类推
function indBands(){
  const list = CUR.filter(r => r[5] && !isVoc(r[0]) && !/留学|出国班|国际课程/.test(r[0]));
  const bands = [];
  let cur = [], head = null;
  for (const r of list){
    const q = state.cat === 'D' ? (r[7] || 0) : (r[6] || 0);
    if (q <= 0) continue;
    if (head !== null && ((head - r[2]) > 6 || cur.length >= 6)){ bands.push(cur); cur = []; head = null; }
    if (head === null) head = r[2];
    cur.push(r);
  }
  if (cur.length) bands.push(cur);
  let acc = 0;
  bands.forEach((b, i) => {
    b.idx = i + 1;
    b.top = b[0][2]; b.bottom = b[b.length-1][2];
    b.qsum = b.reduce((t, x) => t + (state.cat === 'D' ? (x[7] || 0) : (x[6] || 0)), 0);
    acc += b.qsum; b.cum = acc;
  });
  return bands;
}
// 按「预估分」定档：你的分数落在哪一档的分数区间，那一档就是目标档
// 例：577 落在 579–574 这一档 → 目标档 = 该档
function scoreBandIndex(est){
  const bands = indBands();
  for (let k = 0; k < bands.length; k++){
    if (est >= bands[k].bottom) return k;      // 第一个「档底 ≤ 你的分」的档
  }
  return bands.length - 1;
}
function pickIndicator(){
  const bands = indBands();
  if (!bands.length) return null;
  const est = state.est;
  const ti = scoreBandIndex(est);
  const band = bands[ti];
  // 目标档里挑：达控制线、名额≥2、线最高的一所
  const ok = band.filter(x => x[5] <= est && (state.cat==='D' ? (x[7]||0) : (x[6]||0)) >= 2);
  if (ok.length){
    ok.sort((a,b) => (b[2]-a[2])                                   // 先看分数线
                  || ((gkScoreOf(b[0]) || -1) - (gkScoreOf(a[0]) || -1))   // 同分看出口
                  || ((state.cat==='D'?(b[7]||0):(b[6]||0)) - (state.cat==='D'?(a[7]||0):(a[6]||0))));
    return {r: ok[0], band, ti};
  }
  const anyOk = band.filter(x => x[5] <= est).sort((a,b)=> b[2]-a[2]);
  if (anyOk.length) return {r: anyOk[0], band, ti};
  for (let k = ti; k < bands.length; k++){
    const f = bands[k].filter(x => x[5] <= est).sort((a,b)=> b[2]-a[2]);
    if (f.length) return {r: f[0], band: bands[k], ti: k};
  }
  return null;
}
function indCandidates(){
  const S = state.est, sg = state.sigma||9, rank = state.rank;
  const w = INDW[tierOf(rank/(state.size||900))] || INDW['A'];
  const cands = [];
  for (const r of CUR){
    if (!r[5]) continue;
    if (isVoc(r[0])) continue;                       // 中职/艺体校没有名额分配
    if (/留学|出国班|国际课程/.test(r[0])) continue;  // 出国班不参与名额分配
    if (r[5] > state.est) continue;                  // 未达控制线 = 白填，硬性排除
    const q = r[6];
    if (q <= 0) continue;                       // 官方原表为 0 = 本校拿不到该校名额，填了也轮不到
    const margin = S - r[5], ok = margin >= 0;
    const pLine = N(margin/sg);
    // 顺位概率：校排越靠前、名额越多，越可能轮到你。
    // 用 (名额+1)/(校排+1) 做平滑曲线，上限 0.9（校排前列也可能被前面的人选走别的学校而漏下）
    //   rank 1 / 名额 8 → 0.90      rank 8 / 名额 8 → 0.90
    //   rank 20 / 名额 8 → 0.43     rank 50 / 名额 8 → 0.18
    // D 类：竞争池是整个区的 D 考生，不是本校。
    //   区内排位 ≈ 你的全市百分位 × 全区 D 考生数（区考生数按该区池占全市池的比例分摊）
    //   pSort = 名额 ÷ (名额 + 排在你前面的人数)
    let pSort;
    if (state.cat === 'D'){
      const pool = (typeof QI_D_POOL !== 'undefined') ? QI_D_POOL[districtOf(state.school)] : null;
      const share = pool ? pool.share : 0.26;
      const nDist = Math.max(500, D_CANDIDATES * share);
      const cityP = Math.max(0.0005, cityPct(rank / (state.size || 900)));
      const ahead = cityP * nDist;
      pSort = Math.max(0.02, Math.min(0.90, (q + 1) / (q + 1 + ahead)));
    } else {
      pSort = Math.max(0.05, Math.min(0.90, (q + 1) / (rank + 1)));
    }
    const hit = pLine * pSort;
    // 跳档奖励：指标校线高于第一批第 1 志愿时额外加分（档位越高越敢跳）
    const v1 = state.vols && state.vols[0];
    const jump = v1 ? (r[2] - v1[2]) : 0;
    // 目标校层级的降分空间：超出部分只记软惩罚，不再硬性排除（指标生不中无损失，值得博）
    const reach = r[2] - S;
    const overReach = Math.max(0, reach - indMaxDiscount(r[1]));
    // 按考生档位设定 reach 上限（冲/稳/保/兜 策略不同）；下限只做软惩罚
    const rr = IND_REACH[tierOf(rank/(state.size||900))] || IND_REACH['A'];
    // 真正能拿到的降分 = min(档位上界, 该校层级允许的降分)
    // 前 10 名学校名额内最后一名贴着正取线，最多只吃到约 5 分，reach 超过就没意义了
    const reachCap = Math.min(rr[1], indMaxDiscount(r[1] || 999));
    if (reach > reachCap) continue;
    const tooLow = reach < rr[0] ? (rr[0] - reach) : 0;
    // 名额只有 1 个时不允许大幅跳档（校内只有一个坑，风险过高）
    if (q < 2 && reach > 3) continue;
    const jumpBonus = jump > 0 ? jump * w.lvl * 2.5 : jump * 2;
    // 双填奖励：已在 12 志愿内只是加分项，不再一票优先（否则永远选到第 1 志愿同校）
    const dualBonus = (state.vols && state.vols.some(x=>x[0]===r[0])) ? w.dual : 0;
    // ===== 指标生定位：按「该校层级的降分空间」+「考生档位的冲/保取向」定区间 =====
    // 官方口径：前 20 名学校名额分配降分空间仅 1–5 分；30–50 名约 3–8 分；50 名后空间更大。
    // 自媒体口径：指标生要「精准降 20 分档」——选太高浪费、太低可惜。
    const sRank = r[1] || 999;
    // 名额关：越靠前的学校，指标越会被校排最前的人包走
    //   前 20 名学校基本由「校排 ≤ 名额」的人吃掉；21–50 名放宽到 2 倍；50 名后 3 倍
    const qCap = sRank <= 20 ? Math.round(q * 1.2) : (sRank <= 50 ? q * 2 : q * 3);
    // 可达性：候选已在上面按 reachCap 过滤，这里只区分「在名额内」还是「靠运气」
    let band = rank > qCap ? 'lottery' : 'up';
    // 注：不再把「临界带」强制降级——那会让分数线贴近你的学校一律排到末尾，
    // 在候选列表里形成断档。它们本来就会被 reach 更高的学校压住，无需额外处理。
    const sc = (ok?1:0)*1000000
             + (band !== 'none' ? 100000 : 0)
             + reach * 100                        // 冲：取最高可达；保：取最接近（不过度下沉）
             + Math.min(q, 20) * 3                // 名额多 = 顺位靠前（20 个以上不再加分）
             + dualBonus * 0.5;
    cands.push({r, sc, hit, reach, band, reachCap, sRank});
  }
  cands.sort((a,b)=> b.sc - a.sc);
  return cands;
}

function renderInd(){
  // 指标名额来源提示（全部来自官方原表）
  (function indQuotaSource(){
    const box = document.getElementById('indSchoolNote');
    if (!box) return;
    const sch = state.school || '海湾中学';
    const isD = state.cat === 'D';
    const dist = districtOf(sch);
    const rec = isD
      ? ((typeof QI_D_POOL !== 'undefined') ? QI_D_POOL[dist] : null)
      : ((typeof QI_FULL !== 'undefined') ? QI_FULL[sch] : null);
    if (sch === '海湾中学' && !isD){ box.innerHTML = ''; return; }
    if (!rec){ box.innerHTML = ''; return; }
    const name = state.ind ? state.ind[0] : null;
    if (!name){ box.innerHTML = ''; return; }
    const n = rec.d[name] || 0;
    if (isD){
      box.innerHTML = n > 0
        ? `<div class="note" style="margin-top:8px;background:#F8FAFD">`
          + `<b>${dist}</b>的 D 类考生竞争 <b>${name}</b> 的 <b>${n} 个</b>指标名额（2026 官方原表，区共享）。`
          + `${dist}今年共有 ${rec.total} 个 D 类指标名额。</div>`
        : `<div class="warnbar" style="margin-top:8px">${dist}<b>没有</b>分到 <b>${name}</b> 的 D 类指标名额。</div>`;
      return;
    }
    const _qb = (SCHOOLS[sch] && SCHOOLS[sch].quotaBase) || (state.size || 900);
    const cov = Math.round(rec.total / _qb * 100);
    box.innerHTML = n > 0
      ? `<div class="note" style="margin-top:8px;background:#F8FAFD">`
        + `<b>${name}</b> 给 <b>${sch}</b> 的 AC 类指标名额是 <b>${n} 个</b>（2026 年官方原表）。`
        + `该校今年共拿到 ${rec.total} 个指标名额，覆盖校内约前 ${cov}%。</div>`
      : `<div class="warnbar" style="margin-top:8px">`
        + `<b>${sch}</b> 今年<b>没有</b>拿到 <b>${name}</b> 的指标名额（官方原表为 0）——`
        + `这一项填了也轮不到，指标生只在本校名额内竞争。</div>`;
  })();

  const r = state.ind;
  const nm = document.getElementById('indName');
  const alts = document.getElementById('indAlts');
  // 首屏 / 恢复存档时还没跑过推荐，这里补算一次档位信息，避免候选与说明空白
  if (r && !state.indBandInfo){
    const bs = indBands();
    const ti = scoreBandIndex(state.est);
    const b = bs[ti];
    state.indBandInfo = b ? {idx: b.idx, ti, cum: b.cum, top: b.top,
                             bottom: b.bottom, qsum: b.qsum, size: b.length} : null;
  }
  if (state.cat === 'D'){
    // D 类：名额按区共享，竞争看分数而不是校排；名额越多命中越高
  }
  if (!r){
    nm.textContent = '点此选择学校 ▾';
    nm.style.color = 'var(--ink3)';
    nm.style.borderBottomColor = '#C9D5E8';
    const pool0 = CUR.filter(x => state.cat === 'D' ? (x[10] > 0) : (x[5] > 0));
    const minCtrl = pool0.length ? Math.min.apply(null, pool0.map(x => state.cat === 'D' ? x[10] : x[5])) : 0;
  document.getElementById('indMeta').textContent = (minCtrl && state.est < minCtrl)
      ? `你的预估 ${state.est} 分低于所有${state.cat === 'D' ? ' D 类' : ' AC 类'}名额分配控制线（最低 ${minCtrl} 分），没有可填的指标生学校——这一志愿留空，不影响第一批`
      : '从全部公办普高里选，可搜索';
    ['indCtrl','indQuota'].forEach(id=>document.getElementById(id).textContent='—');
    alts.innerHTML = '';
    const w0 = document.getElementById('indWhy'); if (w0) w0.innerHTML = '';
    return;
  }
  nm.textContent = r[0] + ' ▾';
  nm.style.color = 'var(--ink)'; nm.style.borderBottomColor = '#F5C77E';
  const d = state.est - (r[5]||0);
  document.getElementById('indMeta').textContent =
    `2026 全市第 ${r[17]||'—'} · 2025 第 ${r[18]||'—'}｜控制线 ${r[5]}（相当于降 20 分）· ` +
    (state.cat === 'D' ? `宝安区共享 ${r[6]} 个名额` : `本校名额 ${r[6]} 个`) +
    ` · 预估${d>=0?'高于':'低于'}控制线 ${Math.abs(d)} 分`;
  document.getElementById('indCtrl').textContent = r[5]||'—';
  document.getElementById('indQuota').textContent = r[6]||'—';

  const st0 = indStatus(r);
  // 推荐理由：把「校内分档」和「名额数」摊开，避免黑箱
  const tierNow = tierOf(state.rank / (state.size || 900));
  const tierGuess = {
    'A+': {band:'四大 / 十大头部', tip:'冲顶尖高中', lo:1, hi:10},
    'A' : {band:'区重点 / 优质公办', tip:'稳填区重点（红利最大群体）', lo:11, hi:20},
    'B+': {band:'普通公办 / 新建高中', tip:'以保底为主，确保有普高学籍', lo:21, hi:50},
    'B' : {band:'本区普通公办', tip:'争取最低限度降分', lo:51, hi:200},
  }[tierNow] || {band:'区重点', tip:'稳填', lo:11, hi:20};
  const q0 = state.cat === 'D' ? (r[7] || 0) : (r[6] || 0);
  const bandMax = Math.max(1, ...CUR.filter(x => {
    const rk = x[1] || 999;
    return rk >= tierGuess.lo && rk <= tierGuess.hi && x[5] <= state.est && !isVoc(x[0]);
  }).map(x => state.cat === 'D' ? (x[7] || 0) : (x[6] || 0)));
  const why = document.getElementById('indWhy');
  if (why){
    const bi = state.indBandInfo;
    if (bi){
      const reach = r[2] - state.est;
      why.innerHTML =
          `你的预估 <b>${state.est}</b> 分，对应 <b>${bi.top}–${bi.bottom} 分</b> 这一档（${bi.size} 所学校）。<br>`
        + `→ 在该档里推 <b>${r[0]}</b>：统招线 ${r[2]}，比你预估 `
        + (reach > 0 ? `<b>高 ${reach} 分</b>` : reach < 0 ? `<b>低 ${-reach} 分</b>` : '<b>持平</b>')
        + `，本校名额 <b>${q0}</b> 个。想更稳可以点上面的低一档学校，想冲一冲就点高一档的。`;
    } else {
      why.textContent = '';
    }
  }
  // 候选：目标档 + 前一档 + 后一档（全部列出），外加一个「全部学校」下拉
  // 候选标签直接取「候选评分」的前若干个 —— 与自动选中的顺序一致
  const qOf = x => (state.cat === 'D' ? (x[7] || 0) : (x[6] || 0));
  const ranked = indCandidates();
  const seen = new Set(), tags = [];
  ranked.forEach(c => {
    const x = c.r;
    if (x && !seen.has(x[0]) && tags.length < 12){ seen.add(x[0]); tags.push(x); }
  });

  const btn = x => {
    const on = state.ind && state.ind[0] === x[0];
    const q = qOf(x);
    const zero = q <= 0;
    const qTxt = zero ? '<span style="color:#C2410C">无名额</span>' : `名额 ${q}`;
    return `<button onclick="chooseInd('${x[0].replace(/'/g,"\\'")}')"
      style="border:1px solid ${on ? 'var(--pri)' : 'var(--line)'};
      background:${on ? 'var(--soft)' : (zero ? '#FAFBFC' : '#fff')};border-radius:9px;padding:5px 10px;
      font:500 11.5px inherit;color:${on ? 'var(--pri)' : (zero ? 'var(--ink3)' : 'var(--ink2)')};cursor:pointer"
      >${x[0]} <span class="meta">${x[2]}</span> <span class="meta">· ${qTxt}</span></button>`;
  };
  let html = '';
  if (tags.length){
    html += `<div class="meta" style="margin-bottom:6px">建议选择的学校（<b>按统招线从高到低</b>，蓝框为系统选中）：</div>`
          + `<div style="display:flex;gap:6px;flex-wrap:wrap">` + tags.map(btn).join('') + `</div>`;
  }
  // 全量下拉
  const all = CUR.slice().sort((a,b)=> b[2]-a[2]);
  html += `<div style="margin-top:10px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
      <span class="meta">或者从全部 ${all.length} 所学校里选：</span>
      <select id="indSel" onchange="if(this.value){chooseInd(this.value);}"
        style="height:30px;border-radius:8px;border:1px solid var(--line);font-size:12px;padding:0 8px;background:#fff;max-width:260px">
        <option value="">— 选择学校 —</option>
        ${all.map(x => { const q = (state.cat === 'D' ? (x[7] || 0) : (x[6] || 0)); return `<option value="${x[0]}"${state.ind && state.ind[0] === x[0] ? ' selected' : ''}>${x[0]}（${x[2]} 分 · 名额 ${q || '无'}）</option>`; }).join('')}
      </select>
    </div>`;
  alts.innerHTML = html;
}

function chooseInd(name){ const r = byName.get(name); if (r){ state.ind = r; render(); } }

function toggleWalk(i,on){ if (on) state.walk.add(i); else state.walk.delete(i); render(); }
function move(i,dir){
  const j=i+dir; if(j<0||j>=state.vols.length) return;
  [state.vols[i],state.vols[j]]=[state.vols[j],state.vols[i]];
  const w=new Set(); state.walk.forEach(k=>{ w.add(k===i?j:(k===j?i:k)); });
  state.walk=w; render();
}

function renderChecks(){
  const v=state.vols, out=[];
  const add=(ok,t,s)=>out.push(`<div class="chk-row"><span class="dot ${ok?'ok':'no2'}">${ok?'✓':'!'}</span><span>${t}<span class="meta" style="margin-left:6px">${s||''}</span></span></div>`);
  const indUsable = indCandidates().length > 0;
  add(!!state.ind, '指标生志愿已填',
      state.ind ? state.ind[0]
                : (indUsable ? '未填——放弃了一次降 20 分的机会'
                             : '本分数段没有可填的指标生学校（公办普高最低线约 485，且名额分配只面向公办普高）'));
  if (state.ind){
    const si = indStatus(state.ind);
    if (si && si.status === 'lock')
      add(true, '指标生为「保学校」型',
          `${state.ind[0]} 统招线约在全校第 ${si.rankLine} 名，你在第 ${si.rank} 名——`
        + `填它等于提前锁定这所，牺牲往上冲的机会换取确定性。若你的目标就是保这所（或保它的班型），这是合理选择`);
    else if (si && si.status === 'fail')
      add(false, '指标生不达控制线',
          `预估 ${state.est} 低于 ${state.ind[0]} 的控制线 ${si.ctrl}，名额分配作废（不影响第一批）`);
  }
  if (state.ind){
    const d = state.est - (state.ind[5]||0);
    add(d>=0, '预估分达控制线', `预估 ${state.est} vs 控制线 ${state.ind[5]}（${d>=0?'+':''}${d}）`);
    const inB1 = v.some(x=>x[0]===state.ind[0]);
    const posI = v.findIndex(x=>x[0]===state.ind[0]);
    add(inB1, '双填检查', inB1? `已双填（第 ${posI+1} 志愿）。指标批次与第一批相互独立，位置只需出现在 12 个里，不要求排第 1`
                              : '第一批未填该校 —— 指标生未中就没有统招兜底');
    if (v.length && v[0]) {
      const worth = (state.ind[2] >= v[0][2]);
      add(worth, '指标生档位检查',
          worth ? (state.ind[0]===v[0][0] ? '与第 1 志愿同校：双填，保住了统招兜底' : '高于第 1 志愿，方向正确')
                : '低于第 1 志愿 —— 这是「用指标保底」：指标先于统招录取，一旦达线就锁定这所，冲第 1 志愿的机会随之归零；若你本意是保学校/保班型，这样填没有问题');
    }
  }
  add(v.length===12, v.length===12 ? '志愿数量完整' : '志愿数量不足',
      `${v.length} / 12` + (v.length<12 ? '（该分数段公办可选校已用尽）' : ''));
  let bad=0, maxgap=0, gi=0;
  for(let i=0;i<v.length-1;i++){
    if (v[i][2] < v[i+1][2]) bad++;
    const g=v[i][2]-v[i+1][2];
    if (i<v.length-2 && g>maxgap){ maxgap=g; gi=i; }
  }
  add(bad===0,'梯度单调（无倒挂）', bad?`存在 ${bad} 处倒挂`:'通过');
  const dup = v.length - new Set(v.map(x=>x[0])).size;
  add(dup===0,'志愿无重复', dup?`有 ${dup} 所重复填报`:'通过');
  // 体检只查「稳/保段占位不过密」；前 10 名挤占超额时单独补一条，保证「有提示」与列表一致
  const tierNow = tierOf(state.rank/state.size);
  const city10c = CUR[Math.min(9, CUR.length-1)][2];
  const inTop10c = v.filter(x=>x[2] >= city10c).length;
  const topCapC = (TIERS[tierNow] || TIERS['A']).top10;
  if (inTop10c > topCapC)
    add(false, '前 10 名占位过密',
        `${inTop10c} 所 / 本档建议 ≤${topCapC}；前 10 所挤在 13 分里，填太多等于拿多个位置赌同一件事`);
  let near = 0, worst = 0;
  for (let i=0;i<v.length-1;i++){
    const b1 = bucketOf(state.est - v[i][2]), b2 = bucketOf(state.est - v[i+1][2]);
    const g = v[i][2] - v[i+1][2];
    if (b1 >= 1 && b1 <= 2 && b1 === b2 && g < 2){ near++; worst = Math.max(worst, g); }
  }
  const lim = tierNow === 'A+' ? 1 : 2;
  add(near <= lim, '稳/保段占位不过密',
      near === 0 ? '稳、保两档内没有线差 <2 分的重复占位'
                 : (near <= lim ? `有 ${near} 对相邻志愿同档且线差 <2 分（本档允许 ≤${lim} 对）`
                                : `有 ${near} 对相邻志愿同档且线差 <2 分（最小 ${worst} 分），相当于浪费志愿位`));
  if (state.ind){
    const qI = (state.cat === 'D' ? (state.ind[7] || 0) : (state.ind[6] || 0));
    if (qI <= 0)
      add(false, '指标校无名额',
          `本校今年没有拿到 ${state.ind[0]} 的指标名额，这个志愿填了也轮不到——换一所有名额的`);
  }
  add(state.walk.size<=4,'走读勾选',`${state.walk.size} 个`+
      (state.walk.size>4?'（超出政策上限 4 个，正式填报只能保留 4 个；工具不拦截，仅供分析）':''));
  const lastEst=v.length?pEff(v.length-1):1;
  add(lastEst>=0.97,'保底充分','末位志愿兜底到位');
  if(maxgap>15) add(false,'中段断层',`志愿 ${gi+1}→${gi+2} 落差 ${maxgap} 分`);
  // —— 档位配比校验：实际 vs 建议 ——
  (function mixCheck(){
    const S = state.est;
    const tier = tierOf(state.rank / (state.size || 900));
    const want = MIX[tier] || MIX['A'];          // [冲,稳,保,兜] 数量
    const names = ['冲','稳','保','兜'];
    const got = {'冲':0,'稳':0,'保':0,'兜':0};
    // 与 pick() 和卡片④同源：按「住宿线」判档，不掺走读加成
    state.vols.forEach(x => { const t = tagOf(S - (x[2] || 0)); if (got[t] != null) got[t]++; });
    const diff = names.map((n,i) => Math.abs(got[n] - want[i]));
    const worst = Math.max(...diff);
    const txt = names.map((n,i) => `${n} ${got[n]}/${want[i]}`).join(' · ');
    // 库内最低线，用来判断「兜底档」是不是根本凑不出来
    // 只统计「可用」学校：排除留学/出国班（pick() 也不会选它们）
    const usable = CUR.filter(x => x[2] > 300 && !/留学|出国班|国际课程/.test(x[0]));
    const minLib = usable.length ? Math.min.apply(null, usable.map(x => x[2])) : 0;
    const canHold = usable.some(x => (S - x[2]) >= 2 * (state.sigma || 9));
    if (worst >= 2){
      const need = Math.round(2 * (state.sigma || 9));
      const tip = got['兜'] === 0
        ? (canHold
            ? `当前一个兜底志愿都没有。兜底档要求志愿线 ≤ ${S - need} 分，请把末位换成更低线的学校`
            : `当前一个兜底志愿都没有。兜底档要求志愿线 ≤ ${S - need} 分，而库内最低只有 ${minLib} 分——这一档不是配比没调好，是可选学校不够。建议末位手动补一所民办高中或中职`)
        : `与本档建议结构偏离 ${worst} 个位置，改一下校排或预估分即可自动回到配比`;
      out.push(`<div class="chk-row"><span class="dot no2">!</span><span>档位配比偏离建议<span class="meta" style="margin-left:6px">${txt}</span><div style="margin-top:3px;font-size:12px;color:var(--ink2)">${tip}</div></span></div>`);
    }
    else
      out.push(`<div class="chk-row"><span class="dot ok">✓</span><span>档位配比合理<span class="meta" style="margin-left:6px">${txt}</span></span></div>`);
  })();

  // —— 梯度断档：相邻志愿分差过大 ——
  (function gapCheck(){
    const v = state.vols;
    if (v.length < 2) return;
    const gaps = [];
    for (let i = 1; i < v.length; i++) gaps.push({ i, d: v[i-1][2] - v[i][2] });
    const avg = gaps.reduce((a, b) => a + b.d, 0) / gaps.length;
    const limit = Math.max(8, Math.round(avg * 2.2));
    const big = gaps.filter(g => g.d > limit).sort((a, b) => b.d - a.d).slice(0, 3);
    if (big.length)
      out.push(`<div class="chk-row"><span class="dot no2">!</span><span>梯度有断档<span class="meta" style="margin-left:6px">相邻平均差 ${avg.toFixed(1)} 分</span><div style="margin-top:3px;font-size:12px;color:var(--ink2)">${big.map(g => `第 ${g.i}→${g.i+1} 志愿差 <b>${g.d}</b> 分`).join('；')}　断档处若失手会直接滑过一整档</div></span></div>`);
    else
      out.push(`<div class="chk-row"><span class="dot ok">✓</span><span>梯度连续<span class="meta" style="margin-left:6px">最大间距 ${Math.max(...gaps.map(g => g.d))} 分 / 平均 ${avg.toFixed(1)} 分</span></span></div>`);
  })();

  // —— 同档出口 review：线相近但出口明显更强的学校 ——
  (function reviewByGk(){
    const rows = [];
    const pool = CUR.filter(x => !isVoc(x[0]) && gkScoreOf(x[0]) != null);
    state.vols.forEach((v, i) => {
      const mine = gkScoreOf(v[0]);
      if (mine == null) return;
      const mineCov = gkCov(v[0]);
      const better = pool.filter(x =>
        x[0] !== v[0] &&
        !state.vols.some(z => z[0] === x[0]) &&   // 已在志愿里的学校不再推荐
        gkCov(x[0]) === mineCov &&        // 必须同口径，否则不可比
        x[2] <= v[2] + 2 &&               // 分数线不高于该志愿（+2 分容差）
        gkScoreOf(x[0]) >= mine + 8        // 出口分高出 8 分以上才算明显
      ).sort((a, b) => gkScoreOf(b[0]) - gkScoreOf(a[0])).slice(0, 2);
      const _r23 = n => { const rr = byName.get(n); return rr && rr[23] ? '23排名 ' + rr[23] : '23排名 —'; };
      if (better.length)
        rows.push(`第 ${i + 1} 志愿 ${v[0]}（出口 ${mine.toFixed(1)}，${_r23(v[0])}）→ 可考虑 ` +
          better.map(x => `<b>${x[0]}</b>（${x[2]} 分，出口 ${gkScoreOf(x[0]).toFixed(1)}，${_r23(x[0])}）`).join(' / '));
    });
    if (rows.length)
      out.push(`<div class="chk-row"><span class="dot no2">!</span><span>同档出口更优的学校<span class="meta" style="margin-left:6px">线不高于你选的、但高考出口明显更强</span><div style="margin-top:4px;line-height:1.7;font-size:12px;color:var(--ink2)">${rows.slice(0,4).join('<br>')}</div></span></div>`);
  })();

  // 顶部汇总：多少项通过 / 多少项提示
  (function summary(){
    const okN = out.filter(x => x.indexOf('dot ok') >= 0).length;
    const badN = out.filter(x => x.indexOf('dot no2') >= 0).length;
    const txt = badN === 0
      ? `<b style="color:var(--safe)">${okN} 项全部通过</b>`
      : `<b style="color:var(--safe)">${okN} 项通过</b> · <b style="color:#B45309">${badN} 项需要注意</b>`;
    out.unshift(`<div class="chk-row" style="border-bottom:1px solid var(--line);padding-bottom:6px;margin-bottom:2px"><span>${txt}</span></div>`);
  })();

  document.getElementById('checks').innerHTML = out.join('');

  let best=0, bu=-1, run0=1;
  v.forEach((_,i)=>{ const u=pEff(i)*run0; if(u>bu){bu=u;best=i;} run0*=(1-pEff(i)); });
  const firstCum=[]; let run=1, acc=0;
  v.forEach((_,i)=>{ acc += pEff(i)*run; run*=(1-pEff(i)); firstCum.push(acc); });
  const k4=firstCum[Math.min(3,v.length-1)], k8=firstCum[Math.min(7,v.length-1)];
  let txt = `平行志愿最可能录取：<b>志愿 ${best+1} · ${v[best]?v[best][0]:'—'}</b>（${Math.round(pEff(best)*100)}%）<br>
     <span style="font-size:12px;color:#5B7AD0">前 4 志愿命中 ${Math.round(k4*100)}% · 前 8 命中 ${Math.round(k8*100)}% · 滑档风险 ${(run*100).toFixed(2)}%</span>`;
  if (state.ind){
    const st = indStatus(state.ind);
    const label = st.status === 'fail'
      ? `<b style="color:#D92D36">未达控制线</b>（控制线 ${st.ctrl}，这条作废但不影响第一批）`
      : `<b>${state.ind[0]}</b>（控制线 ${st.ctrl}，本校名额 ${st.q} 个）`;
    txt = `指标生：${label}——若指标生被录取，下方 12 个志愿全部作废。<br>` + txt;
  }
  document.getElementById('sim').innerHTML = txt;

  const city10v = CUR[Math.min(9, CUR.length-1)][2];
  const inTop10 = v.filter(x=>x[2] >= city10v).length;
  const topCapV = (TIERS[tierOf(state.rank/state.size)] || TIERS['A']).top10;
  const okAll = out.filter(x => x.indexOf('dot no2') >= 0).length === 0;   // 与下方汇总同源，避免口径打架
  document.getElementById('verdict').textContent = okAll?'全部通过':'有提示';
  document.getElementById('verdict').style.background = okAll?'var(--safebg)':'var(--warnbg)';
  document.getElementById('verdict').style.color = okAll?'var(--safe)':'#B45309';
}

function renderGain(){
  // 按「2026 走读线比住宿线低多少分」排序，12 个志愿全部列出（无走读的排在最后）
  const rows = state.vols.map((v, i) => ({
    i, name: v[0], on: state.walk.has(i),
    stay: v[2] || null, walk: v[3] || null,
    gap: v[3] ? Math.max(0, v[2] - v[3]) : -1,
    near: walkReach(v[0]),
    commute: commuteOf(v[0])
  })).sort((a, b) => b.gap - a.gap || a.i - b.i);

  document.getElementById('gain').innerHTML = rows.map(r => `
    <tr${r.on ? ' style="background:#F3FBF6"' : ''}>
      <td><span class="no fb">${r.i + 1}</span></td>
      <td class="nm">${r.name}${r.on ? ' <span class="pill safe" style="font-size:9.5px">已勾</span>' : ''}</td>
      <td class="meta">${(function(){ const pr = PROF[r.name] || {}; return pr.d ? (pr.d === '深汕' ? '深汕' : pr.d) : '—'; })()}</td>
      <td>${r.stay || '—'}</td>
      <td>${r.walk || '<span class="meta">无走读</span>'}</td>
      <td style="font-weight:700;color:${r.gap > 0 ? 'var(--safe)' : 'var(--ink3)'}">${r.gap > 0 ? '−' + r.gap + ' 分' : '—'}</td>
      <td>${(() => {
        if (r.gap <= 0) return '<span class="meta">—</span>';
        const c = r.commute;
        const home = homeDistrict();
        if (c === 'same') return '<span style="color:var(--safe)">同区</span><div class="meta">走读可行</div>';
        if (c === 'adj')  return '<span style="color:var(--pri)">相邻区</span><div class="meta">通勤较远</div>';
        if (c === 'unknown') return '<span class="meta">—</span>';
        return state.rent
          ? '<span style="color:var(--pri)">需租房</span><div class="meta">非' + home + '</div>'
          : '<span style="color:#C2410C">距离太远</span><div class="meta">不建议走读</div>';
      })()}</td></tr>`).join('')
    || '<tr><td colspan="7" class="meta">当前方案没有志愿</td></tr>';
}

function save(){
  try{ localStorage.setItem('zk_plan', JSON.stringify({
    b:BUILD, k:state.kSchool, v:state.vols, w:[...state.walk], e:state.estRaw||state.est,
    ind: state.ind? state.ind[0]: null,
    sch: state.school, sz: state.size, rk: state.rank, cat: state.cat,
    cmp: (state.cmp || []).slice() })); }catch(e){}
}
function load(){
  try{
    // 优先恢复「定稿方案」：那是用户明确点过保存的一份，
    // 自动存档（zk_plan）只是每次重排时的快照，容易被后续试算覆盖成别的方案。
    let s = null;
    try {
      const fin = JSON.parse(localStorage.getItem('zk_final') || 'null');
      if (fin && fin.v && fin.v.length === 12){
        s = { v: fin.v, w: fin.w, e: fin.e, ind: fin.ind, cmp: fin.cmp,
              sch: fin.sc, sz: fin.sz, rk: fin.r, cat: fin.cat, sg: fin.sg, from: 'final' };
      }
    } catch(e){}
    if (!s){
      s = JSON.parse(localStorage.getItem('zk_plan')||'null');
      if (s) s.from = 'plan';
    }
    if(!s || !s.v || s.v.length!==12) return false;
    // 不再按版本号丢弃：只要存档结构还在就恢复，避免每次改版都把用户填的东西清掉
    if(s.cat && s.cat !== state.cat && typeof setCat === 'function'){
      try{ setCat(s.cat); }catch(e){}
    }
    // 先恢复初中（决定人数与竞争力），再覆盖存档里的具体值
    if(s.sch && typeof SCHOOLS !== 'undefined' && SCHOOLS[s.sch]){
      state.school = s.sch;
      const el = document.getElementById('school'); if (el) el.value = s.sch;
      const preset = SCHOOLS[s.sch];
      state.kSchool = preset.k; state.size = preset.size;
      const sz = document.getElementById('size'); if (sz) sz.value = preset.size;
      const st = document.getElementById('schoolTip'); if (st) st.textContent = preset.note || '';
    }
    if(s.k) state.kSchool = s.k;
    if(s.sz){ state.size = s.sz; const el = document.getElementById('size'); if (el) el.value = s.sz; }
    if(s.rk){ state.rank = s.rk; const el = document.getElementById('rank'); if (el) el.value = s.rk; }
    // 容错：旧版本存过的可能不是行数组、也可能有校名对不上。
    // 能认出来的先恢复，缺的用默认方案补齐，不要整条记录作废。
    const names = (Array.isArray(s.v) ? s.v : [])
      .map(v => (typeof v === 'string') ? v : (v && v[0]))
      .filter(Boolean);
    const resolved = names.map(n => byName.get(n)).filter(Boolean);
    if (!resolved.length) return false;
    const pad = DEFAULT_PLAN.map(n => byName.get(n)).filter(Boolean)
      .filter(r => !resolved.some(x => x[0] === r[0]));
    state.vols = resolved.concat(pad).slice(0, 12);
    state.__loadNote = resolved.length === 12
      ? ''
      : `（其中 ${12 - resolved.length} 个志愿因校名变动已用默认方案补齐）`;
    state.walk = new Set((s.w||[]).filter(i => i < 12));
    state.keepWalk = true;      // 保护存档里的走读勾选，避免启动时被自动重选覆盖
    state.__restored = true;
    state.__loadFrom = s.from || 'plan';
    state.keepPlan = true;        // 启动时 setSchool 不要重新生成方案
    if (s.sg) state.sigma = s.sg;
    state.estRaw = s.e || 600; state.est = state.estRaw;
    document.getElementById('est').value = state.estRaw;
    state.ind = s.ind ? (byName.get(s.ind)||null) : null;
    if (s.cmp && s.cmp.length){ state.cmp = s.cmp.slice(0,5); }
    if (typeof renderCmpChips === 'function'){ renderCmpChips(); renderCmpInline(); renderBaseSelect(); }
    return true;
  }catch(e){}
  return false;
}
function loadDefault(){
  const plan = DEFAULT_PLAN.map(n=>byName.get(n)).filter(Boolean);
  if (plan.length === 12){
    state.vols = plan; state.walk = new Set(DEFAULT_WALK);
    state.ind = byName.get(DEFAULT_IND) || null;
    document.getElementById('est').value = state.estRaw || 600;
    render();
  } else autoPlan();
}
// ===== 定稿方案：手动快照，与自动存档分开，避免试错时覆盖 =====
const FINAL_KEY = 'zk_final';
function saveFinal(){
  try{
    localStorage.setItem(FINAL_KEY, JSON.stringify({
      t: Date.now(), b: BUILD,
      v: state.vols.map(v => v[0]),          // 存校名，数据变动也不会错位
      w: [...state.walk],
      ind: state.ind ? state.ind[0] : null,  // 指标生志愿
      e: state.estRaw || state.est,
      r: state.rank, sz: state.size,
      sc: state.school || '海湾中学', cat: state.cat, sg: state.sigma,
      k: state.kSchool, sh: state.shiftOn !== false
    }));
  }catch(e){}
  render();
}
function readFinal(){
  try{ return JSON.parse(localStorage.getItem(FINAL_KEY) || 'null'); }catch(e){ return null; }
}
function restoreFinal(){
  const raw = readFinal();
  if (raw && raw.v && raw.v.length){
    const plan = raw.v.map(n => byName.get(n)).filter(Boolean);
    if (plan.length === raw.v.length){
      state.vols = plan;
      state.walk = new Set((raw.w || []).filter(i => i < plan.length));
      state.ind = raw.ind ? (byName.get(raw.ind) || null) : null;
      if (raw.e){ state.estRaw = raw.e; document.getElementById('est').value = raw.e; }
      if (raw.r){ state.rank = raw.r; document.getElementById('rank').value = raw.r; }
      if (raw.sz){ state.size = raw.sz; document.getElementById('size').value = raw.sz; }
      if (raw.sg){ state.sigma = raw.sg; document.getElementById('sigma').value = raw.sg; }
      if (raw.k){ state.kSchool = raw.k; }
      if (raw.sh !== undefined) state.shiftOn = raw.sh;
      if (raw.cat && raw.cat !== state.cat){ setCat(raw.cat); return; }
      // 指标生档位信息随分数/类别重建，避免沿用旧值
      state.indBandInfo = null;
      render();
      return;
    }
  }
  resetPlan();     // 没存过 → 退回内置定稿方案
}
function resetPlan(){
  try{ localStorage.removeItem('zk_plan'); }catch(e){}
  state.estRaw = 600; state.est = 600; document.getElementById('est').value = 600;
  loadDefault();
}

['rank','est'].forEach(id=>{
  const el = document.getElementById(id);
  if (!el) return;
  el.addEventListener('blur', ()=>{
    if (String(el.value).trim() === '') el.value = (id === 'rank' ? 1 : 600);
    (id === 'rank' ? setRank : setEst)(el.value);
  });
});
['rank','size','est','sigma'].forEach(id=>{
  document.getElementById(id).addEventListener('input',()=>{
    if(id==='rank'||id==='size'){
      const r=+document.getElementById('rank').value, s=+document.getElementById('size').value;
      if(r&&s){ document.getElementById('est').value = suggestScore(r,s); }
    }
    render();
    if (state.pick) renderPicker(document.getElementById('q').value);
  });
});
document.addEventListener('keydown', e=>{ if(e.key==='Escape') closePicker(); });

// 初中学校：默认海湾中学（锁年级人数、写入竞争力提示）
// 注意：必须在方案就绪之后再执行——它内部会 render()，
// 若在 loadDefault() 之前跑，state.vols 还是空的会中断初始化。
function initSchool(){
  const sel = document.getElementById('school');
  if (!sel) return;
  try { setSchool(sel.value || '海湾中学'); }
  catch(e){ console.warn('initSchool failed:', e); }
}

if(!load()) loadDefault(); else render();
initSchool();
(function storeStatus(){
  const el = document.getElementById('storeTip');
  if (!el) return;
  let ok = false;
  try { localStorage.setItem('__probe','1'); localStorage.removeItem('__probe'); ok = true; } catch(e){}
  const had = state.__restored;
  if (!ok){
    el.innerHTML = '⚠ 当前浏览器禁止本地存储（用 file:// 打开时常见）：换行/刷新会丢失填写内容，建议直接访问线上地址。';
  } else if (had){
    const src = state.__loadFrom === 'final' ? '定稿方案' : '上次的自动存档';
    el.innerHTML = `✓ 已自动恢复<b>${src}</b>（学校、校排、分数、12 个志愿、走读勾选）` + (state.__loadNote || '') + '。';
  } else {
    el.innerHTML = '本地存储可用，但没找到上次的记录——<b>本地存储按网址隔离</b>：file:// 打开和线上 https 地址是两套存储，互不相通。';
  }
})();
document.getElementById('bver').textContent = BUILD;
const _vb = document.getElementById('verBadge');
if (_vb) _vb.textContent = 'v' + BUILD;
</script>
</body>
</html>
"""

import datetime
BUILD_ID = datetime.datetime.now().strftime("%Y%m%d-%H%M")

out_html = (HTML.replace("__DATA__", DATA).replace("__PROF__", PROF)
                .replace("__BUILD__", BUILD_ID).replace("__BUILD_ID__", BUILD_ID)
                .replace("__FACTS__", _FACTS_JS).replace("__LIYONG__", _LIYONG_JS).replace("__IND26__", _IND26_JS).replace("__IND25__", _IND25_JS).replace("__IND25T__", _IND25T_JS))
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
