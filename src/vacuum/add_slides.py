"""Chèn 2 slide minh hoạ máy hút bụi vào public/app/slides/c2a.html (11/12/2026).

Ảnh: tạo bằng ChatGPT theo yêu cầu của anh (phong cách tranh phẳng, không chữ), cắt sẵn ở src/vacuum/:
  t1–t4 = 4 loại máy (ポッド型 · アップライト型 · ウエット型 · ハンディ型)
  s1–s6 = 6 bước dùng máy hút bụi khô dạng thùng (s2 đã xoá mũi tên cong, slide tự vẽ mũi tên thẳng đi–về)
Slide A: sau slide "Bốn loại máy hút bụi (5/5)" — 4 thẻ tranh, bấm → hiện từng thẻ.
Slide B: sau slide kiến thức "Rút phích & cuộn dây gọn" — màn chiếu kiểu video 6 bước (→ sang bước,
         nút ▶ tự chạy, mỗi bước 4,5 giây, ảnh phóng chậm + chuyển mờ).
Chạy lại được: script gỡ 2 slide cũ (data-av) trước khi chèn.
"""
import base64, io, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'src/vacuum')
DECK = os.path.join(ROOT, 'public/app/slides/c2a.html')


def b64(name, w):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    bio = io.BytesIO(); im.save(bio, 'WEBP', quality=84, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(bio.getvalue()).decode()


def rb(s):
    return re.sub(r'([一-龯々〆〇ヵヶ]+)\[([^\]]+)\]', r'<ruby>\1<rt>\2</rt></ruby>', s)


TYPES = [  # (ảnh, tên Nhật, tên Việt, dùng cho — Nhật, Việt) — theo giáo trình tr.34
    ('t1.png', 'ポッド型[がた]', 'Máy hút bụi khô dạng thùng', 'ツルツルした床[ゆか]', 'sàn trơn bóng'),
    ('t2.png', 'アップライト型[がた]', 'Máy hút bụi thảm dạng đứng', 'カーペット', 'thảm'),
    ('t3.png', 'ウエット型[がた]', 'Máy hút nước bẩn', '汚水[おすい]の回収[かいしゅう]', 'thu hồi nước bẩn'),
    ('t4.png', 'ハンディ型[がた]', 'Máy hút bụi cầm tay', '狭[せま]い場所[ばしょ]・電源[でんげん]のない場所[ばしょ]', 'chỗ hẹp, chỗ không có ổ điện'),
]

STEPS = [  # (ảnh, Nhật — theo lời trong giáo trình tr.35–37, Việt)
    ('s1.png', 'コードを伸[の]ばし、プラグを電源[でんげん]に挿[さ]してから清掃[せいそう]をはじめる',
     'Duỗi dây ra, cắm phích vào nguồn điện rồi mới bắt đầu hút.'),
    ('s2.png', '往復[おうふく]で2秒[びょう]ほど。真[ま]っ直[す]ぐ往復[おうふく]してから横[よこ]にずらし、ヘッド幅[はば]を重[かさ]ねる',
     'Mỗi lượt đi–về khoảng 2 giây. Đẩy thẳng đi–về rồi dịch sang ngang, chồng mép đầu hút.'),
    ('s3.png', '本体[ほんたい]は手[て]で持[も]って移動[いどう]。ホースを引[ひ]っ張[ぱ]ってはダメ。電源[でんげん]から離[はな]れていくように進[すす]む',
     'Di chuyển thân máy thì xách bằng tay, không kéo ống. Đi dần ra xa ổ điện.'),
    ('s4.png', 'ノズルを幅木[はばき]にぶつけない。ホースをコーナーや家具[かぐ]に引[ひ]っ掛[か]けない',
     'Đầu hút không va vào len chân tường; ống không vướng góc tường, đồ đạc.'),
    ('s5.png', '作業[さぎょう]が終[お]わったらプラグを持[も]って電源[でんげん]から引[ひ]き抜[ぬ]く（コードを引[ひ]っ張[ぱ]らない）',
     'Làm xong thì cầm phích mà rút khỏi ổ điện, không kéo dây.'),
    ('s6.png', 'コードを伸[の]ばし切[き]り、根元[ねもと]からタオルで拭[ふ]き、ねじれないように巻[ま]き取[と]る',
     'Duỗi hết dây, lau bằng khăn từ gốc dây, cuộn lại không để xoắn.'),
]
KB = ['30% 30%', '60% 70%', '70% 40%', '50% 80%', '75% 45%', '55% 70%']  # điểm phóng của từng bước

CSS = '''<style id="av-css">
.av4 .av4g{display:grid;grid-template-columns:repeat(4,1fr);gap:22px;height:calc(100% - 96px)}
.av4c{background:#fff;border:2px solid var(--line,#dde6ee);border-radius:22px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 12px 30px -18px rgba(13,43,64,.35)}
.av4i{flex:1;min-height:0;background:#fff;display:flex;align-items:flex-end;justify-content:center;overflow:hidden}
.av4i img{height:100%;width:auto;max-width:100%;object-fit:cover;object-position:50% 100%}
.av4t{padding:14px 18px 18px;border-top:2px solid var(--line,#dde6ee)}
.av4t .ja.nm{font-size:30px;font-weight:700;color:var(--c);line-height:1.5}
.av4t .vn.nm{font:700 20px/1.35 Quicksand;color:#0d2b40;margin-bottom:8px}
.av4t .us{font-size:20px;line-height:1.6}.av4t .us .vn{display:block;font:600 17px/1.4 Quicksand;color:var(--sub,#5b6f80)}
.avv .avv-w{display:flex;gap:34px;height:calc(100% - 96px)}
.avv-f{position:relative;flex:none;width:880px;height:736px;border-radius:24px;overflow:hidden;background:#fff;box-shadow:0 16px 40px -20px rgba(13,43,64,.45);border:2px solid var(--line,#dde6ee)}
.avv-p{position:absolute;inset:0;opacity:0;transition:opacity .7s}
.avv-p.on{opacity:1}
.avv-k{position:absolute;inset:0;transform-origin:var(--o,50% 50%)}
.avv-p.on .avv-k{animation:avvkb 6s ease-out forwards}
@keyframes avvkb{from{transform:scale(1)}to{transform:scale(1.09)}}
.avv-k img{width:100%;height:100%;object-fit:contain;display:block}
.avv-k svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.avv-arw{animation:avvar 2s ease-in-out infinite}
@keyframes avvar{0%,100%{transform:translate(-6px,-10px)}50%{transform:translate(6px,10px)}}
.avv-chip rt{color:#fff}.avv-chip{position:absolute;left:79%;top:50%;background:#c42f66;color:#fff;border-radius:999px;padding:10px 16px 4px;font:700 24px/1.6 'Klee One',Quicksand,sans-serif;box-shadow:0 6px 14px -6px rgba(196,47,102,.7)}
.avv-bar{position:absolute;left:0;right:0;bottom:0;height:6px;background:rgba(13,43,64,.08)}
.avv-bar i{display:block;height:100%;width:0;background:var(--c)}
.avv.play .avv-bar i{animation:avvbar 4.5s linear}
@keyframes avvbar{from{width:0}to{width:100%}}
.avv-r{flex:1;min-width:0;display:flex;flex-direction:column;gap:20px}
.avv-dots{display:flex;gap:10px}
.avv-dots button{width:52px;height:52px;border-radius:50%;border:2px solid var(--line,#dde6ee);background:#fff;color:#5b6f80;font:800 22px Quicksand;cursor:pointer}
.avv-dots button.on{background:var(--c);border-color:var(--c);color:#fff}
.avv-dots button.ok{border-color:var(--c);color:var(--c)}
.avv-cs{position:relative;flex:1;min-height:0}
.avv-c{position:absolute;inset:0;opacity:0;transform:translateY(12px);transition:opacity .5s,transform .5s;pointer-events:none}
.avv-c.on{opacity:1;transform:none}
.avv-c .no{font:800 22px Quicksand;color:var(--c);margin-bottom:10px}
.avv-c .ja{font-size:34px;line-height:1.95;color:#0d2b40}
.avv-c .vn{margin-top:16px;font:600 25px/1.55 Quicksand;color:#2c4a60}
.avv-play{align-self:flex-start;border:0;border-radius:999px;background:#0d3a63;color:#fff;font:700 21px Quicksand;padding:12px 26px;cursor:pointer}
.avv-m{display:none}
</style>'''

JS = '''<script id="av-js">(function(){
[].forEach.call(document.querySelectorAll('.avv'),function(sl){
  var M=[].slice.call(sl.querySelectorAll('.avv-m')),P=sl.querySelectorAll('.avv-p'),C=sl.querySelectorAll('.avv-c'),D=sl.querySelectorAll('.avv-dots button'),pb=sl.querySelector('.avv-play'),bar=sl.querySelector('.avv-bar i'),cur=-1,t=null;
  function idx(){var n=0;M.forEach(function(m){if(!m.classList.contains('hid'))n++;});return n;}
  function draw(){var k=idx();if(k===cur)return;cur=k;
    [].forEach.call(P,function(p,i){var on=i===k;if(on&&!p.classList.contains('on')){var a=p.querySelector('.avv-k');a.style.animation='none';void a.offsetWidth;a.style.animation='';}p.classList.toggle('on',on);});
    [].forEach.call(C,function(c,i){c.classList.toggle('on',i===k);});
    [].forEach.call(D,function(d,i){d.classList.toggle('on',i===k);d.classList.toggle('ok',i<k);});
    if(sl.classList.contains('play')){bar.style.animation='none';void bar.offsetWidth;bar.style.animation='';}}
  function stop(){if(!t&&!sl.classList.contains('play'))return;clearInterval(t);t=null;sl.classList.remove('play');pb.textContent='▶ Xem như video';}
  function nx(){document.getElementById('bNext').click();}
  function pv(){document.getElementById('bPrev').click();}
  pb.addEventListener('click',function(e){e.stopPropagation();
    if(t){stop();return;}
    while(idx()>0)pv(); cur=-1; sl.classList.add('play'); pb.textContent='❚❚ Dừng'; draw();
    t=setInterval(function(){if(!sl.classList.contains('on')||idx()>=M.length){stop();return;}nx();},4500);});
  [].forEach.call(D,function(d,i){d.addEventListener('click',function(e){e.stopPropagation();stop();var g=0;while(idx()<i&&g++<9)nx();while(idx()>i&&g++<18)pv();});});
  new MutationObserver(function(){draw();if(t&&!sl.classList.contains('on'))stop();}).observe(sl,{attributes:true,subtree:true,attributeFilter:['class']});
  draw();
});})();</script>'''


def slide_a(logo):
    cards = ''.join(
        f'<div class="av4c fx"><div class="av4i"><img src="{b64(f, 560)}" alt=""></div>'
        f'<div class="av4t"><div class="ja nm">{rb(jp)}</div><div class="vn nm">{vn}</div>'
        f'<div class="us"><span class="ja">{rb(uj)}</span><span class="vn">{uv}</span></div></div></div>'
        for f, jp, vn, uj, uv in TYPES)
    return (f'<section class="sl av4" data-av="1" style="--c:#12808a" data-t="Bốn loại máy hút bụi · tranh minh hoạ">'
            f'<div class="hd"><span class="dn">Đoạn 1</span><h2>Bốn loại <ruby>掃除機<rt>そうじき</rt></ruby></h2></div>'
            f'<div class="av4g">{cards}</div>{logo}</section>')


ARROW = ('<svg viewBox="0 0 532 445"><defs><marker id="avh" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto-start-reverse">'
         '<path d="M0 0 L10 5 L0 10 Z" fill="#c42f66"/></marker></defs><g class="avv-arw">'
         '<line x1="402" y1="296" x2="452" y2="383" stroke="#c42f66" stroke-width="6" stroke-linecap="round" marker-start="url(#avh)" marker-end="url(#avh)"/></g></svg>'
         '<span class="avv-chip"><ruby>往復<rt>おうふく</rt></ruby> 2<ruby>秒<rt>びょう</rt></ruby></span>')


def slide_b(logo):
    pan = ''.join(
        f'<div class="avv-p"><div class="avv-k" style="--o:{KB[i]}"><img src="{b64(f, 1000)}" alt="">'
        f'{ARROW if i == 1 else ""}</div></div>' for i, (f, _, _) in enumerate(STEPS))
    caps = ''.join(f'<div class="avv-c"><div class="no">Bước {i + 1}</div><div class="ja">{rb(jp)}</div><div class="vn">{vn}</div></div>'
                   for i, (_, jp, vn) in enumerate(STEPS))
    dots = ''.join(f'<button type="button">{i + 1}</button>' for i in range(len(STEPS)))
    marks = '<i class="fx avv-m"></i>' * (len(STEPS) - 1)
    return (f'<section class="sl avv" data-av="2" style="--c:#12808a" data-t="Máy hút bụi khô dạng thùng · cả quy trình">'
            f'<div class="hd"><span class="dn">Đoạn 2–4</span><h2>Cả quy trình dùng máy hút bụi khô dạng thùng</h2></div>'
            f'<div class="avv-w"><div class="avv-f">{pan}<div class="avv-bar"><i></i></div></div>'
            f'<div class="avv-r"><div class="avv-dots">{dots}</div><div class="avv-cs">{caps}</div>'
            f'<button type="button" class="avv-play">▶ Xem như video</button></div></div>{marks}{logo}</section>')


def main():
    s = open(DECK, encoding='utf-8').read()
    s = re.sub(r'<section class="sl [^"]*" data-av="\d".*?</section>', '', s, flags=re.S)
    s = re.sub(r'<style id="av-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="av-js">.*?</script>', '', s, flags=re.S)
    logo = re.search(r'<img class="lg" src="[^"]+" alt="">', s).group(0)
    secs = [m.start() for m in re.finditer(r'<section class="sl', s)]

    def end_of(title):
        last = None
        for i, a in enumerate(secs):
            b = secs[i + 1] if i + 1 < len(secs) else s.index('</section>', a) + 10
            if f'data-t="{title}"' in s[a:a + 400]:
                last = a
        if last is None:
            sys.exit('không thấy slide: ' + title)
        return s.index('</section>', last) + len('</section>')

    # Slide A sau trang khung cuối "Bốn loại máy hút bụi" (5/5) — trước slide kiến thức
    pa = end_of('Bốn loại máy hút bụi')
    pb = end_of('Rút phích &amp; cuộn dây gọn · kiến thức')
    A, B = slide_a(logo), slide_b(logo)
    s = s[:pb] + B + s[pb:]
    s = s[:pa] + A + s[pa:]
    s = s.replace('</head>', CSS + '</head>', 1)
    i = s.rindex('</body>'); s = s[:i] + JS + s[i:]
    open(DECK, 'w', encoding='utf-8').write(s)
    print('ok', len(s) // 1024, 'KB', len(re.findall(r'<section class="sl', s)), 'slide')


if __name__ == '__main__':
    main()
