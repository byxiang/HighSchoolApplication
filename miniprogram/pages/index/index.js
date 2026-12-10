const M = require('../../utils/model.js');
const V = require('../../utils/view.js');

const STORE_KEY = 'zk_plan';

Page({
  data: {
    v: null,
    sheet: null,     // { type: 'vol'|'ind', idx, q, list }
    simScore: '580',
    simResult: '',
    finalTip: '未保存定稿',
    showCustom: false,
    cName: '',
    cLine: '',
    cCtrl: ''
  },

  /* ================= 生命周期 ================= */
  onLoad() {
    M.initDefaults();
    M.setInput('rank', 1);
    M.setInput('size', 900);
    M.setInput('est', 600);
    M.setCat('AC');
    this.refresh();
    this.readFinalTip();
  },

  /* ================= 刷新 ================= */
  // 重排方案（用于改分数/排名/人数/类别）
  refresh() {
    M.recommendStable();
    const v = V.buildView(M);
    this.setData({ v });
  },
  // 只重渲染，不重排（用于手动微调：换学校、勾走读、调顺序、开关）
  refreshOnly() {
    if (M.render) M.render();
    const v = V.buildView(M);
    this.setData({ v });
  },

  /* ================= 输入 ================= */
  onRankInput(e) {
    const val = e.detail.value;
    M.setInput('rank', val);
    M.setRank(val);
    this.refresh();
  },
  onEstInput(e) {
    const val = e.detail.value;
    M.setInput('est', val);
    M.setEst(val);
    this.refresh();
  },
  onSizeInput(e) {
    const val = e.detail.value;
    M.setInput('size', val);
    if (M.setSize) M.setSize(val);
    this.refresh();
  },
  onSigmaInput(e) {
    M.setInput('sigma', e.detail.value);
    M.setSigma(e.detail.value);
    this.refreshOnly();
  },
  onCat(e) {
    const cat = e.currentTarget.dataset.cat;
    M.setCat(cat);
    this.refresh();
  },

  /* ================= 开关 ================= */
  toggleWalk(e) {
    const i = e.currentTarget.dataset.i;
    M.toggleWalk(i, e.detail.value);
    this.refresh();
  },
  onWalkTap(e) {
    const i = e.currentTarget.dataset.i;
    const on = M.state.walk.has(i);
    M.toggleWalk(i, !on);
    this.refreshOnly();
  },
  pickInd(e) {
    const name = e.currentTarget.dataset.name;
    M.openPicker('ind', 0);
    M.choose(name);
    this.refreshOnly();
  },
  moveUp(e) {
    M.move(e.currentTarget.dataset.i, -1);
    this.refreshOnly();
  },
  moveDown(e) {
    M.move(e.currentTarget.dataset.i, 1);
    this.refreshOnly();
  },
  toggleRent(e) {
    M.setInput('rent', e.detail.value);
    M.toggleRent(e.detail.value);
    this.refreshOnly();
  },
  toggleVoc(e) {
    M.setInput('noVoc', e.detail.value);
    M.toggleVoc(e.detail.value);
    this.refreshOnly();
  },
  toggleShift(e) {
    M.setInput('shiftOn', e.detail.value);
    M.toggleShift(e.detail.value);
    this.refreshOnly();
  },

  /* ================= 学校选择器 ================= */
  openPicker(e) {
    const idx = e.currentTarget.dataset.i;
    const type = e.currentTarget.dataset.type || 'vol';
    const list = M.CUR.map((r, i) => ({
      name: r[0],
      line: r[2],
      walk: r[3] || 0,
      voc: M.isVoc(r[0]),
      sel: type === 'ind'
        ? !!(M.state.ind && M.state.ind[0] === r[0])
        : !!(M.state.vols[idx] && M.state.vols[idx][0] === r[0])
    }));
    this.setData({ sheet: { type, idx, q: '', list } });
  },
  closeSheet() {
    this.setData({ sheet: null });
  },
  onSearch(e) {
    const q = (e.detail.value || '').trim();
    const base = M.CUR.map(r => ({
      name: r[0], line: r[2], walk: r[3] || 0, voc: M.isVoc(r[0]), sel: false
    })).filter(x => !q || x.name.indexOf(q) >= 0);
    const sheet = this.data.sheet;
    sheet.q = q;
    sheet.list = base;
    this.setData({ sheet });
  },
  pickSchool(e) {
    const name = e.currentTarget.dataset.name;
    const sheet = this.data.sheet;
    M.openPicker(sheet.type, sheet.idx);
    M.choose(name);
    this.setData({ sheet: null });
    this.refreshOnly();
  },

  /* ================= 定稿 ================= */
  saveFinal() {
    const st = M.state;
    const payload = {
      t: Date.now(),
      v: st.vols.map(x => x[0]),
      w: [...st.walk],
      ind: st.ind ? st.ind[0] : null,
      e: st.estRaw || st.est,
      r: st.rank,
      sz: st.size,
      cat: st.cat
    };
    try {
      wx.setStorageSync(STORE_KEY, payload);
      const d = new Date(payload.t);
      const hh = ('0' + d.getHours()).slice(-2);
      const mm = ('0' + d.getMinutes()).slice(-2);
      this.setData({
        finalTip: `定稿已保存：${payload.v.length} 个志愿 · 指标 ${payload.ind || '—'} · ${d.getMonth() + 1}/${d.getDate()} ${hh}:${mm}`
      });
      wx.showToast({ title: '已保存', icon: 'none' });
    } catch (err) {
      wx.showToast({ title: '保存失败', icon: 'none' });
    }
  },
  restoreFinal() {
    let raw = null;
    try { raw = wx.getStorageSync(STORE_KEY); } catch (e) { raw = null; }
    if (!raw || !raw.v) {
      wx.showToast({ title: '还没有保存过定稿', icon: 'none' });
      return;
    }
    const st = M.state;
    M.setCat(raw.cat || 'AC');
    if (raw.r) { M.setInput('rank', raw.r); }
    if (raw.sz) { M.setInput('size', raw.sz); }
    if (raw.e) { M.setInput('est', raw.e); }
    const rows = [];
    raw.v.forEach(n => {
      const r = M.CUR.find(x => x[0] === n);
      if (r) rows.push(r);
    });
    st.vols = rows;
    st.walk = new Set(raw.w || []);
    st.ind = raw.ind ? (M.CUR.find(x => x[0] === raw.ind) || null) : null;
    M.render && M.render();
    this.setData({ v: V.buildView(M) });
    this.readFinalTip();
    wx.showToast({ title: '已恢复', icon: 'none' });
  },
  readFinalTip() {
    let raw = null;
    try { raw = wx.getStorageSync(STORE_KEY); } catch (e) { raw = null; }
    if (!raw) return;
    const d = new Date(raw.t || Date.now());
    this.setData({
      finalTip: `已有定稿：${(raw.v || []).length} 个志愿 · ${d.getMonth() + 1}/${d.getDate()}`
    });
  },

  /* ================= 情景模拟 ================= */
  onSimInput(e) {
    const sc = e.detail.value;
    this.setData({ simScore: sc });
    const st = M.state;
    if (!/^\d{3}$/.test(sc) || !st.vols.length) { this.setData({ simResult: '' }); return; }
    const score = +sc;
    let hit = -1;
    for (let i = 0; i < st.vols.length; i++) {
      if (score >= M.effLineOf(i)) { hit = i; break; }
    }
    if (hit < 0) {
      this.setData({ simResult: `考到 ${score} 分：12 个平行志愿全部够不到线，会滑档到后续批次。` });
    } else {
      const v = st.vols[hit];
      const d = score - st.est;
      this.setData({
        simResult: `考到 ${score} 分（比预估${d >= 0 ? '高' : '低'} ${Math.abs(d)} 分）：录到第 ${hit + 1} 志愿 · ${v[0]}（该校线 ${M.effLineOf(hit)}）`
      });
    }
  },

  /* ================= 池外学校 ================= */
  toggleCustom() {
    this.setData({ showCustom: !this.data.showCustom });
  },
  onCustomInput(e) {
    const k = e.currentTarget.dataset.k;
    this.setData({ [k]: e.detail.value });
  },
  doAddCustom() {
    const { cName, cLine, cCtrl } = this.data;
    if (!cName || !cLine) {
      wx.showToast({ title: '请填校名和分数线', icon: 'none' });
      return;
    }
    M.setInput('cName', cName);
    M.setInput('cLine', cLine);
    M.setInput('cCtrl', cCtrl || '');
    M.insertCustom && M.insertCustom();
    this.setData({ showCustom: false, cName: '', cLine: '', cCtrl: '' });
    this.refresh();
  },

  /* ================= 画像 ================= */
  showProfile(e) {
    const name = e.currentTarget.dataset.name;
    const p = M.PROF[name] || {};
    const lines = [];
    if (p.y) lines.push(`建校：${p.y} 年`);
    if (p.d) lines.push(`所在区：${p.d}`);
    if (p.scale) lines.push(`规模：${p.scale}`);
    wx.showModal({
      title: name,
      content: [
        p.addr ? `地址：${p.addr}` : '',
        p.dorm ? `宿舍：${p.dorm}` : '',
        p.canteen ? `食堂：${p.canteen}` : '',
        p.gk ? `高考：${p.gk}` : '',
        lines.join('　')
      ].filter(Boolean).join('\n\n'),
      showCancel: false,
      confirmText: '知道了'
    });
  }
});
