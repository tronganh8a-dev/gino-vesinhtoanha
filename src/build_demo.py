# Bản dùng thử (không đăng nhập) — sinh TỪ bản chính vừa build, để hai bản luôn cùng nội dung.
#   vào : public/app/p1.html + public/app/p2.html   (bản chính)
#   ra  : public/trial/index.html                    (nếu > 9,5MB thì chia thêm p1/p2 cho dễ upload)
# Phần bị khoá được GỠ HẲN khỏi file (ID video, câu hỏi, ảnh) — không chỉ ẩn bằng CSS/JS.
import json, os, re, sys

# ===================== CÀI ĐẶT (sửa ở đây) =====================
OPEN_VIDEOS = [1]          # buổi video được mở
OPEN_EXAMS = [16, 12, 13]  # đề được mở — số theo bản chính (26/11/2026: Đề 16 = đề thi thử mới nhất, Đề 12, 13)
HIDE_EXAMS = [1, 2]        # đề ẩn hẳn khỏi bản dùng thử (không hiện thẻ)
RENAME_EXAMS = {12: 1, 13: 2}   # bản dùng thử đổi số đề: Đề 12 → "Đề 1", Đề 13 → "Đề 2"
TOP_EXAMS = [16, 1, 2]     # thứ tự đầu lưới đề (số SAU khi đổi); đề đầu tiên gắn nhãn "Đề thi thử mới nhất"
OPEN_VOCAB_CH = ['ch1']    # chương mở từ vựng (Flashcard)
OPEN_DOCS = ['ch1']        # chương mở trong tab Tài liệu — chương khác bị XOÁ nội dung
EQ_OPEN_PER_GROUP = 10     # thiết bị mở mỗi nhóm (tay/may) — còn lại khoá
APP_NAME = 'Vệ sinh toà nhà'
FB = 'https://www.facebook.com/anh.trongg.2024/'
TIKTOK = 'https://www.tiktok.com/@anhtrong.daygino'
REGISTER_URL = FB          # link nút "Đăng ký khoá học" (chưa có form riêng → nhắn Facebook)
PRICES = [
    ('Học qua Zoom', 'Lớp tập trung 5–7 người, thầy kèm trực tiếp', '10.000', '1 man', True),
    ('Tự học qua app + video', 'Toàn bộ app, video bài giảng, 16 đề thi thử', '7.000', '7 sen', False),
    ('Combo tự học: Vệ sinh toà nhà + Khách sạn', 'Tự học qua app + video của cả 2 ngành', '9.000', '9 sen', 'combo'),
    ('Học theo nhóm', 'Đăng ký từ 2 người trở lên, mỗi người được giá ưu đãi', '7.000', '7 sen/người', 'group'),
]
# ===============================================================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
LIMIT = 9_500_000

def rep(s, a, b, cnt=1):
    n = s.count(a)
    assert n == cnt, f'không tìm thấy đúng {cnt} chỗ ({n}): {a[:80]!r}'
    return s.replace(a, b)

def main():
    s = (open(os.path.join(PUB, 'app/p1.html'), encoding='utf-8').read()
         + open(os.path.join(PUB, 'app/p2.html'), encoding='utf-8').read())
    LOCK_TXT = 'Thuộc khoá học đầy đủ'
    FBJ = json.dumps(FB)

    # ---------- 1. tiêu đề + noindex ----------
    s = re.sub(r'<title>[^<]*</title>', f'<title>Bản trải nghiệm · {APP_NAME} · Anh Trọng Dạy Gino</title>'
               '<meta name="robots" content="noindex,nofollow">', s, count=1)

    # ---------- 2. video: xoá ID các buổi khoá ----------
    a = s.index('const SES = ['); b = s.index('];', a)
    ses = s[a:b]
    locked_ids = []
    def fix(m):
        n = int(m.group(1))
        if n in OPEN_VIDEOS:
            return m.group(0)
        if m.group(2): locked_ids.append(m.group(2))
        return m.group(0).replace(f"id: '{m.group(2)}'", "id: '', lock: true")
    ses = re.sub(r"\{ n: (\d+),[^\n]*?id: '([^']*)'[^\n]*\}", fix, ses)
    s = s[:a] + ses + s[b:]
    LOCKV = (f'`<div class="card vcard vlock tlock"><div class="vthumb"><span class="vplay"><i>🔒</i></span></div>'
             f'<div class="vbody"><span class="no">Buổi ${{s.n}}</span><h3>${{s.t}}</h3><div class="jpt">${{s.jp}}</div>'
             f'<div class="lockmsg">🔒 {LOCK_TXT}</div><a class="lockfb" href="{FB}" target="_blank" rel="noopener">Nhắn Facebook để học đủ</a></div></div>`')
    s = rep(s, "$('#vgrid').innerHTML = SES.map(s => {\n  if (!s.id)",
            "$('#vgrid').innerHTML = SES.map(s => {\n  if (s.lock) return " + LOCKV + ";\n  if (!s.id)")
    s = rep(s, "${s.id ? 'Đã có video' : 'Sắp có'}", "${s.lock ? '🔒 Khoá học đầy đủ' : s.id ? 'Đã có video' : 'Sắp có'}")
    s = rep(s, '<span class="st ${s.id ? \'ok\' : \'wait\'}">', '<span class="st ${s.lock ? \'wait\' : s.id ? \'ok\' : \'wait\'}">')

    # ---------- 3. đề thi: xoá câu hỏi các đề khoá + ảnh chỉ đề khoá dùng ----------
    key = 'const EXD = '
    a = s.index(key) + len(key)
    exd, end = json.JSONDecoder().raw_decode(s[a:])
    locked_q = []
    for k in [k for k, e in exd['exams'].items() if e['no'] in HIDE_EXAMS]:
        locked_q += exd['exams'].pop(k)['questions']
    for k, e in exd['exams'].items():
        if e['no'] not in OPEN_EXAMS:
            locked_q += e['questions']
            e['questions'] = []
            e['lock'] = True
    for old, new in RENAME_EXAMS.items():
        assert str(new) not in exd['exams'], ('trùng số đề', new)
        e = exd['exams'].pop(str(old)); e['no'] = new; exd['exams'][str(new)] = e
    s = s[:a] + json.dumps(exd, ensure_ascii=False, separators=(',', ':')) + s[a + end:]
    used = set()
    for e in exd['exams'].values():
        for q in e['questions']:
            used |= {f for f in q.get('figs', []) if isinstance(f, int)}
            used |= {o['img'] for o in q['opts'] if o.get('img') is not None}
    key = 'const EXIMG = '
    a = s.index(key) + len(key)
    imgs, end = json.JSONDecoder().raw_decode(s[a:])
    removed_imgs = [imgs[i] for i in range(len(imgs)) if i not in used]
    imgs = [im if i in used else '' for i, im in enumerate(imgs)]
    s = s[:a] + json.dumps(imgs, separators=(',', ':')) + s[a + end:]

    LOCKE = (f'`<div class="excard tlock"><div class="ex-top"><div class="ex-no"><span class="k">Đề luyện thi</span><small>Đề</small><em>${{e.no}}</em></div>'
             f'<h3>${{e.title}}</h3><div class="jpt">${{furi(e.jp)}}</div></div><div class="ex-body"><p>${{e.desc}}</p>'
             f'<div class="ex-meta"><span>${{e.n}} câu</span><span>${{e.minutes}} phút</span></div>'
             f'<div class="lockmsg">🔒 {LOCK_TXT}</div><div class="ex-act"><a class="lockfb" href="{FB}" target="_blank" rel="noopener">Nhắn Facebook để mở đề</a></div></div></div>`')
    s = rep(s, "  g.innerHTML = Object.values(EXAMS).map(e => {\n    const nimg",
            "  g.innerHTML = Object.values(EXAMS).sort((a, b) => exTop(a) - exTop(b)).map(e => {\n    if (e.lock) return " + LOCKE + ";\n    const nimg")
    # đề thi thử mới nhất lên đầu + nhãn (26/11/2026)
    s = rep(s, "function renderExamList() {",
            "const EX_TOP = " + json.dumps(TOP_EXAMS) + ";\nconst exTop = e => { const i = EX_TOP.indexOf(e.no); return i < 0 ? 99 + e.no : i; };\nfunction renderExamList() {")
    s = rep(s, '    return `<div class="excard">',
            '    return `<div class="excard${e.no === EX_TOP[0] ? \' exnew\' : \'\'}">${e.no === EX_TOP[0] ? \'<span class="exnew-b">🔥 Đề thi thử mới nhất · làm thử miễn phí</span>\' : \'\'}')
    s = rep(s, "function openExam(no, mode) {\n  const e = EXAMS[no];",
            "function openExam(no, mode) {\n  const e = EXAMS[no];\n  if (!e || e.lock) return;")
    # số câu trên trang chủ: đề khoá vẫn tính số câu gốc
    s = rep(s, "nQ += (EXAMS[k].questions || []).length;", "nQ += EXAMS[k].lock ? (EXAMS[k].n || 0) : (EXAMS[k].questions || []).length;")


    # ---------- 3b. từ vựng: chỉ giữ chương mở; thiết bị: mở 1 nửa ----------
    key = 'const V = '
    a = s.index(key) + len(key)
    V, end = json.JSONDecoder().raw_decode(s[a:])
    v_locked = [v for v in V if v[3] not in OPEN_VOCAB_CH]
    V = [v for v in V if v[3] in OPEN_VOCAB_CH]
    s = s[:a] + json.dumps(V, ensure_ascii=False, separators=(',', ':')) + s[a + end:]
    key = 'const TOPIC = '
    a = s.index(key) + len(key)
    TP, end = json.JSONDecoder().raw_decode(s[a:])
    TP = {k: v for k, v in TP.items() if k.split(':')[0] in OPEN_VOCAB_CH}
    s = s[:a] + json.dumps(TP, ensure_ascii=False, separators=(',', ':')) + s[a + end:]
    for ch, nm in (('ch2', 'Chương 2'), ('ch3', 'Chương 3')):
        if ch not in OPEN_VOCAB_CH:
            s = rep(s, f'<button class="fchip" data-ch="{ch}">{nm}</button>',
                    f'<a class="fchip lockchip" href="{FB}" target="_blank" rel="noopener" title="{LOCK_TXT}">🔒 {nm}</a>')
    key = 'const EQ = '
    a = s.index(key) + len(key)
    EQ, end = json.JSONDecoder().raw_decode(s[a:])
    seen = {}; eq_locked = []
    for e in EQ:
        seen[e[3]] = seen.get(e[3], 0) + 1
        if seen[e[3]] > EQ_OPEN_PER_GROUP:
            eq_locked.append(e[5]); e[4] = ''; e[5] = ''; e.append(1)   # giữ tên, xoá ảnh + cách dùng
    s = s[:a] + json.dumps(EQ, ensure_ascii=False, separators=(',', ':')) + s[a + end:]
    LOCKEQ = (f'`<div class="ei tlock"><div class="ph lockph">🔒</div><div class="n">${{furi(e[0])}}</div><div class="v">${{esc(e[2])}}</div>'
              f'<a class="lockfb sm" href="{FB}" target="_blank" rel="noopener">{LOCK_TXT}</a></div>`')
    s = rep(s, "$('#egrid').innerHTML = list.map(([e, i]) => `<div class=\"ei\" data-e=\"${i}\">",
            "$('#egrid').innerHTML = list.map(([e, i]) => e[6] ? " + LOCKEQ + " : `<div class=\"ei\" data-e=\"${i}\">")
    s = rep(s, "  const pool = shuffle(EQ).slice(0, 15);", "  const EQO = EQ.filter(e => !e[6]);\n  const pool = shuffle(EQO).slice(0, 15);")
    s = rep(s, "    const same = EQ.filter(x => x[3] === e[3] && x !== e);", "    const same = EQO.filter(x => x[3] === e[3] && x !== e);")
    n_open_eq = sum(1 for e in EQ if len(e) < 7)
    NOTE = (f'<div class="tlockbar">🔒 Bản trải nghiệm: mở từ vựng Chương 1 ({len(V)} từ) và {n_open_eq}/{len(EQ)} thiết bị. '
            f'Từ vựng Chương 2–3 và thiết bị còn lại {LOCK_TXT.lower()}. <a href="{FB}" target="_blank" rel="noopener">Nhắn Facebook</a></div>')
    s = rep(s, '  <div class="subnav" id="subnav">', NOTE + '\n  <div class="subnav" id="subnav">')

    # ---------- 3c. tài liệu: xoá hẳn nội dung chương khoá ----------
    doc_locked = re.findall(r"\{ k: '(ch\d)'", s[s.index('const DOCS = ['):s.index('];', s.index('const DOCS = ['))])
    doc_locked = [k for k in doc_locked if k not in OPEN_DOCS]
    doc_probe = []
    for k in doc_locked:
        m = re.search(r'<script type="text/plain" id="src-' + k + r'">(.*?)</script>', s, re.S)
        assert m, ('không thấy nội dung', k)
        body = m.group(1)
        doc_probe += [body[j:j + 80] for j in range(len(body) // 5, len(body), len(body) // 5)][:4]
        s = s[:m.start()] + s[m.end():]
    DLJ = json.dumps(doc_locked)
    LOCKD = (f'`<div class="card dcard tlock dlock"><div class="dcover"><span class="badge">${{d.t}}</span><img src="${{COVER[d.k]}}" alt="${{d.t}}" loading="lazy"><span class="dlk">🔒</span></div>'
             f'<div class="dbody"><h3>${{d.t}} 🔒</h3><div class="jpt">${{d.jp}}</div><div class="lockmsg">🔒 {LOCK_TXT}</div>'
             f'<a class="lockfb" href="{FB}" target="_blank" rel="noopener">Nhắn Facebook để học đủ</a></div></div>`')
    s = rep(s, "$('#dgrid').innerHTML = DOCS.map(d => `<div class=\"card dcard\" data-doc=\"${d.k}\">",
            "const DLOCK = " + DLJ + ";\n$('#dgrid').innerHTML = DOCS.map(d => DLOCK.includes(d.k) ? " + LOCKD + " : `<div class=\"card dcard\" data-doc=\"${d.k}\">")
    s = rep(s, "function openDoc(k, sec) {\n",
            "function openDoc(k, sec) {\n  if (typeof DLOCK !== 'undefined' && DLOCK.includes(k)) { tDocLock(k); return; }\n")
    s = rep(s, "const blobCache = {};",
            "function tDocLock(k) { const d = DOCS.find(x => x.k === k) || { t: '' }; let m = document.getElementById('tdlm');"
            " if (!m) { m = document.createElement('div'); m.id = 'tdlm'; m.addEventListener('click', e => { if (e.target === m || e.target.closest('.tdlx')) m.remove(); }); }"
            " m.innerHTML = '<div class=\"tdlbox tlock\"><button class=\"tdlx\" aria-label=\"Đóng\">×</button><div class=\"tdli\">🔒</div><b>' + d.t + ' · " + LOCK_TXT + "</b>"
            "<p>Bản trải nghiệm mở tài liệu Chương 1. Đăng ký khoá học để đọc đủ Chương 2 và 3.</p><a class=\"lockfb\" href=\"" + FB + "\" target=\"_blank\" rel=\"noopener\">Nhắn Facebook để học đủ</a></div>';"
            " document.body.appendChild(m); }\nconst blobCache = {};")

    # ---------- 3d. tài liệu: khoá link "Tải Slide bài giảng" (xoá hẳn link) ----------
    m = re.search(r'<!--SLIDE-START-->(.*?)<!--SLIDE-END-->', s, re.S)
    assert m, 'không thấy link slide'
    slide_url = re.search(r'href="([^"]+)"', m.group(1)).group(1)
    LOCKS = ('<a class="jx-pbtn dslide tslock" href="' + FB + '" target="_blank" rel="noopener" style="text-decoration:none">'
             '<span style="font-size:20px;flex:none">🔒</span><span><b>Tải Slide bài giảng</b><small>' + LOCK_TXT + ' · nhắn Facebook</small></span><i>↗</i></a>')
    s = s[:m.start()] + LOCKS + s[m.end():]

    # ---------- 3e. slide tổng ôn: gỡ hẳn trình xem + đáp án, thay bằng thẻ khoá ----------
    m = re.search(r'<!--TONGON-START-->.*?<!--TONGON-END-->', s, re.S)
    if m:
        LOCKT = ('<a class="jx-pbtn tslock" href="' + FB + '" target="_blank" rel="noopener" style="text-decoration:none;max-width:900px;margin:0 0 16px">'
                 '<span style="font-size:20px;flex:none">🔒</span><span><b>Slide tổng ôn Vệ sinh toà nhà</b><small>' + LOCK_TXT
                 + ' · 84 slide, 46 câu luyện tập có đáp án · nhắn Facebook</small></span><i>↗</i></a>')
        s = s[:m.start()] + LOCKT + s[m.end():]

    # ---------- 3f. thanh điều hướng: Trang chủ → Video → Học từ → Đề thi → Tài liệu → Hướng dẫn ----------
    a = s.index('<aside class="jx-side" id="nav"'); b = s.index('<div class="jx-grow"></div>', a)
    seg = s[a:b]
    tabs = {m.group(1): m.group(0) for m in re.finditer(r'<button class="tab[^"]*" data-p="(\w+)"[^>]*>.*?</button>', seg, re.S)}
    assert set(tabs) == {'home', 'video', 'docs', 'cards', 'exam', 'guide'}, tabs.keys()
    first = seg.index(tabs['home'])
    tabs['cards'] = rep(tabs['cards'], '<span class="jx-nt">Flashcard</span>', '<span class="jx-nt">Học từ</span>')
    tabs['exam'] = rep(tabs['exam'], '<span class="jx-nt">Luyện đề</span>', '<span class="jx-nt">Đề thi</span>')
    seg = seg[:first] + ''.join(tabs[k] for k in ('home', 'video', 'cards', 'exam', 'docs', 'guide'))
    s = s[:a] + seg + s[b:]

    # ---------- 3g. trang chủ: 10 câu trắc nghiệm làm ngay (đề mở + ảnh thiết bị mở) ----------
    TQ_HTML = ('\n  <div class="jx-card tq" id="tq">'
               '<div class="tq-h"><span class="tq-k">Làm thử ngay</span><b>10 câu trắc nghiệm Vệ sinh toà nhà</b>'
               '<span class="jpt">お試し10問</span><label class="tq-vn"><input type="checkbox" id="tqVn" checked> Tiếng Việt</label></div>'
               '<div class="tq-pr"><span class="tq-bar"><i id="tqTrack"></i></span><span id="tqPos"></span></div>'
               '<div id="tqBody"></div></div>\n')
    s = rep(s, '<section class="page on" id="p-home">\n', '<section class="page on" id="p-home">\n' + TQ_HTML)
    TQ_JS = r'''<script id="trial-quiz">
(function () {
  const box = document.getElementById('tqBody'); if (!box) return;
  const L = 'ABCD';
  const EQO = EQ.filter(e => !e[6] && e[5]);
  const okq = q => !q.type && !(q.figs || []).length && q.opts.every(o => o.img == null) && q.ans && q.ans.length === 1 && q.opts.length >= 2;
  const fromExam = (no, n) => shuffle(((EXAMS[no] || {}).questions || []).filter(okq)).slice(0, n).map(q => ({
    jp: q.jp, vn: q.vn, opts: q.opts.map(o => ({ jp: o.jp, vn: o.vn })), a: L.indexOf(q.ans), ex: q.evi, tag: 'Đề ' + no }));
  const fromEq = n => shuffle(EQO).slice(0, n).map(e => {
    const others = shuffle(EQO.filter(x => x !== e && x[3] === e[3])).slice(0, 2);
    const opts = shuffle([e, ...others]);
    return { img: e[5], jp: 'この資器材[しきざい]の名前[なまえ]はどれですか。', vn: 'Thiết bị trong ảnh tên là gì?',
      opts: opts.map(x => ({ jp: x[0], vn: x[2] })), a: opts.indexOf(e), ex: e[2] + ' — ' + e[4], tag: 'Ảnh thiết bị' };
  });
  let Q = [], i = 0, score = 0, picked = null;
  function build() {
    const t = fromExam(16, 7), a = t.slice(0, 4), b = t.slice(4), c = fromEq(3);
    Q = [a[0], c[0], b[0], a[1], c[1], b[1], a[2], c[2], b[2], a[3]].filter(Boolean);
    i = 0; score = 0; picked = null; draw();
  }
  const vnOn = () => document.getElementById('tqVn').checked;
  function draw() {
    const pos = document.getElementById('tqPos'), tr = document.getElementById('tqTrack');
    if (i >= Q.length) { pos.textContent = 'Xong ' + Q.length + ' câu'; tr.style.width = '100%'; return result(); }
    pos.textContent = 'Câu ' + (i + 1) + '/' + Q.length + ' · đúng ' + score;
    tr.style.width = (i / Q.length * 100) + '%';
    const q = Q[i], done = picked !== null, vn = vnOn();
    box.innerHTML = `<div class="tq-q"><span class="tq-tag">${q.tag}</span><div class="tq-jp">${furi(q.jp)}</div>
      ${vn || done ? `<div class="tq-qvn">${esc(q.vn || '')}</div>` : ''}</div>
      ${q.img ? `<div class="tq-img"><img src="${q.img}" alt=""></div>` : ''}
      <div class="tq-opts">${q.opts.map((o, k) => {
        const cls = !done ? '' : k === q.a ? ' ok' : k === picked ? ' ng' : ' dim';
        const showVn = done || (vn && !q.img);
        return `<button type="button" class="tq-o${cls}" data-k="${k}" ${done ? 'disabled' : ''}><span class="tq-l">${L[k]}</span><span class="tq-t"><span class="jp">${furi(o.jp)}</span>${showVn && o.vn ? `<small>${esc(o.vn)}</small>` : ''}</span>${done && k === q.a ? '<em>✓</em>' : done && k === picked ? '<em>✗</em>' : ''}</button>`;
      }).join('')}</div>
      ${done ? `<div class="tq-ex ${picked === q.a ? 'ok' : 'ng'}"><b>${picked === q.a ? 'Chính xác!' : 'Chưa đúng — đáp án ' + L[q.a]}</b><p>${esc(q.ex || '')}</p></div>
      <button type="button" class="tq-next">${i + 1 < Q.length ? 'Câu tiếp →' : 'Xem kết quả →'}</button>` : ''}`;
  }
  function result() {
    const pct = Math.round(score / Q.length * 100);
    const msg = pct >= 80 ? 'Quá đỉnh! Bạn đã sẵn sàng luyện đề thật.' : pct >= 50 ? 'Khá lắm! Học thêm video và từ vựng là chắc đậu.' : 'Không sao — xem video buổi 1 rồi làm lại nhé!';
    box.innerHTML = `<div class="tq-res"><div class="tq-ring" style="--p:${pct}"><b>${score}<small>/${Q.length}</small></b></div>
      <div><h3>${msg}</h3><p>Bản trải nghiệm còn mở: video buổi 1, từ vựng Chương 1, 20 thiết bị có ảnh, đề thi thử mới nhất (Đề 16, 50 câu), Đề 1 và Đề 2 — giao diện thi CBT.</p>
      <div class="tq-acts"><button type="button" class="tq-again">Làm lại 10 câu khác</button>
      <button type="button" data-go="video">Xem video</button><button type="button" data-go="cards">Học từ</button><button type="button" data-go="exam">Làm đề thi</button></div></div></div>`;
  }
  box.addEventListener('click', e => {
    const o = e.target.closest('.tq-o');
    if (o && picked === null) { picked = +o.dataset.k; if (picked === Q[i].a) score++; draw(); return; }
    if (e.target.closest('.tq-next')) { i++; picked = null; draw(); const t = document.getElementById('tq').getBoundingClientRect().top; if (t < 60) window.scrollBy({ top: t - 70, behavior: 'smooth' }); return; }
    if (e.target.closest('.tq-again')) build();
  });
  document.getElementById('tqVn').addEventListener('change', () => { if (i < Q.length) draw(); });
  build();
})();
</script>'''
    a = s.index('const EXAMS = EXD.exams;'); b = s.index('</script>', a) + len('</script>')
    s = s[:b] + TQ_JS + s[b:]

    # ---------- 3h. mở app là vào thẳng tab Đề thi (23/11/2026) ----------
    s = rep(s, "if (t && document.getElementById('p-' + t)) go(t); } catch (e) { } }",
            "if (t && document.getElementById('p-' + t)) go(t); else go('exam'); } catch (e) { go('exam'); } }")

    # ---------- 3i. tab Đề thi: thẻ video học thử (buổi mở đầu tiên), bấm là xem ngay (23/11/2026) ----------
    import html as _h
    a = s.index('const SES = ['); b = s.index('];', a)
    vm = re.search(r"\{ n: (\d+), t: '([^']*)', jp: '([^']*)', id: '([^']+)', ch: '([^']*)'", s[a:b])
    assert vm and int(vm.group(1)) in OPEN_VIDEOS, 'không thấy video mở'
    vn_, vt, vjp, vid, vch = vm.groups()
    meta = json.dumps({'no': 'Buổi ' + vn_, 't': _h.unescape(vt), 'jp': vjp, 'ch': vch or 'ch1'}, ensure_ascii=False)
    EV_HTML = (f'<button type="button" class="card evid" data-evid="{vid}" aria-label="Xem video học thử Buổi {vn_}">'
               f'<span class="evid-th"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" onerror="this.style.opacity=0">'
               '<span class="evid-pl"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.2v13.6L19 12z"/></svg></span></span>'
               f'<span class="evid-bd"><span class="evid-k">▶ Video học thử</span><b>Buổi {vn_} · {vt}</b><span class="jpt">{vjp}</span>'
               '<span class="evid-p">Xem bài giảng trước, rồi làm đề thi thử mới nhất bên dưới.</span><span class="evid-go">Xem ngay</span></span></button>\n  ')
    s = rep(s, '<div class="exgrid" id="exgrid"></div>', EV_HTML + '<div class="exgrid" id="exgrid"></div>')
    EV_JS = ('<script id="trial-exvid">document.addEventListener("click",function(e){var c=e.target.closest&&e.target.closest("[data-evid]");if(!c)return;'
             'e.preventDefault();if(window.ginoVideoRoom)window.ginoVideoRoom.open(c.dataset.evid,' + meta + ');else if(typeof go==="function")go("video");});</script>')
    i = s.rindex('</body>'); s = s[:i] + EV_JS + s[i:]

    # ---------- 3j. nút "Tài liệu song ngữ · Chương 1" (PDF anh gửi 11/12/2026) — ảnh từng trang ở /pub/tl1/ (công khai) ----------
    TL_N = len([f for f in os.listdir(os.path.join(ROOT, 'public/pub/tl1')) if re.match(r'p\d+\.webp$', f)])
    assert TL_N > 0, 'thiếu ảnh trang tài liệu ở public/pub/tl1'
    TL_CARD = ('<button type="button" class="card evid edoc" data-tdoc="1" aria-label="Đọc tài liệu song ngữ Chương 1">'
               '<span class="edoc-th"><img src="/pub/tl1/cover.webp" alt="" loading="lazy"></span>'
               '<span class="evid-bd"><span class="evid-k edoc-k">📖 Tài liệu song ngữ</span><b>Chương 1 · Một ngày làm việc &amp; quy tắc nơi làm việc</b>'
               '<span class="jpt">第1章 ビルクリーニング 対訳テキスト</span>'
               f'<span class="evid-p">Nhật – Việt từng câu, có furigana và từ vựng · {TL_N} trang</span><span class="evid-go">Đọc ngay</span></span></button>\n  ')
    s = rep(s, '<div class="exgrid" id="exgrid"></div>', TL_CARD + '<div class="exgrid" id="exgrid"></div>')
    m = re.search(r'(<section class="page" id="p-docs">\s*<div class="sec-hd">.*?</div>)', s, re.S)
    assert m, 'không thấy đầu tab Tài liệu'
    s = s[:m.end()] + '\n  ' + TL_CARD + s[m.end():]
    TL_JS = open(os.path.join(ROOT, 'src/trial_tdoc.html'), encoding='utf-8').read().replace('__N__', str(TL_N)).replace('__FB__', FB)
    i = s.rindex('</body>'); s = s[:i] + TL_JS + s[i:]

    # ---------- 4. bỏ đăng nhập/đăng xuất ----------
    s = re.sub(r"function jxLogout\(\) \{[^}]*\}", f"function jxLogout() {{ window.open({FBJ}, '_blank'); }}", s, count=1)
    s = rep(s, 'onclick="jxLogout()">Đăng xuất</button>', 'onclick="jxLogout()">Đăng ký khoá học</button>')
    s = rep(s, 'onclick="jxLogout()">Thoát</button>', 'onclick="jxLogout()">Đăng ký</button>')
    s = rep(s, "  const ht = document.querySelector('.jx-ht');\n  if (!ht) return;", "  const ht = null;\n  if (!ht) return;")

    # ---------- 5. bảng giá trên trang chủ ----------
    cards = ''.join(
        f'<div class="tp-card{" hot" if hot is True else ""}{" combo" if hot == "combo" else ""}{" group" if hot == "group" else ""}">{"<span class=tp-hot>Khuyên dùng</span>" if hot is True else ""}{"<span class=tp-hot>Combo 2 ngành</span>" if hot == "combo" else ""}{"<span class=tp-hot>Nhóm từ 2 người</span>" if hot == "group" else ""}'
        f'<h4>{t}</h4><p>{d}</p><div class="tp-price"><b>{p}</b><span>{"yên/người" if hot == "group" else "yên"}</span><small>({note})</small></div></div>'
        for t, d, p, note, hot in PRICES)
    PRICE = (f'\n\n  <div class="jx-card tprice" id="tprice"><div class="tp-h"><b>Học phí khoá đầy đủ</b><span class="jpt">受講料</span><span class="tp-pledge"><i class="fl">🔥</i>Cam kết học tới khi đậu<i class="fl r">🔥</i></span>'
             f'</div>'
             f'<div class="tp-grid">{cards}</div>'
             f'<a class="tp-reg" href="{REGISTER_URL}" target="_blank" rel="noopener">Đăng ký khoá học →</a></div>')
    s = rep(s, '\n\n  <div class="jx-card jx-sched">', PRICE + '\n\n  <div class="jx-card jx-sched">')

    # ---------- 6. dải "Bản trải nghiệm" + nút nổi FB/TikTok (luôn hiện) ----------
    FB_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M14 8V6.5c0-.7.5-1 1-1h2V2h-3c-3 0-4 2-4 4.3V8H7.5v3.5H10V22h4V11.5h2.8l.5-3.5H14z"/></svg>'
    TT_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.6 2h-3.4v13.4a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9.2a6.4 6.4 0 1 0 5.4 6.3V8.8a8 8 0 0 0 4.4 1.3V6.7a4.6 4.6 0 0 1-4.4-4.7z"/></svg>'
    BAR = (f'<div class="trialbar" role="banner"><span class="tb-t">🎁 <b>Bản trải nghiệm</b><span class="tb-s"> · làm thử 10 câu ngay ở trang chủ</span></span>'
           f'<a class="tb-reg" href="{REGISTER_URL}" target="_blank" rel="noopener">Đăng ký</a>'
           f'<a class="tb-ic fb" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{FB_SVG}</a>'
           f'<a class="tb-ic tt" href="{TIKTOK}" target="_blank" rel="noopener" aria-label="TikTok">{TT_SVG}</a></div>'
           f'<div class="trialfab"><a class="fb" href="{FB}" target="_blank" rel="noopener" aria-label="Nhắn Facebook">{FB_SVG}</a>'
           f'<a class="tt" href="{TIKTOK}" target="_blank" rel="noopener" aria-label="TikTok">{TT_SVG}</a></div>')
    CSS = '''<style id="trial-css">
:root{--tbh:38px}
body{padding-top:var(--tbh)!important}
.trialbar{position:fixed;top:0;left:0;right:0;height:var(--tbh);z-index:1000;display:flex;align-items:center;gap:8px;padding:0 12px;background:linear-gradient(90deg,#c42f66,#e0573f);color:#fff;font:600 13.5px/1 "Quicksand","Segoe UI",sans-serif;box-shadow:0 2px 10px rgba(0,0,0,.15)}
.trialbar .tb-t{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.trialbar .tb-reg{background:#fff;color:#c42f66;text-decoration:none;font-weight:800;padding:6px 12px;border-radius:999px;font-size:12.5px;white-space:nowrap}
.trialbar .tb-ic{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;color:#fff;flex:none}
.trialbar .tb-ic.fb{background:#1877f2}.trialbar .tb-ic.tt{background:#111}
.trialbar svg,.trialfab svg{width:16px;height:16px}
.excard.exnew{position:relative;border:2.5px solid #c42f66;box-shadow:0 8px 24px rgba(196,47,102,.18);grid-column:1/-1}
.exnew-b{display:inline-block;align-self:flex-start;width:max-content;max-width:calc(100% - 28px);margin:10px 0 0 14px;background:linear-gradient(90deg,#c42f66,#e0573f);color:#fff;font:800 12.5px/1 "Quicksand",sans-serif;padding:7px 12px;border-radius:999px}
.trialfab{position:fixed;right:14px;bottom:84px;z-index:1000;display:flex;flex-direction:column;gap:10px}
.trialfab a{width:48px;height:48px;border-radius:50%;display:grid;place-items:center;color:#fff;box-shadow:0 6px 18px rgba(0,0,0,.25)}
.trialfab a svg{width:22px;height:22px}
.trialfab .fb{background:#1877f2}.trialfab .tt{background:#111}
.jx-side{top:var(--tbh)!important;height:calc(100vh - var(--tbh))!important}
.cbt,.reader,.glb,.imgov,.emodal{top:var(--tbh)!important}
.tlock{position:relative;opacity:.96}
.tlock .lockmsg{margin:10px 0 8px;font-weight:700;color:#8a5a12;background:#fdf6e7;border:1px solid #f0d9a8;border-radius:10px;padding:7px 10px;font-size:13.5px}
.tlock .lockfb{display:inline-block;background:#1877f2;color:#fff!important;text-decoration:none;font-weight:700;border-radius:10px;padding:9px 14px;font-size:14px}
.vlock.tlock .vplay i{font-size:26px;font-style:normal}
.tlockbar{margin:0 0 12px;padding:9px 12px;border-radius:12px;background:#fdf6e7;border:1px solid #f0d9a8;color:#6b4a10;font-size:13.5px;font-weight:600}.tlockbar a{color:#1877f2;font-weight:800;margin-left:4px}
.lockchip{text-decoration:none;color:#8a5a12!important;background:#fdf6e7!important;border-color:#f0d9a8!important}
.ei.tlock{cursor:default}.ei.tlock .lockph{display:grid;place-items:center;font-size:30px;background:#f3f5f7;width:100%;height:110px;border-radius:10px}.lockfb.sm{display:inline-block;margin-top:6px;font-size:11.5px!important;padding:5px 8px!important;border-radius:8px!important}
.tprice{border-top:4px solid #c42f66}
.tprice .tp-h b{font-size:20px}.tprice .tp-h .jpt{margin-left:8px;color:#8794a0}
.tp-pledge{position:relative;display:inline-flex;align-items:center;gap:5px;margin-left:10px;vertical-align:middle;color:#fff;font-weight:900;font-size:13px;letter-spacing:.01em;border-radius:999px;padding:5px 12px;background:linear-gradient(90deg,#ff3d00,#ff9100,#ffd600,#ff9100,#ff3d00);background-size:300% 100%;text-shadow:0 1px 2px rgba(120,20,0,.55);animation:tpFire 2.4s linear infinite,tpGlow 1.2s ease-in-out infinite alternate}
.tp-pledge .fl{font-style:normal;display:inline-block;animation:tpFlick .45s ease-in-out infinite alternate;transform-origin:50% 90%}
.tp-pledge .fl.r{animation-delay:.22s}
@keyframes tpFire{0%{background-position:0% 50%}100%{background-position:300% 50%}}
@keyframes tpGlow{0%{box-shadow:0 0 6px rgba(255,90,0,.45),0 0 0 0 rgba(255,145,0,.0)}100%{box-shadow:0 0 16px rgba(255,90,0,.85),0 0 28px 4px rgba(255,170,0,.35)}}
@keyframes tpFlick{0%{transform:scale(1) rotate(-6deg)}100%{transform:scale(1.25) rotate(6deg)}}
@media (prefers-reduced-motion:reduce){.tp-pledge,.tp-pledge .fl{animation:none}}
.tprice .tp-h{margin-bottom:14px}
.tprice .tp-h p{margin:6px 0 14px;color:#4a5b68}
.tp-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.tp-card.group{border-color:#7a4fc2;background:linear-gradient(180deg,#f6f1fd,#fff)}.tp-card.group .tp-hot{background:#7a4fc2}.tp-card.group .tp-price b{color:#7a4fc2}
@media (max-width:1200px){.tp-grid{grid-template-columns:1fr 1fr}}
.jx-pbtn.tslock{background:#eef1f4;color:#5b6b77;box-shadow:none;border:1.5px dashed #c5cfd8}.jx-pbtn.tslock small{color:#8a5a12;opacity:1}
.dlock{cursor:default}.dlock .dcover{position:relative}.dlock .dcover img{filter:grayscale(.6) blur(1.5px);opacity:.75}.dlk{position:absolute;inset:0;display:grid;place-items:center;font-size:34px}
#tdlm{position:fixed;inset:0;z-index:99999;background:rgba(15,25,35,.55);display:grid;place-items:center;padding:16px}.tdlbox{position:relative;background:#fff;border-radius:18px;padding:24px 22px 20px;max-width:360px;width:100%;text-align:center;box-shadow:0 20px 50px rgba(0,0,0,.25)}.tdlbox .tdli{font-size:34px}.tdlbox b{display:block;margin:6px 0;font-size:16px}.tdlbox p{color:#5b6b77;font-size:14px;margin:0 0 14px}.tdlx{all:unset;position:absolute;top:8px;right:12px;font-size:24px;cursor:pointer;color:#8794a0}
.mm-br.c2 .mm-leaf b::after{content:' 🔒';font-size:11px}.mm-br.c3 .mm-leaf b::after{content:' 🔒';font-size:11px}
.tp-card.combo{border-color:#1f7a4d;background:linear-gradient(180deg,#f2faf6,#fff)}.tp-card.combo .tp-hot{background:#1f7a4d}.tp-card.combo .tp-price b{color:#1f7a4d}
.tp-card{position:relative;border:1.5px solid #dbe2e7;border-radius:16px;padding:18px;background:#fff}
.tp-card.hot{border-color:#c42f66;box-shadow:0 8px 24px rgba(196,47,102,.12)}
.tp-hot{position:absolute;top:-11px;right:14px;background:#c42f66;color:#fff;font-size:12px;font-weight:800;padding:3px 10px;border-radius:999px}
.tp-card h4{margin:0 0 4px;font-size:17px}.tp-card p{margin:0 0 12px;color:#5b6b77;font-size:14px}
.tp-price b{font-size:32px;color:#0d5a8c;letter-spacing:-.01em}.tp-price span{margin-left:4px;font-weight:700}.tp-price small{margin-left:6px;color:#8794a0}
.tp-reg{display:inline-block;margin-top:16px;background:#c42f66;color:#fff;text-decoration:none;font-weight:800;padding:12px 22px;border-radius:12px}
.evid{font:inherit;color:inherit;text-align:left;box-sizing:border-box;display:flex;align-items:center;gap:18px;width:100%;max-width:900px;margin:0 0 18px;padding:14px!important;cursor:pointer;border-top:4px solid #c42f66!important;transition:transform .15s,box-shadow .15s}
.evid:hover{transform:translateY(-2px);box-shadow:0 10px 26px rgba(13,90,140,.14)}
.evid-th{position:relative;flex:none;width:300px;aspect-ratio:16/9;border-radius:12px;overflow:hidden;background:#0d5a8c}.evid-th img{width:100%;height:100%;object-fit:cover;display:block}
.evid-pl{position:absolute;inset:0;margin:auto;width:58px;height:58px;border-radius:50%;background:rgba(196,47,102,.92);color:#fff;display:grid;place-items:center;box-shadow:0 0 0 6px rgba(255,255,255,.35)}.evid-pl svg{width:26px;height:26px;margin-left:3px}
.evid-bd{flex:1;min-width:0;display:flex;flex-direction:column;align-items:flex-start;gap:4px}
.evid-k{background:#c42f66;color:#fff;font-weight:800;font-size:12.5px;border-radius:999px;padding:3px 11px}
.evid-bd b{font-size:19px;line-height:1.35;color:#17222c}.evid-bd .jpt{color:#8794a0}.evid-p{color:#5a6873;font-size:14px}
.evid-go{margin-top:6px;background:#0d5a8c;color:#fff;font-weight:800;padding:9px 20px;border-radius:10px;font-size:14.5px}
@media (max-width:640px){.evid{flex-direction:column;align-items:stretch;gap:10px;padding:10px!important}.evid-th{width:100%}.evid-bd b{font-size:16.5px}.evid-go{align-self:stretch;text-align:center}}
.tq{border-top:4px solid #0d5a8c;margin-bottom:18px}
.tq-h{display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px;margin-bottom:10px}.tq-h b{font-size:20px}.tq-h .jpt{color:#8794a0}
.tq-k{background:#c42f66;color:#fff;font-weight:800;font-size:12.5px;border-radius:999px;padding:3px 11px}
.tq-vn{margin-left:auto;display:inline-flex;align-items:center;gap:6px;font-size:13.5px;font-weight:700;color:#5a6873;cursor:pointer;user-select:none}.tq-vn input{accent-color:#0d5a8c;width:16px;height:16px}
.tq-pr{display:flex;align-items:center;gap:10px;font-size:13px;font-weight:700;color:#5a6873;margin-bottom:14px}.tq-bar{flex:1;height:8px;border-radius:99px;background:#e5eff6;overflow:hidden}.tq-bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#0d5a8c,#c42f66);border-radius:99px;transition:width .35s}
.tq-q{margin-bottom:12px}.tq-tag{display:inline-block;font-size:12px;font-weight:700;color:#0d5a8c;background:#e5eff6;border-radius:8px;padding:2px 9px;margin-bottom:6px}
.tq-jp{font-family:var(--fjp);font-size:21px;line-height:1.9;color:#17222c}.tq-jp rt,.tq-o rt{font-size:.5em;color:#2f6ea8}
.tq-qvn{color:#2f6ea8;font-weight:600;font-size:14.5px;margin-top:2px}
.tq-img{display:grid;place-items:center;background:#fff;border:1px solid #dbe2e7;border-radius:14px;padding:10px;margin-bottom:12px}.tq-img img{max-height:200px;max-width:100%;object-fit:contain}
.tq-opts{display:grid;gap:9px}
.tq-o{all:unset;box-sizing:border-box;display:flex;align-items:center;gap:12px;width:100%;padding:11px 14px;border:1.5px solid #dbe2e7;border-radius:12px;background:#fff;cursor:pointer;transition:border-color .15s,background .15s,transform .1s}
.tq-o:hover:not([disabled]){border-color:#0d5a8c;background:#f5f9fc}.tq-o:active:not([disabled]){transform:scale(.99)}
.tq-l{flex:none;width:30px;height:30px;border-radius:50%;background:#17222c;color:#fff;font-weight:800;display:grid;place-items:center;font-size:14px}
.tq-t{flex:1;min-width:0}.tq-t .jp{font-family:var(--fjp);font-size:17px;line-height:1.75;display:block}.tq-t small{display:block;color:#5a6873;font-size:13px;line-height:1.35}
.tq-o em{font-style:normal;font-weight:900;font-size:20px}
.tq-o.ok{border-color:#1d7a4b;background:#e1f3e9}.tq-o.ok .tq-l{background:#1d7a4b}.tq-o.ok em{color:#1d7a4b}
.tq-o.ng{border-color:#c42f66;background:#fbe6ee}.tq-o.ng .tq-l{background:#c42f66}.tq-o.ng em{color:#c42f66}
.tq-o.dim{opacity:.55}.tq-o[disabled]{cursor:default}
.tq-ex{margin-top:12px;border-radius:12px;padding:11px 14px;font-size:14.5px}.tq-ex.ok{background:#e1f3e9;border:1px solid #b9dfc9}.tq-ex.ng{background:#fdf2f6;border:1px solid #f1c4d4}
.tq-ex b{display:block;font-size:15.5px;margin-bottom:2px}.tq-ex.ok b{color:#1d7a4b}.tq-ex.ng b{color:#c42f66}.tq-ex p{margin:0;color:#30414e;line-height:1.55}
.tq-next{all:unset;display:block;margin:12px 0 0 auto;background:#0d5a8c;color:#fff;font-weight:800;padding:11px 22px;border-radius:12px;cursor:pointer}
.tq-res{display:flex;align-items:center;gap:22px;flex-wrap:wrap}
.tq-ring{--p:0;width:120px;height:120px;border-radius:50%;background:conic-gradient(#1d7a4b calc(var(--p)*1%),#e5eff6 0);display:grid;place-items:center;flex:none}
.tq-ring b{width:94px;height:94px;border-radius:50%;background:#fff;display:grid;place-items:center;font-size:34px;font-weight:800;color:#17222c;line-height:1}.tq-ring small{font-size:16px;color:#5a6873}
.tq-res>div:last-child{flex:1;min-width:240px}.tq-res h3{margin:0 0 4px;font-size:19px}.tq-res p{margin:0 0 12px;color:#5a6873;font-size:14px}
.tq-acts{display:flex;flex-wrap:wrap;gap:8px}.tq-acts button{all:unset;cursor:pointer;font-weight:700;font-size:14px;padding:9px 14px;border-radius:10px;background:#e5eff6;color:#0d5a8c}.tq-acts .tq-again{background:#c42f66;color:#fff}
@media (max-width:640px){.tq{padding:14px 12px!important}.tq-h b{font-size:17px}.tq-jp{font-size:18px}.tq-t .jp{font-size:16px}.tq-o{padding:9px 11px;gap:10px}.tq-res{gap:14px}.tq-ring{width:96px;height:96px}.tq-ring b{width:74px;height:74px;font-size:27px}}
@media (max-width:880px){.trialfab{right:10px;gap:8px}.trialfab a{width:40px;height:40px}.trialfab a svg{width:18px;height:18px}.trialbar .tb-s{display:none}.jx-side{top:auto!important;height:auto!important}.tp-grid{grid-template-columns:1fr}.trialfab{bottom:calc(84px + env(safe-area-inset-bottom))}}
@media (max-width:640px){.jx-mtop{top:var(--tbh)!important}.tprice{padding:14px 12px!important}.tprice .tp-h{margin-bottom:12px}.tprice .tp-h b{font-size:17px}.tprice .tp-h .jpt{font-size:12px}.tp-pledge{margin:6px 0 0;font-size:12px;padding:4px 10px}.tp-grid{grid-template-columns:1fr 1fr!important;gap:8px}.tp-card{padding:13px 10px 10px;border-radius:12px}.tp-card h4{font-size:14px}.tp-card p{font-size:11.5px;margin-bottom:6px;line-height:1.4}.tp-price b{font-size:23px}.tp-price span{font-size:12px}.tp-price small{display:block;margin-left:0;font-size:11px}.tp-hot{font-size:10.5px;top:-9px;right:8px;padding:2px 7px}.tp-reg{display:block;text-align:center;margin-top:10px;padding:10px 14px;font-size:14.5px}}
</style>'''
    i = s.index('</head>'); s = s[:i] + CSS + s[i:]   # </head> đầu tiên = trang chính
    s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + BAR, s, count=1)

    # ---------- 7. kiểm tra: không còn nội dung bị khoá ----------
    assert slide_url not in s and '1RO-eu7-JmugTLkHC4dZ26KxrmVhV723o' not in s, 'còn link slide'
    assert '/app/slides/tongon' not in s and 'TONGON' not in s, 'còn slide tổng ôn'
    for k in doc_locked: assert f'id="src-{k}"' not in s, ('còn nội dung tài liệu', k)
    assert not [x for x in doc_probe if x in s], 'còn đoạn nội dung tài liệu khoá'
    assert all(v[3] in OPEN_VOCAB_CH for v in V)
    leak_eq = sum(1 for im in eq_locked if im and im in s)
    assert leak_eq == 0, ('còn ảnh thiết bị khoá', leak_eq)
    bad = [v for v in locked_ids if v in s]
    assert not bad, ('còn ID video khoá', bad)
    open_txt = {q.get(f) for e in exd['exams'].values() for q in e['questions'] for f in ('evi', 'jp', 'ejp')}
    OPEN_BLOB = '\n'.join(t for t in open_txt if t)   # nội dung trùng với đề mở thì được phép còn
    lk = [q for q in locked_q]
    leak = [q[f][:40] for q in lk for f in ('evi', 'jp', 'ejp') if q.get(f) and len(q[f]) > 25 and q[f] not in OPEN_BLOB and q[f] in s]
    assert not leak, ('còn giải thích của đề khoá', leak[:3])
    leak_img = sum(1 for im in removed_imgs if im and im in s)
    assert leak_img == 0, ('còn ảnh của đề khoá', leak_img)

    # ---------- 8. ghi file ----------
    out = os.path.join(PUB, 'trial'); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    data = s.encode('utf-8')
    if len(data) <= LIMIT and False:   # luôn chia p1/p2 cho khớp file trên repo
        open(os.path.join(out, 'index.html'), 'wb').write(data)
        files = ['index.html']
    else:
        cut = data.index(b'\n', len(data) // 2) + 1
        open(os.path.join(out, 'p1.html'), 'wb').write(data[:cut])
        open(os.path.join(out, 'p2.html'), 'wb').write(data[cut:])
        files = ['p1.html', 'p2.html']
    print(f'build_demo ok · {len(data):,} byte → trial/{"+".join(files)} · khoá {len(locked_ids)} video, '
          f'{len(locked_q)} câu hỏi, {len(removed_imgs)} ảnh đề, {len(v_locked)} từ vựng, {len(eq_locked)} thiết bị, tài liệu {doc_locked}')

if __name__ == '__main__':
    main()
