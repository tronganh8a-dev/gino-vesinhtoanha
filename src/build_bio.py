import re,base64
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
b64=lambda p,t: f'data:{t};base64,'+base64.b64encode(open(p,'rb').read()).decode()
logo=b64(R+'src/bio/logo.png','image/png')
cov={a:b64(R+f'src/bio/{n}.jpg','image/jpeg') for a,n in {'Bìa giáo trình Vệ sinh toà nhà':'vstn','Bìa giáo trình Khách sạn':'khachsan','Bìa giáo trình Chế biến thực phẩm':'chebien','Logo JAC (Xây dựng)':'jac','Bìa sách いろどり':'irodori'}.items()}
teacher=b64(R+'public/pub/or/teacher.webp','image/webp'); sky=b64(R+'public/pub/or/sky.webp','image/webp')
C=[('vesinh.anhtrongtokuteigino.com/trial/','Bìa giáo trình Vệ sinh toà nhà','GINO 1','Vệ sinh toà nhà','ビルクリーニング'),
   ('khachsan.anhtrongtokuteigino.com/trial/','Bìa giáo trình Khách sạn','GINO 1','Khách sạn','宿泊'),
   ('chebien.anhtrongtokuteigino.com/trial/','Bìa giáo trình Chế biến thực phẩm','GINO 1','Chế biến thực phẩm','飲食料品製造業'),
   ('xaydung.anhtrongtokuteigino.com/trial/','Logo JAC (Xây dựng)','GINO 1','Xây dựng','建設'),
   ('khovan.anhtrongtokuteigino.com/trial/',None,'GINO 1','Logistics · Kho vận','物流倉庫'),
   ('jft-dungthu.tronganh8a.workers.dev/','Bìa sách いろどり','TIẾNG NHẬT','JFT-Basic','いろどり')]
cards=''
for u,alt,k,t,jp in C:
    im=f'<img class="bk" src="{cov[alt]}" alt="" width="58" height="78">' if alt else '<span class="bk ph"><b>物流</b></span>'
    cards+=f'<a class="c" href="https://{u}" target="_blank" rel="noopener">{im}<span class="ct"><small>{k}</small><b>{t}</b><span class="jp">{jp}</span></span><span class="go">↗</span></a>\n'
FB='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.5H16l.4-3h-2.9V8.6c0-.87.25-1.46 1.5-1.46h1.6V4.46A21 21 0 0 0 14.3 4.3c-2.3 0-3.9 1.4-3.9 4v2.2H8v3h2.4V21z"/></svg>'
TT='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.6 5.8A4.3 4.3 0 0 1 15.5 3h-3.1v12.4a2.6 2.6 0 1 1-2.6-2.6c.27 0 .53.04.78.12V9.7a5.8 5.8 0 1 0 5 5.7V9.1a7.4 7.4 0 0 0 4.3 1.4V7.4a4.3 4.3 0 0 1-3.3-1.6z"/></svg>'
html=f'''<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Anh Trọng Dạy Gino</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="theme-color" content="#8fbbea">
<meta property="og:title" content="Anh Trọng Dạy Gino · Học thử miễn phí">
<meta property="og:description" content="Luyện thi Tokutei Gino (Vệ sinh toà nhà, Khách sạn, Chế biến thực phẩm, Xây dựng, Logistics) và JFT-Basic.">
<meta property="og:image" content="https://vesinh.anhtrongtokuteigino.com/pub/brand/og.png">
<meta name="description" content="Vương Trọng Anh · Anh Trọng Dạy Gino — luyện thi Tokutei Gino và JFT-Basic. Học thử miễn phí các khoá học.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600&family=Klee+One:wght@600&display=swap">
<style>
:root{{--ink:#14263a;--mut:#5f7184;--navy:#0d3b66;--frame:#f1f4f8;--line:#e1e8f0;--or:#ea8a5e;--card:#fff;
 --f:"Lexend","Segoe UI",system-ui,sans-serif;--jp:"Klee One","Hiragino Maru Gothic ProN","Yu Gothic",sans-serif;color-scheme:light}}
*{{box-sizing:border-box}}
html,body{{margin:0}}
body{{min-height:100vh;font-family:var(--f);color:var(--ink);background:#dcd8d3;line-height:1.45}}
.frame{{max-width:560px;margin:0 auto;background:var(--frame);min-height:100vh;padding-left:max(12px,env(safe-area-inset-left,0px));padding-right:max(12px,env(safe-area-inset-right,0px));padding-block:12px 30px;display:grid;gap:16px;align-content:start}}
@media (min-width:640px){{body{{padding:40px 0}}.frame{{border-radius:40px;min-height:0;padding:14px 14px 28px;box-shadow:0 40px 80px -40px rgba(40,30,20,.55)}}}}
/* khối trời mây */
.hero{{position:relative;overflow:hidden;border-radius:30px;background:#8fbbea url({sky}) center bottom/cover no-repeat;padding:14px 16px 0;min-height:430px;isolation:isolate}}
.top{{display:flex;align-items:center;justify-content:space-between;gap:8px;position:relative;z-index:3}}
.brand{{display:flex;align-items:center;background:rgba(255,255,255,.93);border-radius:24px;padding:8px 16px;box-shadow:0 8px 24px -14px rgba(13,59,102,.4)}}
.logo{{width:128px;height:26px;background:url({logo}) left center/contain no-repeat}}
.soc{{display:flex;gap:6px}}
.soc a{{width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.93);color:var(--ink)}}
.soc svg{{width:18px;height:18px}}.soc a.fb{{color:#1877f2}}
.hero h1{{position:relative;z-index:2;margin:22px 0 2px;font-weight:400;font-size:40px;line-height:1.02;letter-spacing:-.02em;color:#fff;text-shadow:0 4px 30px rgba(20,70,140,.25)}}
.role{{position:relative;z-index:2;color:#fff;font-weight:300;font-size:14px;text-shadow:0 1px 10px rgba(15,40,80,.3)}}
.teacher{{position:absolute;right:-18px;bottom:0;height:300px;z-index:1;filter:drop-shadow(0 20px 30px rgba(10,50,110,.35));pointer-events:none;user-select:none}}
.cred{{position:relative;z-index:2;list-style:none;margin:18px 0 16px;padding:0;display:grid;gap:6px;width:52%}}
.cred li{{background:rgba(255,255,255,.45);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.6);border-radius:16px;padding:7px 12px}}
.cred b{{display:block;font-weight:500;font-size:13.5px;line-height:1.25}}.cred small{{display:block;font-size:11px;color:#34465a}}
/* tiêu đề mục */
h2{{margin:4px 6px 8px;font-weight:500;font-size:20px;display:flex;align-items:baseline;gap:8px;letter-spacing:-.01em}}
h2 small{{font-family:var(--jp);font-weight:600;font-size:12px;color:var(--mut);letter-spacing:.08em}}
/* khoá học */
.cs{{display:grid;gap:8px}}
.c{{display:grid;grid-template-columns:58px 1fr 44px;gap:12px;align-items:center;padding:10px 10px 10px 12px;border-radius:22px;background:var(--card);text-decoration:none;color:var(--ink);box-shadow:0 12px 30px -24px rgba(13,59,102,.5);transition:transform .15s}}
.c:hover{{transform:translateY(-2px)}}
.bk{{width:58px;height:78px;border-radius:8px;object-fit:cover;background:#fff;box-shadow:0 4px 12px -4px rgba(13,43,64,.35);display:block}}
.bk.ph{{display:grid;place-items:center;background:linear-gradient(160deg,#5f9be6,#a3cdf2)}}.bk.ph b{{font-family:var(--jp);color:#fff;font-size:17px}}
.ct{{display:grid;gap:1px;min-width:0}}
.ct small{{font-size:11px;color:var(--mut);letter-spacing:.06em}}
.ct b{{font-weight:500;font-size:16.5px;line-height:1.25}}
.ct .jp{{font-family:var(--jp);font-weight:600;font-size:12.5px;color:var(--mut)}}
.go{{width:44px;height:44px;border-radius:50%;background:var(--frame);display:grid;place-items:center;font-size:17px;color:var(--ink);transition:background .15s,color .15s}}
.c:hover .go{{background:var(--navy);color:#fff}}
.cta{{display:flex;align-items:center;justify-content:center;gap:12px;padding:16px;border-radius:99px;background:var(--navy);color:#fff;font-weight:500;font-size:16px;text-decoration:none;box-shadow:0 14px 30px -12px rgba(8,40,80,.6)}}
.cta i{{font-style:normal;color:var(--or)}}
.cta+.sub{{text-align:center;color:var(--mut);font-size:12.5px;font-weight:300;margin:-8px 0 0}}
/* hồ sơ */
.cv{{display:grid;gap:8px}}
.cv div{{background:var(--card);border-radius:20px;padding:12px 16px;box-shadow:0 12px 30px -26px rgba(13,59,102,.5)}}
.cv b{{display:block;font-weight:500;font-size:15px}}
.cv .jp{{font-family:var(--jp);font-weight:600;color:var(--mut);font-size:12.5px}}
.cv p{{margin:2px 0 0;color:var(--mut);font-size:13.5px;font-weight:300}}
.note{{text-align:center;color:var(--mut);font-size:12px;font-weight:300;margin:0}}
a:focus-visible{{outline:3px solid var(--or);outline-offset:2px}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.hero h1,.teacher,.cred,.cs{{animation:up .7s ease both}}.teacher{{animation-delay:.1s}}.cred{{animation-delay:.15s}}.cs{{animation-delay:.2s}}
@media (max-width:370px){{.hero h1{{font-size:34px}}.teacher{{height:260px}}.cred{{width:56%}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
</style>
</head>
<body>
<main class="frame">
  <section class="hero">
    <div class="top">
      <div class="brand"><div class="logo" role="img" aria-label="Anh Trọng Dạy Gino"></div></div>
      <div class="soc"><a class="fb" href="https://www.facebook.com/anh.trongg.2024/" target="_blank" rel="noopener" aria-label="Facebook">{FB}</a><a href="https://www.tiktok.com/@anhtrong.daygino" target="_blank" rel="noopener" aria-label="TikTok">{TT}</a></div>
    </div>
    <h1>Vương<br>Trọng Anh</h1>
    <div class="role">Trọng Anh sensei · Luyện thi Gino &amp; JFT</div>
    <img class="teacher" src="{teacher}" alt="Thầy Trọng Anh" draggable="false">
    <ul class="cred"><li><b>JLPT N1</b></li><li><b>Tốt nghiệp Xuất sắc</b><small>Đại học Hà Nội</small></li><li><b>Học bổng Chính phủ</b><small>MEXT · ĐH Sư phạm Osaka</small></li><li><b>5 năm</b><small>giảng dạy tiếng Nhật</small></li></ul>
  </section>

  <section aria-labelledby="kh">
    <h2 id="kh">Học thử miễn phí <small>無料体験</small></h2>
    <div class="cs">
{cards}    </div>
  </section>

  <a class="cta" href="https://www.facebook.com/anh.trongg.2024/" target="_blank" rel="noopener">Đăng ký khoá học đầy đủ <i>↗</i></a>
  <p class="sub">Nhắn anh Trọng qua Facebook</p>

  <section aria-labelledby="hs">
    <h2 id="hs">Hồ sơ giảng viên <small>経歴</small></h2>
    <div class="cv">
      <div><b>Học bổng Chính phủ Nhật Bản (MEXT)</b><span class="jp">国費留学生・大阪教育大学</span><p>Du học tại Đại học Giáo dục Osaka, 10/2022 – 08/2023.</p></div>
      <div><b>Tốt nghiệp xuất sắc khoa tiếng Nhật, Đại học Hà Nội</b><p>4 lần liên tiếp nhận học bổng khuyến khích học tập.</p></div>
      <div><b>JLPT N1 · Boki 3 · IT Passport</b><span class="jp">日本語能力試験N1・簿記3級・ITパスポート</span></div>
      <div><b>Kinh nghiệm giảng dạy N5 – N2</b><p>Hiện dạy luyện thi Tokutei Gino và JFT-Basic.</p></div>
      <div><b>Tuyển dụng &amp; thủ tục hành chính tại Nhật</b><p>Làm nhân sự, hồ sơ tư cách lưu trú cho người lao động Việt Nam tại Osaka.</p></div>
    </div>
  </section>

  <p class="note">© Anh Trọng Dạy Gino · Osaka</p>
</main>
</body>
</html>
'''
open(R+'public/pub/anhtrong/index.html','w').write(html); print(len(html)//1024,'KB')
