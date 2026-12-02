#!/usr/bin/env python3
"""Giáo trình song ngữ Vệ sinh toà nhà — bản in đen trắng kiểu trang Word (tranh giáo trình giữ màu).
Giống sách in app Chế biến thực phẩm / Logistics: bìa đen trắng tối giản, dấu chìm "Anh Trọng Dạy Gino" thưa.

Chạy:  python3 src/book/build_book.py          → out/book/GiaoTrinh_VSTN_SongNgu.pdf
       python3 src/book/build_book.py --memo   → out/book/GiaoTrinh_VSTN_SongNgu_GhiChep.pdf (2/3 nội dung, 1/3 kẻ dòng ghi chép)
Nguồn: bài học trong app (public/app/p1+p2, <script id="src-chN">): tranh giáo trình (.frame img), lời thoại/nguyên văn
(.line: .lname .ljp .lvn), từ vựng (.vtable). KHÔNG đưa phần giải thích của lớp (Điểm cốt lõi, Liên hệ đề thi, bảng so sánh…).
Font không nằm trong repo: BOOK_ASSETS (mặc định ../gino-butsuryu-app/book/assets: klee/, shippori/, quicksand-*.woff2).
Cần node + playwright, pdftotext, qpdf, bs4."""
import json, re, os, sys, subprocess, base64, html, io, hashlib
from PIL import Image
from bs4 import BeautifulSoup
H = os.path.dirname(os.path.abspath(__file__)) + '/'
ROOT = os.path.abspath(H + '../..') + '/'
MEMO = '--memo' in sys.argv
OUT = ROOT + 'out/book/'
os.makedirs(OUT, exist_ok=True)
A = os.environ.get('BOOK_ASSETS', os.path.abspath(ROOT + '../gino-butsuryu-app/book/assets')) + '/'
NODE = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
S = open(ROOT + 'public/app/p1.html', encoding='utf-8').read() + open(ROOT + 'public/app/p2.html', encoding='utf-8').read()

KAN = '[一-鿿々〆ヶ〇]'
def R(s): return re.sub('(' + KAN + r'+)\[([^\]]+)\]', r'<ruby>\1<rt>\2</rt></ruby>', s or '')
def plain(s): return re.sub(r'<[^>]+>', '', re.sub(r'\[[^\]]*\]', '', s or '')).strip()
esc = lambda s: html.escape(s or '', quote=False)

# tiếng Việt: không dùng từ tiếng Anh (thuật ngữ anh chốt 18/11)
VI_FIX = [(r'\bwax\b', 'sáp'), (r'\bpolisher\b', 'máy chà sàn'), (r'\bsqueegee\b', 'cây gạt kính'), (r'\btoilet\b', 'nhà vệ sinh'),
          (r'\bteamwork\b', 'làm việc nhóm'), (r'\bhandle\b', 'tay cầm'), (r'Ky hốt nước bẩn', 'Hót nước bẩn'), (r'[Kk]y hốt rác', 'hót rác'),
          (r'cái hốt nước bẩn', 'hót nước bẩn'), (r'cái hốt rác', 'hót rác cán dài'), (r'cái gạt nước kính', 'cây gạt kính')]
def V(s):
    for a, b in VI_FIX: s = re.sub(a, b, s or '', flags=re.I)
    return s

CHS = [(1, 'ビルクリーニング', 'Nhập môn nghề vệ sinh toà nhà'), (2, '日常清掃', 'Vệ sinh hằng ngày'), (3, '定期清掃', 'Vệ sinh định kỳ')]
NOTE = {'Khung đỏ', 'Chú thích', 'Chú thích (biển)', 'Bảng', 'Hình', 'Tiêu đề', 'Khung', 'Đoạn mở đầu'}

def who(n):
    n = (n or '').split(' — ')[0].strip()
    if n == '●': return '・'
    if n in NOTE: return '※'
    return n

def fonts(shippori=False):
    VR = "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB"
    f = open(A + 'klee.css').read().replace('url(./files/', f'url(file://{A}klee/')
    for w in (500, 600, 700):
        f += (f"@font-face{{font-family:QS;font-weight:{w};src:url(file://{A}quicksand-vietnamese-{w}-normal.woff2);unicode-range:{VR}}}"
              f"@font-face{{font-family:QS;font-weight:{w};src:url(file://{A}quicksand-latin-{w}-normal.woff2)}}\n")
    return f

os.makedirs(OUT + 'img', exist_ok=True)
def img_file(src):
    """ảnh base64 trong app → JPEG ≤1400px (file PDF nhẹ hơn nhiều)."""
    m = re.match(r'data:image/\w+;base64,(.*)', src, re.S)
    raw = base64.b64decode(m.group(1))
    fn = OUT + 'img/' + hashlib.md5(raw).hexdigest()[:12] + '.jpg'
    if not os.path.exists(fn):
        im = Image.open(io.BytesIO(raw))
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[-1]); im = bg
        im = im.convert('RGB')
        if im.width > 1400: im = im.resize((1400, int(im.height * 1400 / im.width)), Image.LANCZOS)
        im.save(fn, 'JPEG', quality=82, optimize=True)
    return 'file://' + fn

# ---------- đọc chương ----------
def chapter(ch):
    i = S.index(f'id="src-ch{ch}"'); j = S.index('</script>', i)
    return BeautifulSoup(S[S.index('>', i) + 1:j], 'html.parser').select('section.lesson')

def lesson_html(sec, key):
    h = sec.select_one('.lesson-head')
    kick = (h.select_one('.kicker') or h.select_one('.kick'))
    kick = kick.get_text(strip=True) if kick else ''
    title_vi = h.select_one('h1').get_text(strip=True)
    jt = h.select_one('.jp-title')
    jt = R(jt.decode_contents().strip()) if jt else ''
    out = [f'<div class="keep"><h2><span class="mk">@@{key}@@</span>{jt}<span>{esc(kick)} · {esc(title_vi)}</span></h2>']
    voc, seen, first = [], set(), True
    for dc in sec.select('.dcard'):
        imgs = dc.select('.frame img')
        lines = dc.select('.line')
        hd = dc.select_one('.dcard-head h3')
        head = f'<h3>{esc(hd.get_text(strip=True))}</h3>' if hd and (imgs or lines) else ''
        figs = ''.join(f'<figure><img src="{img_file(im["src"])}"></figure>' for im in imgs if im.get('src', '').startswith('data:'))
        rows = ''
        for l in lines:
            nm = l.select_one('.lname'); jp = l.select_one('.ljp'); vn = l.select_one('.lvn')
            w = who(nm.decode_contents() if nm else '')
            rows += (f'<div class="r"><div class="n">{R(w)}</div><div class="j">{R(jp.decode_contents().strip() if jp else "")}</div>'
                     f'<div class="v">{V(vn.decode_contents().strip() if vn else "")}</div></div>')
        for tr in dc.select('table.vtable tr'):
            w = tr.select_one('td.w'); m = tr.select_one('td.m')
            if not w or not m: continue
            k = plain(w.decode_contents())
            if k and k not in seen:
                seen.add(k); voc.append((R(w.decode_contents().replace('<b>', '').replace('</b>', '').strip()), V(m.get_text(' ', strip=True))))
        if not (figs or rows): continue
        blk = head + figs + rows
        if first:
            out.append(blk + '</div>'); first = False
        else:
            out.append(f'<div class="card">{blk}</div>')
    if first: out.append('</div>')
    if voc:
        cells = [f'<td class="w">{w}</td><td class="m">{esc(m)}</td>' for w, m in voc]
        if len(cells) % 2: cells.append('<td></td><td></td>')
        rows = ''.join(f'<tr>{cells[i]}{cells[i + 1]}</tr>' for i in range(0, len(cells), 2))
        out.append(f'<div class="vh">単語[たんご]<span>Từ vựng</span></div><table class="vo">{rows}</table>'.replace('単語[たんご]', R('単語[たんご]')))
    return ''.join(out)

body, toc = [], []
for ch, jp, vi in CHS:
    body.append(f'<section class="chap"><span class="mk">@@C{ch}@@</span><div class="cn">第{ch}章</div><h1>{jp}</h1><div class="cv">Chương {ch} · {vi}</div></section>')
    toc.append(('C', ch, jp, f'Chương {ch} · {vi}', f'C{ch}'))
    n = 0
    for sec in chapter(ch):
        if not sec.select('.dcard .frame img'): continue      # bỏ phần ôn tập / từ vựng tổng hợp / trắc nghiệm
        n += 1; key = f'L{ch}_{n}'
        h = sec.select_one('.lesson-head')
        jt = h.select_one('.jp-title'); kick = (h.select_one('.kicker') or h.select_one('.kick'))
        toc.append(('L', n, R(jt.decode_contents().strip()) if jt else '', h.select_one('h1').get_text(strip=True), key))
        body.append(lesson_html(sec, key))

def toc_html(P):
    o = '<section class="toc"><div class="th">目次<span>Mục lục</span></div>'
    for kind, k, jp, vi, key in toc:
        pg = P.get(key, '')
        if kind == 'C':
            o += f'<div class="tc"><span class="tn">第{k}章</span><span class="tt">{jp}<i>{esc(vi)}</i></span><span class="tp">{pg}</span></div>'
        else:
            o += f'<div class="tl"><span class="tn">{k}</span><span class="tt">{jp}<i>{esc(vi)}</i></span><span class="dots"></span><span class="tp">{pg}</span></div>'
    return o + '</section>'

CSS = '''
@page{size:A4;margin:18mm 16mm 16mm 16mm}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html{font-size:10pt}
body{margin:0;color:#111;font-family:QS,'Klee One',sans-serif;font-weight:500;line-height:1.55;background:#fff}
rt{font-size:.5em;font-weight:600;color:#333;-webkit-text-stroke:.012em #333}
.j,h1,h2,.tt,.vo .w,.vh{font-family:'Klee One',QS,serif}
.j b{-webkit-text-stroke:.05em #111}
.mk{font-size:1px;color:#fff;position:absolute}
.chap{break-before:page;padding-top:70mm;border-bottom:1.2pt solid #111;padding-bottom:10mm;margin-bottom:8mm;position:relative}
.cn{font-family:QS;font-weight:700;font-size:13pt;letter-spacing:.3em}
.chap h1{font-size:28pt;font-weight:600;line-height:1.6;margin:4mm 0 2mm}
.cv{font-size:13pt;font-weight:600}
h2{font-size:14pt;font-weight:600;margin:9mm 0 3mm;padding-bottom:1.5mm;border-bottom:.9pt solid #111;line-height:1.8;position:relative}
h2 span{display:block;font-family:QS;font-size:9.5pt;font-weight:600;color:#333;line-height:1.4}
h3{font-family:QS;font-size:10.5pt;font-weight:700;margin:6mm 0 2mm;padding-left:2.5mm;border-left:2.2pt solid #111;break-after:avoid}
.keep{break-inside:avoid}
figure{margin:2mm 0 3mm;text-align:center;break-inside:avoid}
figure img{max-width:86%;max-height:118mm;border:.4pt solid #bbb}
/* song ngữ 3 cột: người nói | Nhật | Việt */
.r{display:grid;grid-template-columns:12mm 1fr 41%;border-bottom:.4pt dotted #9a9a9a;break-inside:avoid}
.r .n{font-size:8pt;font-weight:700;padding:2.2mm 1mm 0 0;color:#333;line-height:1.3}
.r .j{font-weight:600;-webkit-text-stroke:.02em #111;font-size:1.04rem;line-height:2;padding:1mm 4mm 1mm 0}
.r .v{padding:1.8mm 0 1.8mm 4mm;border-left:.4pt solid #bdbdbd;font-size:8.8pt;line-height:1.55;color:#222}
.vh{margin:5mm 0 1.5mm;font-weight:600;font-size:10.5pt;break-after:avoid}
.vh span{font-family:QS;font-size:8.5pt;margin-left:2mm;color:#333}
table.vo{width:100%;border-collapse:collapse;font-size:9pt;margin-bottom:2mm}
.vo td{border-top:.4pt solid #111;border-bottom:.4pt solid #111;padding:1mm 2mm;vertical-align:middle}
.vo .w{font-weight:600;font-size:10pt;line-height:1.85;width:24%}
.vo .m{width:26%;line-height:1.35}
.vo tr td:nth-child(3){border-left:.4pt solid #bdbdbd}
.vo tr{break-inside:avoid}
.toc{break-after:page}
.toc .th{font-family:'Klee One';font-weight:600;font-size:20pt;border-bottom:1.2pt solid #111;padding-bottom:2mm;margin-bottom:4mm}
.toc .th span{font-family:QS;font-size:11pt;margin-left:4mm}
.tc{display:grid;grid-template-columns:18mm 1fr 12mm;margin:6mm 0 1mm;padding-bottom:1mm;border-bottom:.6pt solid #111;align-items:end;break-after:avoid}
.tc .tn{font-family:QS;font-weight:700}.tc .tt{font-weight:600;font-size:12pt;line-height:1.8}
.tl{display:grid;grid-template-columns:10mm auto 1fr 12mm;align-items:end;padding:.6mm 0;break-inside:avoid}
.tl .tn{font-family:QS;font-weight:700;font-size:9pt;padding-bottom:1mm}
.tl .tt{font-weight:600;font-size:10pt;line-height:1.75}
.tt i{font-style:normal;font-family:QS;font-weight:500;font-size:8.2pt;color:#333;margin-left:3mm}
.dots{border-bottom:.8pt dotted #777;margin:0 2mm 1.6mm}
.tp{font-family:QS;font-weight:600;text-align:right;font-size:9pt;padding-bottom:.6mm}
.colo{break-before:page;padding-top:90mm;text-align:center;font-size:9pt;line-height:1.9;color:#333}
'''
WM_POS = [(28, 22), (72, 40), (28, 60), (72, 80)]
WM_CSS = '''.wmk{position:fixed;inset:0;pointer-events:none;z-index:9}
.wmk div{position:absolute;transform:translate(-50%,-50%) rotate(-24deg);font-family:QS;font-weight:600;font-size:15pt;letter-spacing:.06em;color:#000;opacity:.07;white-space:nowrap}'''
WM = '<div class="wmk">' + ''.join(f'<div style="left:{x}%;top:{y}%">Anh Trọng Dạy Gino</div>' for x, y in WM_POS) + '</div>'
MEMO_CSS = '''
.main{width:66%}
.memo{position:fixed;top:0;bottom:0;right:0;width:31%;border-left:.5pt solid #999}
.memo i{position:absolute;left:3mm;right:0;height:0;border-top:.4pt solid #b5b5b5}
.r{grid-template-columns:10mm 1fr}
.r .v{grid-column:2;border-left:none;padding:0 0 1.6mm 3mm;font-size:8.6pt}
.r .j{padding:1mm 0 0}
figure img{max-width:100%;max-height:105mm}
.chap{padding-top:40mm}
.vo .w{width:26%}.vo .m{width:24%}
'''
COLO = ('<section class="colo"><b>Gino 1 · Vệ sinh toà nhà · Song ngữ Nhật – Việt</b><br>Anh Trọng Dạy Gino<br><br>'
        'Biên soạn song ngữ theo 全国ビルメンテナンス協会「目指せ！ビルクリーニング特定技能評価試験～学習テキスト～」<br>'
        'Bản quyền nội dung gốc thuộc 公益社団法人全国ビルメンテナンス協会. Tài liệu dùng nội bộ cho học viên.</section>')

def page(P):
    pre = WM
    if MEMO: pre += '<div class="memo">' + ''.join(f'<i style="top:{8 + k * 9}mm"></i>' for k in range(29)) + '</div>'
    inner = toc_html(P) + ''.join(body) + COLO
    return (f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>{fonts()}{CSS}{WM_CSS}{MEMO_CSS if MEMO else ""}</style></head>'
            f'<body>{pre}{"<div class=main>" + inner + "</div>" if MEMO else inner}</body></html>')

# ---------- bìa đen trắng (giống bìa sách Chế biến / Logistics) ----------
def seigaiha():
    tile = ''.join(f'<circle cx="30" cy="30" r="{k}" fill="none" stroke="#9a9a9a" stroke-width=".6"/>' for k in (30, 24, 18, 12, 6))
    return 'data:image/svg+xml;base64,' + base64.b64encode((f'<svg xmlns="http://www.w3.org/2000/svg" width="60" height="30" viewBox="0 0 60 30"><defs><g id="w">{tile}</g></defs>'
            '<use href="#w" x="-30" y="-15"/><use href="#w" x="30" y="-15"/><use href="#w" x="0" y="0"/></svg>').encode()).decode()
LOGO = 'data:image/png;base64,' + base64.b64encode(open(ROOT + 'public/pub/brand/logo-h.png', 'rb').read()).decode()
COVER = f'''<!doctype html><html><head><meta charset="utf-8"><style>{fonts()}
@page{{size:A4;margin:0}}body{{margin:0}}
.cv{{width:210mm;height:297mm;position:relative;overflow:hidden;background:#fff}}
.wave{{position:absolute;left:0;right:0;bottom:0;height:320px;background-image:url({seigaiha()});background-size:60px 30px;opacity:.45;-webkit-mask-image:linear-gradient(transparent,#000 75%)}}
.frame{{position:absolute;inset:34px;border:.8px solid rgba(0,0,0,.55)}}.frame:after{{content:'';position:absolute;inset:6px;border:.5px solid rgba(0,0,0,.25)}}
.mt{{position:absolute;left:96px;right:96px;top:330px}}
h1{{margin:0;font-family:QS;font-weight:700;font-size:64px;line-height:1.14;color:#111}}h1 i{{font-style:normal;font-weight:600;font-size:54px}}
.rule{{width:64px;height:1.2px;background:#111;margin:34px 0 22px}}
p{{margin:0;font-family:QS;font-weight:600;font-size:17px;letter-spacing:.06em;color:#444}}
.lg{{position:absolute;left:96px;bottom:96px}}.lg img{{height:44px;display:block;filter:grayscale(1) brightness(.2)}}
</style></head><body><div class="cv"><div class="wave"></div><div class="frame"></div>
<div class="mt"><h1>Gino 1<br><i>Vệ sinh toà nhà</i></h1><div class="rule"></div><p>Song ngữ Nhật – Việt</p></div>
<div class="lg"><img src="{LOGO}"></div></div></body></html>'''

HDR = ('<div style="width:100%;padding:0 16mm;font-size:7px;color:#444;font-family:sans-serif;display:flex;justify-content:space-between">'
       '<span>特定技能1号 ビルクリーニング · Giáo trình song ngữ</span><span>Anh Trọng Dạy Gino</span></div>')
FTR = '<div style="width:100%;text-align:center;font-size:8px;color:#222;font-family:sans-serif"><span class="pageNumber"></span></div>'

def pdf(src, dst, hf):
    js = OUT + 'pdf.js'
    open(js, 'w').write("""const {chromium}=require('playwright');(async()=>{const [s,d,hf,h,f]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+s,{waitUntil:'load',timeout:600000});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.pdf({path:d,preferCSSPageSize:true,printBackground:true,displayHeaderFooter:hf==='1',headerTemplate:h||'<span></span>',footerTemplate:f||'<span></span>',timeout:900000});await b.close()})();""")
    subprocess.run(['node', js, src, dst, '1' if hf else '0', HDR if hf else '', FTR if hf else ''], check=True, env=NODE)

def find(p):
    txt = subprocess.run(['pdftotext', p, '-'], capture_output=True, text=True).stdout
    P = {}
    for i, pg in enumerate(txt.split('\f'), 1):
        for m in re.findall(r'@@([CL][0-9_]+)@@', pg): P.setdefault(m, i)
    return P

if __name__ == '__main__':
    name = 'GiaoTrinh_VSTN_SongNgu' + ('_GhiChep' if MEMO else '')
    f = OUT + name + '.html'
    P = {}
    for _ in range(3):
        open(f, 'w', encoding='utf-8').write(page(P)); pdf(f, OUT + 'body.pdf', True)
        P2 = find(OUT + 'body.pdf')
        if P2 == P: break
        P = P2
    open(OUT + 'cover.html', 'w').write(COVER); pdf(OUT + 'cover.html', OUT + 'cover.pdf', False)
    dst = OUT + name + '.pdf'
    subprocess.run(['qpdf', '--empty', '--pages', OUT + 'cover.pdf', OUT + 'body.pdf', '--', dst], check=True)
    n = subprocess.run(['pdfinfo', dst], capture_output=True, text=True).stdout
    print('→', dst, re.search(r'Pages:\s+(\d+)', n).group(1), 'trang')
