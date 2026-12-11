/* Tìm câu hỏi trong bộ đề (11/12/2026, giống app Khách sạn) — tab Đề thi.
   Gõ tiếng Nhật (chữ Hán / かな / カタカナ) hoặc tiếng Việt (có dấu hay không dấu) → ra câu ở đề nào, bấm "Làm câu này" mở đúng câu (chế độ luyện tập).
   Dùng chung bản chính + bản dùng thử (đề khoá ở bản dùng thử không còn câu hỏi nên tự không hiện). auth.js chèn SEARCH_TAG. */
(function () {
  var D = document, G = { idx: null, t: null };
  function E() { try { return EXAMS; } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) {
    s = String(s == null ? '' : s).normalize('NFKC').toLowerCase();
    s = s.replace(/[ァ-ヶ]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x60); });
    return s.replace(/\s+/g, ' ');
  }
  function flat(s) { return norm(s).normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd'); }
  /* 漢字[かな] → bản chữ Hán + bản cách đọc */
  function kan(s) { return String(s == null ? '' : s).replace(/\[[^\]]*\]/g, '').replace(/\*\*/g, ''); }
  function yomi(s) { return String(s == null ? '' : s).replace(/[一-龯々〆〇ヵヶ]+\[([^\]]+)\]/g, '$1').replace(/\*\*/g, ''); }
  function both(s) { return kan(s) + ' ' + yomi(s); }
  function fu(s) {
    s = esc(s);
    try { if (typeof furi === 'function') return furi(s); } catch (e) { }
    return s.replace(/([一-龯々〆〇ヵヶ]+)\[([^\]]+)\]/g, '<ruby>$1<rt>$2</rt></ruby>');
  }
  function build() {
    var L = [], X = E(); if (!X) return L;
    Object.keys(X).forEach(function (key) {
      var e = X[key]; if (!e || !e.questions || !e.questions.length) return;
      e.questions.forEach(function (q, k) {
        var h = both(q.jp) + ' ' + (q.vn || '');
        var o = (q.opts || []).map(function (x) { return both(x.jp) + ' ' + (x.vn || ''); }).join(' / ');
        var t = h + ' ' + o + ' ' + both(q.ejp) + ' ' + (q.evi || '') + ' ' + both(q.note) + ' ' + both(q.vocab);
        L.push({ key: key, k: k, n: norm(t), f: flat(t), hn: norm(h), hf: flat(h) });
      });
    });
    return L;
  }
  function mark(s, q) {
    s = esc(s); if (!q) return s;
    try { return s.replace(new RegExp('(' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>'); } catch (e) { return s; }
  }
  function ansHtml(q) {
    var ks = String(q.ans || '').split(/[,\s・]+/).filter(Boolean), op = q.opts || [];
    var pre = q.type === 'order' ? '<b>Thứ tự đúng:</b> ' + esc(ks.join(' → ').toUpperCase()) + '<br>' : '';
    return pre + ks.map(function (a, i) {
      var x = op.filter(function (o) { return o.k === a; })[0] || {};
      return '<b>' + (q.type === 'order' ? (i + 1) + '. ' : '') + esc(a.toUpperCase()) + '.</b> ' + (x.jp ? '<span class="jp">' + fu(x.jp) + '</span> ' : '') + (x.vn ? '<span class="gks-v">' + esc(x.vn) + '</span>' : (x.img != null ? '<span class="gks-v">(ảnh)</span>' : ''));
    }).join('<br>');
  }
  function run() {
    var inp = D.getElementById('gksIn'), out = D.getElementById('gksOut'), raw = (inp.value || '').trim();
    if (!raw) { out.innerHTML = ''; out.hidden = true; return; }
    if (!G.idx) G.idx = build();
    out.hidden = false;
    if (!/[^\x00-\x7f]/.test(raw) && raw.length < 2) { out.innerHTML = '<p class="gks-no">Gõ thêm chữ nữa nhé…</p>'; return; }
    var q = norm(raw), qf = flat(raw), B = [[], [], [], []];
    G.idx.forEach(function (r) {
      if (r.hn.indexOf(q) >= 0) B[0].push(r); else if (r.n.indexOf(q) >= 0) B[1].push(r);
      else if (r.hf.indexOf(qf) >= 0) B[2].push(r); else if (r.f.indexOf(qf) >= 0) B[3].push(r);
    });
    var all = B[0].concat(B[1], B[2], B[3]), sets = {}, X = E();
    all.forEach(function (r) { sets[r.key] = 1; });
    var head = all.length
      ? '<p class="gks-sum">Tìm thấy <b>' + all.length + '</b> câu trong <b>' + Object.keys(sets).length + '</b> đề' + (all.length > 60 ? ' · hiện 60 câu đầu' : '') + '</p>'
      : '<p class="gks-no">Không thấy câu nào có “' + esc(raw) + '”.' + (window.__GWM === null || /\/trial/.test(location.pathname) ? ' Bản dùng thử chỉ tìm trong các đề đang mở.' : '') + '</p>';
    out.innerHTML = head + all.slice(0, 60).map(function (r) {
      var e = X[r.key], x = e.questions[r.k];
      return '<div class="gks-it"><div class="gks-hd"><span class="gks-tag">Đề ' + esc(e.no) + ' · Câu ' + (r.k + 1) + (x.sec ? ' · ' + esc(x.sec) : '') + '</span>'
        + '<button type="button" class="gks-go" data-gks="' + esc(r.key) + ',' + r.k + '">Làm câu này ↗</button></div>'
        + '<div class="gks-q jp">' + fu(x.jp) + '</div>'
        + (x.vn ? '<div class="gks-v">' + mark(x.vn, raw) + '</div>' : '')
        + '<details class="gks-d"><summary>Xem đáp án</summary><div class="gks-a">' + ansHtml(x) + '</div>'
        + (x.evi ? '<div class="gks-e">' + esc(x.evi) + '</div>' : '') + (x.ref ? '<div class="gks-e gks-ref">' + esc(x.ref) + '</div>' : '')
        + '</details></div>';
    }).join('');
  }
  function open(key, k) {
    try {
      var no = isNaN(+key) ? key : +key;
      openExam(no, 'prac'); S.instant = true; startExam();
      S.i = Math.min(k, S.qs.length - 1); drawQ();
    } catch (e) { }
  }
  var CSS = '.gks{margin:0 0 18px;max-width:1100px}'
    + '.gks-bar{display:flex;align-items:center;gap:10px;padding:6px 8px 6px 16px;border:1px solid #dde6ee;border-radius:99px;background:#fff;box-shadow:0 8px 22px -16px rgba(13,58,99,.45);cursor:text}'
    + '.gks-bar:focus-within{border-color:#0d5a8c;box-shadow:0 0 0 3px rgba(13,90,140,.12)}'
    + '.gks-bar svg{width:20px;height:20px;flex:none;color:#5b6f80}'
    + '.gks-bar input{flex:1;min-width:0;border:0;outline:0;background:transparent;font:inherit;font-size:15px;padding:8px 0;color:#0d2b40}'
    + '.gks-bar input::-webkit-search-cancel-button{display:none}'
    + '.gks-x{flex:none;width:32px;height:32px;border:0;border-radius:50%;background:#eef4f9;color:#2c4a60;cursor:pointer}'
    + '.gks-out{margin-top:12px;display:flex;flex-direction:column;gap:10px;max-height:70vh;overflow-y:auto;padding:2px}'
    + '.gks-sum,.gks-no{margin:0;font-size:13.5px;color:#5b6f80}'
    + '.gks-it{background:#fff;border:1px solid #dde6ee;border-radius:18px;padding:12px 14px}'
    + '.gks-hd{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:6px}'
    + '.gks-tag{font-size:12px;font-weight:600;color:#0d5a8c;background:#eef4f9;border-radius:99px;padding:3px 10px}'
    + '.gks-go{flex:none;border:0;border-radius:99px;background:#0d3a63;color:#fff;font:inherit;font-size:12.5px;padding:6px 12px;cursor:pointer}'
    + '.gks-q{font-size:16px;line-height:1.9;color:#0d2b40}'
    + '.gks-v{font-size:13.5px;color:#2c4a60;line-height:1.5}'
    + '.gks-v mark{background:#ffe48a;color:inherit;border-radius:3px;padding:0 1px}'
    + '.gks-d{margin-top:6px}.gks-d summary{cursor:pointer;font-size:13px;color:#0d5a8c;font-weight:600}'
    + '.gks-a{margin-top:6px;padding:8px 10px;border-radius:12px;background:#ecf8f0;line-height:1.8}'
    + '.gks-e{margin-top:6px;font-size:13px;color:#3a4a58;line-height:1.55}.gks-ref{color:#7a8894;font-size:12px}'
    + 'html.th-or .gks-bar,html.th-or .gks-it,html.th-or .gks-go{font-family:"Lexend","Quicksand",sans-serif}'
    + '@media (max-width:760px){.gks-bar input{font-size:14px}.gks-q{font-size:15px}}';
  function ins() {
    var g = D.getElementById('exgrid'); if (!g || D.getElementById('gksBox')) return;
    var st = D.createElement('style'); st.textContent = CSS; D.head.appendChild(st);
    var b = D.createElement('div'); b.className = 'gks'; b.id = 'gksBox';
    b.innerHTML = '<label class="gks-bar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
      + '<input id="gksIn" type="search" autocomplete="off" placeholder="Tìm câu hỏi: gõ tiếng Nhật hoặc tiếng Việt (vd: モップ, chất tẩy)…">'
      + '<button type="button" class="gks-x" aria-label="Xoá">✕</button></label><div class="gks-out" id="gksOut" hidden></div>';
    g.parentNode.insertBefore(b, g);
    var inp = b.querySelector('input');
    inp.addEventListener('input', function () { clearTimeout(G.t); G.t = setTimeout(run, 180); });
    inp.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') { inp.value = ''; run(); } });
    b.querySelector('.gks-x').onclick = function (ev) { ev.preventDefault(); inp.value = ''; run(); inp.focus(); };
    b.addEventListener('click', function (ev) {
      var t = ev.target.closest && ev.target.closest('[data-gks]'); if (!t) return;
      ev.preventDefault(); ev.stopPropagation(); var p = t.getAttribute('data-gks').split(','); open(p[0], +p[1]);
    });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', ins); else ins();
})();
