# -*- coding: utf-8 -*-
"""志愿参谋 · 发布前回归脚本

用法：
    python qa.py            # 构建 + 全量回归
    python qa.py --no-build # 不重新构建，直接测当前 app.html
    python qa.py --quick    # 只跑结构扫描（跳过 100 所详情页）

覆盖：
  1. 构建与语法（build_app.py / node --check）
  2. 版本号一致（app.html 的 BUILD 与 index.html 的 EXPECTED）
  3. 志愿结构（6 校 × 2 类 × 逐分）：12 志愿、无倒挂、无重复、指标双填、配比同源、⑤⑧ 行数
  4. 上修方向（各校 3 档位次，不允许出现「下修」）
  5. 学校详情页（100 所逐个 showProfile，捕获 window.onerror）
  6. 食宿事实表完整性（100 所、取值合法性、评分有值）
  7. 已填报学校对比弹层（12/13 行、11 列、住宿房型、26 分）
  8. 存档往返（学校/校排/分数/志愿/走读）
"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

PROBE = r"""
<script>
(function(){
  window.__err = null;
  window.onerror = function(m, s, l, c){ window.__err = (m + ' @' + l + ':' + c); };
  function wait(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  window.addEventListener('load', function(){ setTimeout(async function(){
    const out = { sweep: { n: 0, bad: [] }, uptune: { n: 0, bad: [] },
                  prof: { n: 0, bad: [] }, facts: {}, boot: null, err: undefined, fatal: null };
    try {
    const SCH = ['海湾中学','宝安中学','宝一外','宝中外','南外文华','南实南海'];
    const ALL = DATA.map(function(r){ return r[0]; });

    // ---- 1. 志愿结构扫描 ----
    for (const cat of ['AC','D']){
      document.querySelector('[data-cat="'+cat+'"]').click();
      await wait(320);
      for (const v of SCH){
        document.getElementById('school').value = v;
        setSchool(v);
        await wait(260);
        const size = +document.getElementById('size').value;
        for (let sc = 630; sc >= 448; sc -= 10){
          setEst(String(sc)); recommendAll(); out.sweep.n++;
          const k = v + '/' + cat + '/' + sc;
          if (state.vols.length !== 12) out.sweep.bad.push(k + ':志愿数=' + state.vols.length);
          for (let i = 1; i < state.vols.length; i++)
            if (state.vols[i-1][2] < state.vols[i][2]) { out.sweep.bad.push(k + ':倒挂'); break; }
          if (new Set(state.vols.map(function(x){return x[0];})).size !== 12) out.sweep.bad.push(k + ':重复');
          if (state.ind && !state.vols.some(function(x){ return x[0] === state.ind[0]; })) out.sweep.bad.push(k + ':未双填');
          if (state.rank > size) out.sweep.bad.push(k + ':校排超人数');
          if (/undefined|NaN/.test(document.body.innerText)) out.sweep.bad.push(k + ':文本含undefined/NaN');
          const m4 = document.getElementById('cnt').innerText.match(/冲 (\d+) 稳 (\d+) 保 (\d+) 兜 (\d+)/);
          const m6 = document.getElementById('checks').innerText.replace(/\s+/g,' ')
                       .match(/冲 (\d+)\/\d+ · 稳 (\d+)\/\d+ · 保 (\d+)\/\d+ · 兜 (\d+)\/\d+/);
          if (m4 && m6 && m4.slice(1).join() !== m6.slice(1).join()) out.sweep.bad.push(k + ':配比不同源');
          const gainRows = document.querySelectorAll('#gain tr').length;
          if (gainRows !== 12) out.sweep.bad.push(k + ':⑤行数=' + gainRows);
          const simRows = document.querySelectorAll('#simTb tr').length;
          if (simRows !== 12) out.sweep.bad.push(k + ':⑧行数=' + simRows);
        }
      }
    }

    // ---- 2. 上修方向 ----
    for (const v of SCH){
      document.getElementById('school').value = v; setSchool(v);
      await wait(240);
      const size = +document.getElementById('size').value;
      for (const pct of [0.05, 0.2, 0.5]){
        const rk = Math.max(1, Math.round(size * pct));
        document.getElementById('rank').value = rk; setRank(rk);
        await wait(280); out.uptune.n++;
        const tip = (document.getElementById('kAdjTip') || {}).innerText || '';
        if (tip.indexOf('下修') >= 0) out.uptune.bad.push(v + '@' + pct + ':出现下修');
      }
    }

    // ---- 3. 详情页（100 所）----
    if (!window.__QUICK__) {
      for (const n of ALL){
        try {
          showProfile(n); out.prof.n++;
          if (/undefined|NaN/.test(document.body.innerText)) out.prof.bad.push(n + ':文本');
        } catch(e) { out.prof.bad.push(n + ': ' + e.message); }
      }
    }

    // ---- 4. 事实表 ----
    let noFacts = 0; const badVal = [];
    for (const r of DATA){
      const f = FACTS[r[0]];
      if (!f){ noFacts++; continue; }
      if (f.bath != null && [1,2,3].indexOf(f.bath) < 0) badVal.push(r[0] + '.bath');
      if (f.variety != null && [1,2,3].indexOf(f.variety) < 0) badVal.push(r[0] + '.variety');
      if (f.new != null && [0,1,2].indexOf(f.new) < 0) badVal.push(r[0] + '.new');
      if (f.ctN != null && (f.ctN < 1 || f.ctN > 12)) badVal.push(r[0] + '.ctN');
      if (f.beds != null && (f.beds < 2 || f.beds > 16)) badVal.push(r[0] + '.beds');
    }
    const ds = DATA.map(function(r){ return dormScore(r[0]); }).filter(Boolean).map(function(x){ return x.score; });
    const cs = DATA.map(function(r){ return ctScore(r[0]); }).filter(Boolean).map(function(x){ return x.score; });
    out.facts = { total: Object.keys(FACTS).length, noFacts: noFacts, badVal: badVal.slice(0, 8),
                  dormN: ds.length, dormMin: ds.length ? Math.min.apply(null, ds) : null,
                  dormMax: ds.length ? Math.max.apply(null, ds) : null,
                  ctN2: cs.length, ctMin: cs.length ? Math.min.apply(null, cs) : null,
                  ctMax: cs.length ? Math.max.apply(null, cs) : null };

    // ---- 4b. 已填报学校对比弹层 ----
    out.plan = { rows: 0, bad: [] };
    try {
      openPlanData();
      const trs = document.querySelectorAll('#planBody tbody tr');
      out.plan.rows = trs.length;
      if (trs.length !== 12 && trs.length !== 13)
        out.plan.bad.push('行数=' + trs.length);
      trs.forEach(function(tr, i){
        const tds = Array.prototype.map.call(tr.children, function(td){
          return td.innerText.replace(/\s+/g, ' ').trim();
        });
        if (tds.length !== 11) out.plan.bad.push('第' + (i+1) + '行列数=' + tds.length);
        if (!/人间|走读/.test(tds[8])) out.plan.bad.push('第' + (i+1) + '行住宿无房型');
        if (!tds[3] || tds[3] === '—') out.plan.bad.push('第' + (i+1) + '行无 26 分');
      });
      if (/undefined|NaN/.test(document.getElementById('planBody').innerText))
        out.plan.bad.push('表格含 undefined/NaN');
      closePlanData();
      if (document.getElementById('planModal').classList.contains('on'))
        out.plan.bad.push('关闭失败');
    } catch(e) { out.plan.bad.push('异常: ' + e.message); }

    // ---- 5. 存档往返 ----
    try {
      document.getElementById('school').value = '南外文华'; setSchool('南外文华');
      await wait(300);
      document.getElementById('rank').value = 66; setRank(66);
      await wait(300);
      const hasWalk = typeof state.walk !== 'undefined';
      if (hasWalk) state.walk = new Set([2, 5]);
      saveFinal();
      const snap = function(){
        return { s: state.school, r: state.rank,
                 v: (state.vols || []).map(function(x){return x[0];}).join(),
                 w: hasWalk ? Array.from(state.walk).sort().join() : '' };
      };
      const before = snap();
      state.vols = []; state.school = '海湾中学';
      if (hasWalk) state.walk = new Set();
      const ok = load();
      out.boot = { ok: !!ok, same: JSON.stringify(before) === JSON.stringify(snap()) };
    } catch(e) { out.boot = { ok: false, same: false, error: e.message }; }

    } catch(e) { out.fatal = (e && e.message) ? e.message : String(e); }

    // ---- 6. 新功能 ----
    out.feat = { bad: [], n: 0 };
    try {
      const sz = document.getElementById('baseSel');
      out.feat.dropdown = sz ? sz.options.length : 0; out.feat.n++;
      if (out.feat.dropdown < 50) out.feat.bad.push('下拉选项=' + out.feat.dropdown);
      if (sz){
        sz.value = '深中'; onBaseSel(); out.feat.n++;
        if (!document.querySelector('#baseInline h3')) out.feat.bad.push('单校画像未展开');
        state.cmp = ['深中','深实验']; state.showCmp = true;
        renderCmpChips(); renderCmpInline(); out.feat.n++;
        const nrows = document.querySelectorAll('#cmpInline tbody tr').length;
        if (nrows !== 15) out.feat.bad.push('对比维度=' + nrows);
      }
      openLiyong(); out.feat.n++;
      const lm = document.getElementById('lyModal');
      if (!lm.classList.contains('on')) out.feat.bad.push('指标弹层未打开');
      const lr = document.querySelectorAll('#lyBody tbody tr').length;
      if (lr !== 95) out.feat.bad.push('指标弹层行数=' + lr);
      closeLiyong(); out.feat.n++;
      if (lm.classList.contains('on')) out.feat.bad.push('指标弹层关不掉');
      const dl = document.getElementById('deadlineBar');
      out.feat.n++;
      if (!dl || dl.innerText.indexOf('距中考') < 0) out.feat.bad.push('倒计时');
      // 2023 高亮
      const hl = document.querySelectorAll('#cmpInline span[style*="--pri"]').length;
      out.feat.n++;
      if (hl < 2) out.feat.bad.push('2023 高亮缺失=' + hl);
      // 定稿带 cmp
      state.cmp = ['深中','宝安中学']; saveFinal(); out.feat.n++;
      state.cmp = []; load();
      if ((state.cmp || []).join() !== '深中,宝安中学') out.feat.bad.push('定稿未存 cmp=' + (state.cmp||[]).join());
      // 加权明细
      out.feat.n++;
      if (!document.getElementById('pickTrace') ||
          !document.getElementById('pickTrace').innerText.trim()) out.feat.bad.push('加权明细为空');
    } catch(e){ out.feat.bad.push('异常 ' + e.message); }

    out.err = window.__err;
    const pre = document.createElement('pre');
    pre.textContent = '@@' + JSON.stringify(out) + '@@';
    document.body.appendChild(pre);
  }, 1200); });
})();
</script>
"""


def run(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", **kw)


def main():
    args = sys.argv[1:]
    quick = "--quick" in args
    do_build = "--no-build" not in args
    fails = []
    notes = []

    print("=" * 60)
    print("志愿参谋 · 发布前回归" + ("（quick）" if quick else ""))
    print("=" * 60)

    # 1. 构建
    if do_build:
        r = run([PY, "build_app.py"])
        if r.returncode != 0:
            print("[FAIL] 构建失败")
            print(r.stdout[-2000:]); print(r.stderr[-2000:])
            return 1
        print("[OK]   构建完成：" + (r.stdout.strip().splitlines() or [""])[-1][:90])
    else:
        print("[--]   跳过构建")

    # 2. 语法
    if os.path.exists(os.path.join(ROOT, "_check_js.py")):
        r = run([PY, "_check_js.py"])
        if r.returncode != 0:
            fails.append("JS 语法检查失败")
            print("[FAIL] JS 语法\n" + (r.stdout + r.stderr)[-1500:])
        else:
            print("[OK]   JS 语法")
    else:
        notes.append("未找到 _check_js.py，跳过语法检查")

    # 3. 版本一致
    app = io.open(os.path.join(ROOT, "app.html"), encoding="utf-8").read()
    idx = io.open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    mb = re.search(r'const BUILD = "([^"]+)"', app)
    me = re.search(r'EXPECTED = "([^"]+)"', idx)
    if not mb or not me:
        fails.append("读不到版本号")
        print("[FAIL] 版本号读取失败")
    elif mb.group(1) != me.group(1):
        fails.append("版本号不一致 app=%s index=%s" % (mb.group(1), me.group(1)))
        print("[FAIL] 版本号不一致：%s vs %s" % (mb.group(1), me.group(1)))
    else:
        print("[OK]   版本号一致 v" + mb.group(1))

    # 3b. 函数完整性（防止整段替换误删函数）
    fn_bad = []
    js_code = "\n".join(re.findall(r"<script>(.*?)</script>", app, re.S))
    defined = set(re.findall(r"function\s+([A-Za-z_$][\w$]*)\s*\(", js_code))
    defined |= set(re.findall(r"(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function|\()", js_code))
    # 关键函数白名单：删掉任何一个都会让页面静默失效
    CRITICAL = ["render", "recommendAll", "setEst", "setSchool", "setRank", "setCat",
                "showProfile", "openPlanData", "closePlanData", "saveFinal", "load",
                "indCandidates", "pickIndicator", "indMaxDiscount", "indBands", "scoreBandIndex",
                "renderInd", "renderChecks", "renderGain", "renderSupply", "renderTierGuide",
                "renderDeadline", "openLiyong", "closeLiyong"]
    miss_critical = [c for c in CRITICAL if c not in defined]
    # onClick/oninput 里调用的函数必须在 JS 里定义
    handlers = " ".join(re.findall(r'on(?:click|input|change|keyup)\s*=\s*"([^"]*)"', app))
    BUILTIN = {"if", "setTimeout", "parseInt", "parseFloat", "String", "Number", "Array",
               "Object", "JSON", "Math", "alert", "confirm", "location", "window", "document"}
    used = set(re.findall(r"(?<![.\w$])([A-Za-z_$][\w$]*)\s*\(", handlers))
    miss_handler = sorted(u for u in used if u not in defined and u not in BUILTIN)
    # 与上一个提交比对：HEAD 有的函数不允许凭空消失
    miss_head = []
    REMOVED_OK = {"addCmpFromSel", "openCmpTable", "closeCmpTable", "toggleLiyong",
                  "renderLiyong", "renderLiyongLocal", "backToPicker",
                  "copyCmpTable", "showCopyBox"}
    try:
        r = run(["git", "show", "HEAD:build_app.py"])
        if r.returncode == 0:
            old_fns = set(re.findall(r"function\s+([A-Za-z_$][\w$]*)\s*\(", r.stdout))
            cur_src = io.open(os.path.join(ROOT, "build_app.py"), encoding="utf-8").read()
            ui_path = os.path.join(ROOT, "app_ui.js")
            if os.path.exists(ui_path):
                cur_src += io.open(ui_path, encoding="utf-8").read()
            miss_head = sorted(f for f in (old_fns - set(re.findall(r"function\s+([A-Za-z_$][\w$]*)\s*\(", cur_src))) if f not in REMOVED_OK)
    except Exception:
        pass
    if miss_critical:
        fn_bad.append("关键函数缺失：" + ", ".join(miss_critical))
    if miss_handler:
        fn_bad.append("onclick 调用了未定义函数：" + ", ".join(miss_handler[:8]))
    if miss_head:
        fn_bad.append("与上个提交相比少了函数：" + ", ".join(miss_head[:8]))
    if fn_bad:
        fails.extend(fn_bad)
        print("[FAIL] 函数完整性")
        for x in fn_bad:
            print("        · " + x)
    else:
        print("[OK]   函数完整性（关键 %d 个 · handler %d 个 · 与 HEAD 一致）"
              % (len(CRITICAL), len(used)))

    # 4. 浏览器回归
    flag = "<script>window.__QUICK__=%s;</script>" % ("true" if quick else "false")
    probe = app.replace("</body>", flag + PROBE + "</body>")
    tmp = os.path.join(ROOT, "_qa_probe.html")
    io.open(tmp, "w", encoding="utf-8").write(probe)
    try:
        r = subprocess.run([EDGE, "--headless=new", "--disable-gpu",
                            "--virtual-time-budget=300000", "--dump-dom",
                            "file:///" + tmp.replace("\\", "/")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        dom = r.stdout or ""
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass

    m = re.search(r"@@(\{.*?\})@@", dom, re.S)
    if not m:
        fails.append("回归探针没有返回结果（页面可能崩溃）")
        print("[FAIL] 探针无返回；DOM 尾部：")
        print(dom[-800:])
        return report(fails, notes)

    d = json.loads(m.group(1))

    if d.get("fatal"):
        fails.append("探针中途异常：" + str(d["fatal"]))
        print("[FAIL] 探针中途异常：" + str(d["fatal"]))

    def line(tag, bad, total, label):
        if bad:
            fails.append("%s：%d 个问题" % (label, len(bad)))
            print("[FAIL] %s %d/%d 有问题" % (label, len(bad), total))
            for x in bad[:6]:
                print("        · " + str(x))
        else:
            print("[OK]   %s %d 项" % (label, total))

    line("", d["sweep"]["bad"], d["sweep"]["n"], "志愿结构扫描")
    line("", d["uptune"]["bad"], d["uptune"]["n"], "上修方向")
    ft = d.get("feat") or {"bad": ["未执行"], "n": 0}
    line("", ft["bad"], ft["n"], "新功能（概况/对比/指标弹层/倒计时/2023高亮/定稿cmp/加权明细）")
    if not quick:
        line("", d["prof"]["bad"], d["prof"]["n"], "学校详情页")

    pl = d.get("plan") or {"rows": 0, "bad": ["未执行"]}
    line("", pl["bad"], pl["rows"], "已填报学校对比弹层")

    f = d.get("facts") or {}
    fb = []
    if not f:
        fb.append("未采集到事实表数据")
    if f.get("noFacts"): fb.append("无事实记录 %d 所" % f["noFacts"])
    if f.get("badVal"): fb.append("非法取值 %s" % f["badVal"])
    if f.get("total") and f.get("dormN") != f["total"]: fb.append("宿舍评分覆盖 %d/%d" % (f["dormN"], f["total"]))
    if f.get("total") and f.get("ctN2") != f["total"]: fb.append("食堂评分覆盖 %d/%d" % (f["ctN2"], f["total"]))
    line("", fb, f.get("total") or 0, "食宿事实表")

    b = d.get("boot") or {}
    if not b.get("ok") or not b.get("same"):
        fails.append("存档往返不一致")
        print("[FAIL] 存档往返：%s" % json.dumps(b, ensure_ascii=False))
    else:
        print("[OK]   存档往返（学校/校排/分数/志愿/走读）")

    if d.get("err"):
        fails.append("运行时错误：" + str(d["err"]))
        print("[FAIL] window.onerror：" + str(d["err"]))

    return report(fails, notes, d)


def report(fails, notes, d=None):
    print("-" * 60)
    if d:
        print("小结：结构 %d 项 / 上修 %d 项 / 详情 %d 所 / 事实 %d 所"
              % (d["sweep"]["n"], d["uptune"]["n"], d["prof"]["n"], (d.get("facts") or {}).get("total") or 0))
        fa = d.get("facts") or {}
        if fa.get("dormMin") is not None:
            print("      宿舍分 %s–%s ｜ 食堂分 %s–%s"
                  % (fa["dormMin"], fa["dormMax"], fa["ctMin"], fa["ctMax"]))
    for n in notes:
        print("[NOTE] " + n)
    if fails:
        print("结论：FAIL（%d 项）" % len(fails))
        for x in fails:
            print("   - " + x)
        return 1
    print("结论：PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
