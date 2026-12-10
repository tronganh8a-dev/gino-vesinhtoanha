/* Giao diện Orizon cho app Vệ sinh toà nhà (11/12/2026) — chép từ app Chế biến, nền loang xanh dương.
   Mặc định bật; ?giaodien=cu = giao diện cũ (nhớ localStorage gk_theme=cu), ?giaodien=moi = bật lại. */
(function () {
  var D = document, H = D.documentElement;
  try {
    var q = new URLSearchParams(location.search).get('giaodien');
    if (q === 'cu') localStorage.setItem('gk_theme', 'cu');
    if (q === 'moi') localStorage.removeItem('gk_theme');
    if (localStorage.getItem('gk_theme') === 'cu') return;
  } catch (e) {}
  H.classList.add('th-or');

  function tab(p) { var b = D.querySelector('#nav .tab[data-p="' + p + '"]'); if (b) b.click(); window.scrollTo(0, 0); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function txt(s) { var d = D.createElement('div'); d.innerHTML = s || ''; return d.textContent; }
  function ruby(s) { return esc(s).replace(/([々一-鿿]+)\[([^\]]+)\]/g, '<ruby>$1<rt>$2</rt></ruby>'); }
  var IC = {
    doc: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 4.5h6a3 3 0 0 1 3 3V20a2.5 2.5 0 0 0-2.5-2.5H4z"/><path d="M20 4.5h-6a3 3 0 0 0-3 3V20a2.5 2.5 0 0 1 2.5-2.5H20z"/></svg>',
    star: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="9" r="5"/><path d="m9 13.5-1.5 7L12 18l4.5 2.5-1.5-7"/></svg>',
    play: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="2.5" y="4.5" width="19" height="15" rx="3"/><path d="m10 9.2 5 2.8-5 2.8z"/></svg>',
    pin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/></svg>'
  };

  function latest() {
    var S = []; try { S = SES; } catch (e) {}
    for (var i = S.length - 1; i >= 0; i--) if (S[i] && S[i].id) return S[i];
    return null;
  }
  function build() {
    var home = D.getElementById('p-home'); if (!home || D.getElementById('orHero')) return;
    var s = latest(), nV = 0; try { nV = V.length; } catch (e) {}
    var card = s
      ? '<img class="or-thumb" src="/pub/skin/hero.webp" alt="" draggable="false">'
        + '<div class="or-ch"><b>Buổi ' + s.n + ' · Video mới nhất</b><button type="button" class="or-go w" data-or="vid" aria-label="Xem video">↗</button></div>'
        + '<div class="or-loc">' + esc(txt(s.t)) + '</div>'
        + '<div class="or-acts"><div><button type="button" data-or="vid" aria-label="Video">▶</button><span>Video</span></div><div><button type="button" data-or="docs" aria-label="Tài liệu">▤</button><span>Tài liệu</span></div><div><button type="button" data-or="exam" aria-label="Đề thi">≡</button><span>Đề thi</span></div></div>'
      : '<div class="or-ch"><b>Bài học song ngữ</b><button type="button" class="or-go w" data-or="docs">↗</button></div>';
    var h = D.createElement('div'); h.className = 'or-hero'; h.id = 'orHero'; h.setAttribute('aria-label', 'Giới thiệu');
    h.innerHTML = '<div class="or-bar">'
      + '<button type="button" class="or-pill" data-or="docs"><i>↖</i>Học</button>'
      + '<div class="or-fields">'
      + '<button type="button" data-or="docs"><small>' + IC.doc + ' 教科書</small><b>Tài liệu <em>⌄</em></b></button>'
      + '<button type="button" data-or="exam"><small>' + IC.star + ' 模擬試験</small><b>Đề thi <em>⌄</em></b></button>'
      + '<button type="button" data-or="video"><small>' + IC.play + ' 授業動画</small><b>Video <em>⌄</em></b></button>'
      + '</div><button type="button" class="or-pill" data-or="exam">Thi thử<i>↗</i></button></div>'
      + '<h2 class="or-big">Gino Vệ Sinh<br>Toà Nhà</h2>'
      + '<img class="or-teacher" src="/pub/or/teacher.webp" alt="Thầy Trọng Anh" draggable="false">'
      + '<ul class="or-cred"><li><b>JLPT N1</b></li><li><b>Tốt nghiệp Xuất sắc</b><small>Đại học Hà Nội</small></li><li><b>Học bổng Chính phủ</b><small>MEXT · ĐH Sư phạm Osaka</small></li><li><b>5 năm</b><small>giảng dạy tiếng Nhật</small></li></ul>'
      + '<div class="or-find or-fc" id="orFc"><button type="button" class="or-book" data-or="docs" aria-label="Giáo trình"><img src="/pub/img1.jpg" alt="Giáo trình" draggable="false"></button><div class="fc-h"><b>Flashcard mỗi ngày</b><span id="fcN"></span></div>'
      + '<button type="button" class="fc-card" id="fcCard" aria-label="Lật thẻ"><span class="fc-face fc-f"><span class="fc-w" id="fcW"></span><small id="fcR"></small></span><span class="fc-face fc-b"><b id="fcVi"></b><small id="fcHv"></small></span></button>'
      + '<div class="fc-bar"><button type="button" data-fc="-1" aria-label="Từ trước">‹</button><button type="button" id="fcPl" aria-label="Tạm dừng">❚❚</button><button type="button" data-fc="1" aria-label="Từ sau">›</button>'
      + '<span class="fc-tip">bấm thẻ để lật</span><button type="button" class="or-go" data-or="cards" aria-label="Ôn tất cả từ vựng">↗</button></div></div>'
      + '<div class="or-card" id="orLatest">' + card + '</div>';
    home.insertBefore(h, home.firstChild);
    h.addEventListener('click', function (e) {
      var b = e.target.closest('[data-or]'); if (!b) return;
      var k = b.getAttribute('data-or');
      if (k === 'vid' && s && window.ginoVideoRoom) return window.ginoVideoRoom.open(s.id, { no: 'Buổi ' + s.n, t: txt(s.t), jp: s.jp, ch: s.ch || 'ch1' });
      tab(k === 'vid' ? 'video' : k);
    });
    fcInit(h);
  }

  var FC = { L: [], i: 0, back: false, play: true, hold: false, t: 0 };
  function el(id) { return D.getElementById(id); }
  function fcInit(h) {
    var P = []; try { P = V; } catch (e) {}
    var T = {}; try { T = TOPIC; } catch (e) {}
    if (!P.length) { el('orFc').style.display = 'none'; return; }
    var d = new Date(), seed = d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(), idx = P.map(function (_, i) { return i; });
    for (var i = idx.length - 1; i > 0; i--) { seed = (seed * 9301 + 49297) % 233280; var k = Math.floor(seed / 233280 * (i + 1)), x = idx[i]; idx[i] = idx[k]; idx[k] = x; }
    FC.L = idx.slice(0, 20).map(function (i) { var v = P[i]; return { w: v[0], r: v[1], vi: v[2], tp: T[v[3] + ':' + v[4]] || '' }; });
    FC.day = d.getDate() + '/' + (d.getMonth() + 1);
    el('fcCard').onclick = function () { FC.back = !FC.back; el('fcCard').classList.toggle('flip', FC.back); tick(); };
    el('fcPl').onclick = function () { FC.play = !FC.play; this.textContent = FC.play ? '❚❚' : '▶'; tick(); };
    h.querySelectorAll('[data-fc]').forEach(function (b) { b.onclick = function () { FC.i = (FC.i + (+b.getAttribute('data-fc')) + FC.L.length) % FC.L.length; show(); tick(); }; });
    var box = el('orFc'); box.onmouseenter = function () { FC.hold = true; }; box.onmouseleave = function () { FC.hold = false; };
    show(); tick();
  }
  function show() {
    var v = FC.L[FC.i]; if (!v) return; FC.back = false;
    var c = el('fcCard'); c.classList.remove('flip'); c.classList.remove('in'); void c.offsetWidth; c.classList.add('in');
    var plain = v.w.replace(/\[[^\]]*\]/g, '');
    el('fcW').innerHTML = ruby(v.w); el('fcW').style.fontSize = (plain.length > 9 ? 22 : plain.length > 6 ? 28 : plain.length > 4 ? 34 : 40) + 'px';
    el('fcR').textContent = /\[/.test(v.w) ? '' : (v.r && v.r !== plain ? v.r : '');
    el('fcVi').textContent = v.vi; el('fcHv').textContent = v.tp;
    el('fcN').textContent = 'Từ ' + (FC.i + 1) + '/' + FC.L.length + ' · hôm nay ' + FC.day;
  }
  function tick() {
    clearTimeout(FC.t); if (!FC.play) return;
    FC.t = setTimeout(function () {
      var b = el('orFc'); if (FC.hold || D.hidden || !b || !b.offsetParent) return tick();
      if (!FC.back) { FC.back = true; el('fcCard').classList.add('flip'); } else { FC.i = (FC.i + 1) % FC.L.length; show(); }
      tick();
    }, FC.back ? 4500 : 5000);
  }
  // sách giáo trình không được che chữ tiêu đề: chỗ hẹp thì dời sang mép phải thẻ Flashcard, vẫn chạm thì ẩn
  function fitBook() {
    var bk = D.querySelector('.or-find .or-book'), big = D.querySelector('.or-big');
    if (!bk || !big || !bk.offsetParent) return;
    bk.classList.remove('side', 'off');
    var rg = D.createRange(); rg.selectNodeContents(big);
    var tb = 0; [].forEach.call(rg.getClientRects(), function (r) { if (r.width > 2) tb = Math.max(tb, r.bottom); });
    var hit = function () { var r = bk.getBoundingClientRect(); return r.top < tb + 8; };
    if (hit()) { bk.classList.add('side'); if (hit()) bk.classList.add('off'); }
  }
  function boot() {
    build(); fitBook();
    window.addEventListener('resize', fitBook);
    if (D.fonts && D.fonts.ready) D.fonts.ready.then(fitBook);
    setTimeout(fitBook, 800); setTimeout(fitBook, 2500);
    D.addEventListener('click', function () { setTimeout(fitBook, 60); });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot); else boot();
})();
