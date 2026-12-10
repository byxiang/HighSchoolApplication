/**
 * 视图数据层：把模型层算好的状态，转换成 WXML 可直接渲染的纯数据结构。
 * 说明：模型层内部已把每张卡片渲染成 HTML 写进虚拟 DOM，
 *      这里用轻量解析把它还原成数组，保证文字与 H5 版逐字一致。
 */

function strip(html) {
  return String(html || '')
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/<\/(div|p|tr|li)>/gi, '\n')
    .replace(/<[^>]+>/g, '')
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ')
    .replace(/[ \t]+\n/g, '\n')
    .replace(/\n{2,}/g, '\n')
    .trim();
}

function parsePcells(html) {
  const out = [];
  const re = /<div class="pcell"><div class="k">([\s\S]*?)<\/div><div class="v">([\s\S]*?)<\/div><\/div>/g;
  let m;
  while ((m = re.exec(html))) out.push({ k: strip(m[1]), v: strip(m[2]) });
  return out;
}

function parseProws(html) {
  const out = [];
  const re = /<div class="prow2"><span class="c3"[^>]*>([\s\S]*?)<\/span><span[^>]*>([\s\S]*?)<\/span><\/div>/g;
  let m;
  while ((m = re.exec(html))) out.push({ k: strip(m[1]), v: strip(m[2]) });
  return out;
}

function parseSections(html) {
  const secs = [];
  const parts = html.split(/<div class="psec">/).slice(1);
  parts.forEach(p => {
    const t = p.indexOf('</div>');
    const title = strip(p.slice(0, t));
    const body = p.slice(t);
    secs.push({
      title,
      cells: parsePcells(body),
      rows: parseProws(body),
      text: parsePcells(body).length || parseProws(body).length ? '' : strip(body)
    });
  });
  return secs;
}

function parseChecks(html) {
  const rows = [];
  const blocks = html.split('<div class="chk-row"').slice(1);
  blocks.forEach((b) => {
    const okM = b.match(/dot (ok|no2)/);
    if (!okM) return;
    const ok = okM[1] === 'ok';
    const inner = b.slice(b.indexOf('</span>') + 7);
    const metaI = inner.indexOf('<span class="meta"');
    let title, desc = '';
    if (metaI >= 0) {
      title = strip(inner.slice(0, metaI));
      desc = strip(inner.slice(metaI));
    } else {
      title = strip(inner);
    }
    rows.push({ ok, icon: ok ? '✓' : '!', title, desc });
  });
  const okN = rows.filter(r => r.ok).length;
  const badN = rows.length - okN;
  return {
    summary: badN === 0 ? `${okN} 项全部通过` : `${okN} 项通过 · ${badN} 项需要注意`,
    okN, badN, rows
  };
}

function parseWarns(html) {
  if (!html) return [];
  return html.split(/<div class="warnbar"[^>]*>/).slice(1).map(x => strip(x));
}

function parseTable(html) {
  const heads = [];
  const thRe = /<th[^>]*>([\s\S]*?)<\/th>/g;
  let m;
  while ((m = thRe.exec(html))) heads.push(strip(m[1]));
  const rows = [];
  const trRe = /<tr>([\s\S]*?)<\/tr>/g;
  while ((m = trRe.exec(html))) {
    const tds = [];
    const tdRe = /<td[^>]*>([\s\S]*?)<\/td>/g;
    let t;
    while ((t = tdRe.exec(m[1]))) tds.push(strip(t[1]));
    if (tds.length) rows.push(tds);
  }
  return { heads, rows };
}

/** 组装 12 个志愿的展示数据 */
function buildVols(M) {
  const st = M.state;
  const out = [];
  st.vols.forEach((v, i) => {
    const on = st.walk.has(i);
    const useWalk = on && v[3];
    const line = useWalk ? v[3] : v[2];
    const diff = st.est - line;
    const tag = M.tagOf(st.est - M.effLineOf(i));
    const noSplit = (v[20] || 0) === 0;
    out.push({
      idx: i,
      no: i + 1,
      name: v[0],
      line,
      lineLabel: useWalk ? '走读' : '住宿',
      diff,
      diffTxt: (diff > 0 ? '+' : '') + diff,
      diffColor: diff < 0 ? '#F6484F' : diff === 0 ? '#B45309' : '#0FA97B',
      tag,
      cls: M.clsOf(tag),
      walkOn: on,
      hasWalk: !!v[3],
      walkLine: v[3] || 0,
      walkGap: v[3] ? v[2] - v[3] : 0,
      allWalk: !!v[3] && v[3] === v[2],
      reach: M.walkReach(v[0]),
      rent: !!st.rent && !M.walkNear(v[0]),
      acLine: v[2],
      acWalk: v[3] || 0,
      catPlan: noSplit ? (v[19] || 0) : (st.cat === 'D' ? (v[20] || 0) : (v[19] || 0)),
      planLabel: noSplit ? '不限' : (st.cat === 'D' ? 'D 类' : 'AC 类'),
      noSplit,
      wr: v[3] ? (M.wrOf(i) * 100).toFixed(1) : null,
      wrEst: !!v[3] && !v[4],
      r26: v[17] || '—',
      r25: v[18] || '—',
      isVoc: M.isVoc(v[0])
    });
  });
  return out;
}

function buildView(M) {
  const st = M.state;
  const tier = M.tierOf(st.rank / st.size);
  const P = M.PROF;

  const checks = parseChecks(M.getHTML('checks'));
  const warns = parseWarns(M.getHTML('planWarn'));
  const gainTable = parseTable(M.getHTML('gain'));
  const gain = { heads: ['志愿', '学校', '走读占比', '勾了多赚', '通勤'], rows: gainTable.rows };
  const guide = parseSections(M.getHTML('tierGuide'));
  const supHTML = M.getHTML('supBox');
  const supCells = parsePcells(supHTML);
  const supNoteM = supHTML.match(/<div class="sim">([\s\S]*?)<\/div>/);
  const supply = {
    cells: supCells,
    note: supNoteM ? strip(supNoteM[1]) : ''
  };
  const supplyTable = parseTable(supHTML);

  const simText = strip(M.getHTML('sim') || '');
  const sim = simText ? simText.split('\n').filter(x => x.trim()) : [];

  // 指标生候选：控制线 ≤ 预估分的学校，按线降序取前 10
  const indCands = M.CUR
    .filter(r => (r[5] || 0) <= st.est && (r[6] || 0) > 0)
    .slice(0, 10)
    .map(r => ({ name: r[0], line: r[2], ctrl: r[5], quota: r[6] || 0,
                 sel: !!(st.ind && st.ind[0] === r[0]) }));

  const ind = st.ind ? {
    name: st.ind[0],
    line: st.ind[2],
    ctrl: st.ind[5] || 0,
    quota: st.ind[6] || 0,
    meta: M.getText('indMeta')
  } : null;

  return {
    cat: st.cat,
    catLabel: st.cat === 'D' ? 'D 类（非深户）' : 'AC 类（深户）',
    rank: st.rank,
    size: st.size,
    estRaw: st.estRaw,
    est: st.est,
    sigma: st.sigma,
    sigmaAuto: st.sigmaAuto !== false,
    shift: M.compShift(),
    range: (st.estRaw - st.sigma) + ' – ' + (st.estRaw + st.sigma),
    tier,
    tierRange: (M.TIERS[tier] || {}).range || '',
    pIn: M.getText('pIn'),
    pCity: M.getText('pCity'),
    cnt: M.getText('cnt'),
    walkTip: M.getText('walkTip'),
    vols: buildVols(M),
    ind,
    indCands,
    checks,
    warns,
    gain,
    guide,
    sim,
    supply,
    supplyTable,
    rent: !!st.rent,
    noVoc: !!st.noVoc,
    shiftOn: st.shiftOn !== false,
    kSchool: st.kSchool || 1.05
  };
}

module.exports = { buildView, buildVols, strip, parseTable, parseChecks, parseSections };
