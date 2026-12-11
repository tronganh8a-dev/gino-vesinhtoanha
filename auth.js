// Anh Trọng Dạy Gino · Vệ sinh toà nhà — đăng nhập phía máy chủ (Cloudflare Workers + static assets)
// Tài khoản: biến ACCOUNTS (Settings → Variables and Secrets), mỗi dòng 1 tài khoản:
//   tendangnhap:matkhau:Tên hiển thị        (Tên hiển thị có thể bỏ trống)
// Hoặc mỗi tài khoản 1 biến riêng (Secret): Name = TK_tendangnhap, Value = matkhau hoặc matkhau:Tên hiển thị.
// Khoá 1 bạn: xoá dòng/biến của bạn đó → Save → tạo deployment mới. Biến SECRET: chuỗi dài bất kỳ để ký cookie.
import { chatAPI } from './chat.js';
import { claim, check, drop, touch, newSid, deviceName, limited, failed, passed } from './session.js';
// Mỗi tài khoản chỉ 1 thiết bị: đăng nhập máy mới → máy cũ bị đăng xuất (session.js).
// Tài khoản được dùng nhiều máy (vd. tài khoản giáo viên): biến MULTI_DEVICE = "ten1,ten2" (tuỳ chọn).
const COOKIE = 'gino_s', DAYS = 30, enc = new TextEncoder();
const LOGIN = "<!DOCTYPE html>\n<html lang=\"vi\">\n<head>\n<meta charset=\"UTF-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n<title>Anh Trọng Dạy Gino · Luyện thi Tokutei Gino — Vệ sinh toà nhà</title>\n<meta name=\"robots\" content=\"noindex\"><meta name=\"theme-color\" content=\"#0d3b66\"><link rel=\"icon\" href=\"/pub/brand/favicon.ico\" sizes=\"any\"><link rel=\"icon\" type=\"image/png\" sizes=\"32x32\" href=\"/pub/brand/favicon-32.png\"><link rel=\"apple-touch-icon\" href=\"/pub/brand/apple-touch-icon.png\"><meta property=\"og:type\" content=\"website\"><meta property=\"og:site_name\" content=\"Anh Trọng Dạy Gino\"><meta property=\"og:title\" content=\"Anh Trọng Dạy Gino · Học và luyện thi Tokutei Gino Vệ sinh toà nhà\"><meta property=\"og:description\" content=\"Video bài giảng, tài liệu song ngữ, flashcard và bộ đề trên giao diện CBT.\"><meta property=\"og:image\" content=\"https://vesinh.anhtrongtokuteigino.com/pub/brand/og.png\"><meta property=\"og:image:width\" content=\"1200\"><meta property=\"og:image:height\" content=\"630\"><meta name=\"twitter:card\" content=\"summary_large_image\">\n<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\"><link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n<link href=\"https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600&family=M+PLUS+Rounded+1c:wght@400;500;700;800&display=swap\" rel=\"stylesheet\">\n<style>\n*{box-sizing:border-box}\nhtml,body{margin:0;min-height:100%}\n:root{--ink:#14263a;--mut:#5f7184;--navy:#0d3b66;--frame:#f1f4f8;--line:#e1e8f0;--or:#ea8a5e}\nbody{min-height:100vh;font-family:\"Lexend\",\"M PLUS Rounded 1c\",\"Segoe UI\",system-ui,sans-serif;color:var(--ink);background:#dcd8d3;padding:64px 56px 48px;position:relative;-webkit-user-select:none;user-select:none}\n.corner{position:absolute;top:22px;font-size:15px;letter-spacing:.04em;color:#4a4540}.corner.l{left:64px}.corner.r{right:64px}\n.wrap{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(360px,1fr);gap:12px;background:var(--frame);border-radius:46px;padding:12px;min-height:calc(100vh - 112px);box-shadow:0 40px 80px -40px rgba(40,30,20,.55)}\n.side{position:relative;overflow:hidden;border-radius:36px;color:#fff;padding:26px 30px;display:flex;flex-direction:column;isolation:isolate;\n background:#8fbbea url(/pub/or/sky.webp) center bottom/cover no-repeat}\n.brand{display:inline-flex;align-self:flex-start;align-items:center;gap:12px;font-weight:500;font-size:16px;color:var(--ink);background:rgba(255,255,255,.93);border-radius:28px;padding:7px 22px 7px 8px;box-shadow:0 8px 24px -14px rgba(13,59,102,.4);position:relative;z-index:3}\n.logo{width:40px;height:40px;border-radius:50%;background:#fff;display:grid;place-items:center;flex:none;padding:6px}.logo img{width:100%;height:auto;display:block}\n.side h1{position:relative;z-index:1;font-weight:400;font-size:clamp(40px,4.3vw,68px);line-height:1.02;letter-spacing:-.02em;margin:46px 0 18px;color:rgba(255,255,255,.95);text-shadow:0 4px 30px rgba(20,70,140,.2);white-space:nowrap}\n.book{position:absolute;left:44px;top:290px;width:150px;z-index:2;border-radius:6px;border:5px solid #fff;box-shadow:0 22px 40px -14px rgba(8,40,80,.55);transform:rotate(-7deg)}\n.teacher{position:absolute;right:0;bottom:0;height:min(78%,560px);z-index:1;filter:drop-shadow(0 24px 40px rgba(10,50,110,.35));pointer-events:none;user-select:none}\n.cred{position:absolute;left:30px;bottom:28px;z-index:2;list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr;gap:7px;width:220px}\n.cred li{background:rgba(255,255,255,.42);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.6);border-radius:18px;padding:8px 14px;color:var(--ink)}\n.cred b{display:block;font-weight:500;font-size:14px}.cred small{display:block;font-size:11px;color:#34465a;margin-top:1px}\nmain{display:grid;place-items:center;padding:24px 18px}\nform{width:100%;max-width:400px}\nform h2{font-weight:500;font-size:34px;letter-spacing:-.02em;margin:0 0 4px}\nform>p{margin:0 0 18px;color:var(--mut);font-size:14px;font-weight:300}\nlabel{display:block;font-weight:500;font-size:13px;margin:14px 0 6px;color:#34465a}\n.f{position:relative}\ninput{width:100%;border:1px solid var(--line);border-radius:20px;padding:15px 18px;font:inherit;font-size:16px;background:#fff;transition:border-color .15s,box-shadow .15s;-webkit-user-select:text;user-select:text}\ninput:focus{outline:0;border-color:var(--navy);box-shadow:0 0 0 4px rgba(13,59,102,.12)}\n.eye{position:absolute;right:10px;top:50%;transform:translateY(-50%);border:0;background:#eef3f9;color:var(--ink);font-family:inherit;font-weight:500;font-size:12px;padding:7px 12px;cursor:pointer;border-radius:99px}\n.keep{display:flex;align-items:center;gap:9px;margin:14px 0 0;font-weight:500;font-size:14px;color:#34465a;cursor:pointer}\n.keep input{width:19px;height:19px;margin:0;padding:0;flex:none;accent-color:var(--navy);cursor:pointer}\n.err{color:#c0392b;font-size:13.5px;margin-top:10px;font-weight:500}.err:empty{display:none}\nbutton.go{width:100%;margin-top:16px;border:0;border-radius:99px;background:var(--navy);color:#fff;font-family:inherit;font-weight:500;font-size:16px;padding:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:12px;box-shadow:0 14px 30px -12px rgba(8,40,80,.6);transition:transform .15s}\nbutton.go i{font-style:normal;color:var(--or)}\nbutton.go:hover{transform:translateY(-2px)}\n.help{margin-top:14px;font-size:12.5px;color:var(--mut);text-align:center;font-weight:300;line-height:1.5}\n.soc{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}\n.soc a{display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:99px;text-decoration:none;color:var(--ink);background:#fff;border:1px solid var(--line);transition:transform .15s}\n.soc a:hover{transform:translateY(-1px)}\n.soc svg{width:20px;height:20px;flex:none}.soc span{display:flex;flex-direction:column;line-height:1.2;min-width:0}.soc b{font-size:13.5px;font-weight:500}.soc small{font-size:11px;color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n.soc .fb svg{color:#1877f2}.soc .tt svg{color:#111}\nsmall.cr{display:block;margin-top:22px;color:#98a4b3;font-size:11px;text-align:center;line-height:1.5;font-weight:300}\n@keyframes up{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}\n.side h1,.teacher,.cred,form{animation:up .8s ease both}.teacher{animation-delay:.1s}.cred{animation-delay:.2s}form{animation-delay:.15s}\n@media (min-width:901px) and (max-width:1250px){.book{display:none}}\n@media (max-width:900px){\n body{padding:0;background:var(--frame)}.corner{display:none}\n .wrap{grid-template-columns:1fr;border-radius:0;padding:10px;min-height:100vh;box-shadow:none}\n .side{min-height:auto;padding:16px 18px 0;border-radius:30px}\n .side h1{font-size:38px;margin:22px 0 10px;white-space:normal}\n .teacher{position:relative;right:auto;height:250px;align-self:center;margin-top:8px}\n .cred{position:relative;left:auto;bottom:auto;width:auto;grid-template-columns:1fr 1fr;margin:-40px 0 14px}\n .cred li{padding:6px 12px}.cred b{font-size:13px}\n main{padding:18px 8px 28px}\n .book{display:none}\n}\n</style></head>\n<body>\n<span class=\"corner l\">ANH TRỌNG DẠY GINO</span><span class=\"corner r\">VỆ SINH TOÀ NHÀ</span>\n<div class=\"wrap\">\n<aside class=\"side\">\n <div class=\"brand\"><span class=\"logo\"><img src=\"/pub/brand/mark.png\" width=\"280\" height=\"192\" alt=\"\"></span>Anh Trọng Dạy Gino</div>\n <h1>Gino Vệ Sinh<br>Toà Nhà</h1>\n <img class=\"book\" src=\"/pub/img1.jpg\" alt=\"\" draggable=\"false\">\n <img class=\"teacher\" src=\"/pub/or/teacher.webp\" alt=\"Thầy Trọng Anh\" draggable=\"false\">\n <ul class=\"cred\"><li><b>JLPT N1</b></li><li><b>Tốt nghiệp Xuất sắc</b><small>Đại học Hà Nội</small></li><li><b>Học bổng Chính phủ</b><small>MEXT · ĐH Sư phạm Osaka</small></li><li><b>5 năm</b><small>giảng dạy tiếng Nhật</small></li></ul>\n</aside>\n<main>\n<form method=\"post\" action=\"/login\">\n <input type=\"hidden\" name=\"next\" value=\"__NEXT__\">\n <h2>Đăng nhập</h2><p>Nhập tài khoản thầy đã cấp riêng cho bạn.</p>\n <label for=\"u\">Tên đăng nhập</label><div class=\"f\"><input id=\"u\" name=\"u\" value=\"__USER__\" placeholder=\"vd: hv01\" autocomplete=\"username\" autocapitalize=\"none\" spellcheck=\"false\" required autofocus></div>\n <label for=\"p\">Mật khẩu</label><div class=\"f\"><input id=\"p\" name=\"p\" type=\"password\" placeholder=\"••••••\" autocomplete=\"current-password\" spellcheck=\"false\" required style=\"padding-right:64px\"><button class=\"eye\" type=\"button\" onclick=\"const i=document.getElementById('p');i.type=i.type==='password'?'text':'password';this.textContent=i.type==='password'?'Hiện':'Ẩn'\">Hiện</button></div>\n <label class=\"keep\"><input type=\"checkbox\" name=\"keep\" value=\"1\" checked><span>Lưu đăng nhập trên máy này (30 ngày)</span></label>\n <div class=\"err\" role=\"alert\">__ERR__</div>\n <button class=\"go\" id=\"btn\" type=\"submit\">Vào học <i>↗</i></button>\n <div class=\"help\">Mỗi tài khoản chỉ dùng trên 1 thiết bị. Đăng nhập cùng lúc trên 2 thiết bị thì cả hai bị đăng xuất và khoá 5 phút.</div>\n <div class=\"help\">Chưa có tài khoản? Nhắn Anh Trọng Dạy Gino để được cấp:</div>\n <div class=\"soc\"><a class=\"fb\" href=\"https://www.facebook.com/anh.trongg.2024/\" target=\"_blank\" rel=\"noopener\"><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path fill=\"currentColor\" d=\"M14 8V6.5c0-.7.5-1 1-1h2V2h-3c-3 0-4 2-4 4.3V8H7.5v3.5H10V22h4V11.5h2.8l.5-3.5H14z\"/></svg><span><b>Facebook</b><small>Anh Trọng</small></span></a><a class=\"tt\" href=\"https://www.tiktok.com/@anhtrong.daygino\" target=\"_blank\" rel=\"noopener\"><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path fill=\"currentColor\" d=\"M16.6 2h-3.4v13.4a2.9 2.9 0 1 1-2.9-2.9c.3 0 .6 0 .9.1V9.2a6.4 6.4 0 1 0 5.4 6.3V8.8a8 8 0 0 0 4.4 1.3V6.7a4.6 4.6 0 0 1-4.4-4.7z\"/></svg><span><b>TikTok</b><small>@anhtrong.daygino</small></span></a></div>\n <small class=\"cr\">© 2026 Anh Trọng Dạy Gino · 出典：公益社団法人全国ビルメンテナンス協会「目指せ！ビルクリーニング特定技能評価試験～学習テキスト～」。表紙の著作権は同協会に帰属します。</small>\n</form>\n</main>\n</div>\n</body></html>";

function accounts(env) {
  const m = new Map();
  for (const line of String(env.ACCOUNTS || '').split(/[\n;]+/)) {
    const a = line.split(':');
    if (a.length < 2) continue;
    const u = a[0].trim().toLowerCase(), p = a[1].trim(), name = a.slice(2).join(':').trim();
    if (u && p) m.set(u, { p, name });
  }
  // Thêm từng tài khoản bằng 1 biến riêng: Name = TK_tendangnhap, Value = matkhau  (hoặc matkhau:Tên hiển thị)
  for (const [k, v] of Object.entries(env || {})) {
    const mk = /^TK_([A-Za-z0-9_]+)$/.exec(k);
    if (!mk || typeof v !== 'string') continue;
    const a = v.split(':'), p = a[0].trim(), name = a.slice(1).join(':').trim();
    if (p) m.set(mk[1].toLowerCase(), { p, name });
  }
  return m;
}
async function sign(env, msg) {
  const key = await crypto.subtle.importKey('raw', enc.encode(env.SECRET || 'anh-trong-day-gino-vstn'), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, enc.encode(msg));
  return btoa(String.fromCharCode(...new Uint8Array(sig))).replace(/[+/=]/g, c => ({ '+': '-', '/': '_', '=': '' }[c]));
}
function same(a, b) { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; }
const multi = (env, u) => String(env.MULTI_DEVICE || '').toLowerCase().split(/[\s,;]+/).includes(u);
// Header bảo mật cho mọi trang/tệp của bản chính
function harden(res) {
  const o = new Response(res.body, res), h = o.headers;
  h.set('X-Frame-Options', 'SAMEORIGIN');
  h.set('X-Content-Type-Options', 'nosniff');
  h.set('Referrer-Policy', 'strict-origin-when-cross-origin');
  h.set('Strict-Transport-Security', 'max-age=31536000');
  h.set('Permissions-Policy', 'camera=(), microphone=(), geolocation=(), payment=()');
  return o;
}
const CLEAR = ['gino_s', 'gino_user', 'gino_name', 'gino_once', 'gino_keep'].map(c => `${c}=; Path=/; Max-Age=0; Secure; SameSite=Lax`);
function getCookie(req, name) {
  const m = (req.headers.get('Cookie') || '').match(new RegExp('(?:^|;\\s*)' + name + '=([^;]*)'));
  return m ? decodeURIComponent(m[1]) : null;
}
async function currentUser(req, env) {
  const v = getCookie(req, COOKIE);
  if (!v) return null;
  const [u, exp, sid, sig] = v.split('|');
  if (!u || !exp || !sid || !sig || Date.now() > Number(exp)) return null;
  const acc = accounts(env).get(u);
  if (!acc) return null;                       // tài khoản bị xoá / đổi mật khẩu → mất quyền ngay
  return same(await sign(env, `${u}|${exp}|${sid}|${acc.p}`), sig) ? { u, sid } : null;
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const safeNext = n => (typeof n === 'string' && n.startsWith('/') && !n.startsWith('//') ? n : '/');
const KICK = 'Tài khoản của bạn vừa đăng nhập trên thiết bị khác nên máy này đã bị đăng xuất. Mỗi tài khoản chỉ dùng trên 1 thiết bị.';
const LOCKMSG = m => `Tài khoản đang được dùng cùng lúc trên 2 thiết bị nên cả hai đã bị đăng xuất. Tài khoản bị khoá tạm, vui lòng đợi ${m} phút rồi đăng nhập lại. Mỗi tài khoản chỉ dùng trên 1 thiết bị.`;
const mins = until => Math.max(1, Math.ceil((until - Date.now()) / 60e3));
function loginPage(err = '', user = '', next = '/') {
  const html = LOGIN.replace('__ERR__', esc(err)).replace('__USER__', esc(user)).replace('__NEXT__', esc(next));
  return new Response(html, { status: err ? 401 : 200, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' } });
}
const norm = s => String(s || '').trim().toUpperCase();
const VR_TAG0 = '\n<script src="/pub/video-room.js?v=1" defer></script>\n';
// Chuyển nút "Tải Slide bài giảng" từ tab Tài liệu ra Trang chủ (khung nút dưới hero) — cả bản chính lẫn bản dùng thử (bản dùng thử là nút 🔒)
const SLIDE_HOME = `<style>#p-home .jx-sbtn .dslide{grid-column:1/-1;background:linear-gradient(135deg,#3b8fd6,#0d5a8c);color:#fff}#p-home .jx-sbtn .dslide.tslock{background:linear-gradient(135deg,#7d8b98,#56636f)}</style>
<script>(function(){var a=document.querySelector('#p-docs .dslide'),g=document.querySelector('#p-home .jx-sbtn');if(a&&g){a.classList.remove('c1');g.appendChild(a)}})();</script>\n`;
const VR_TAG = VR_TAG0 + SLIDE_HOME;   // xem video màn hình lớn + lý thuyết bên cạnh (cả bản dùng thử)
// Kiểm tra phiên mỗi 30 giây / khi quay lại tab: máy khác đăng nhập → xoá trang, hiện thông báo, mời đăng nhập lại
const SESS_TAG = `<script>(function(){var b=0;function out(d){var t='';if(d&&d.lock){var m=Math.max(1,Math.ceil((d.lock-Date.now())/6e4));document.title='Tài khoản bị khoá tạm';document.body.innerHTML='<div style="position:fixed;inset:0;z-index:2147483647;display:grid;place-items:center;padding:20px;background:linear-gradient(140deg,#0b3d60,#0d5a8c);font-family:system-ui,-apple-system,Segoe UI,sans-serif"><div style="background:#fff;border-radius:20px;max-width:390px;width:100%;padding:30px 26px;text-align:center;color:#17222c;box-shadow:0 24px 60px rgba(0,0,0,.3)"><div style="font-size:42px;line-height:1">⛔</div><h2 style="margin:12px 0 10px;font-size:20px;line-height:1.35">Tài khoản đang dùng trên 2 thiết bị</h2><p style="font-size:14.5px;line-height:1.6;color:#5a6873;margin:0 0 20px">Tài khoản vừa được đăng nhập cùng lúc trên thiết bị khác nên cả hai máy đã bị đăng xuất.<br>Vui lòng đợi <b>'+m+' phút</b> rồi đăng nhập lại. Mỗi tài khoản chỉ dùng trên 1 thiết bị.</p><a href="/logout" style="display:block;background:#0d5a8c;color:#fff;text-decoration:none;font-weight:700;border-radius:12px;padding:13px">Về trang đăng nhập</a></div></div>';return}try{if(d&&d.dev){t='Thiết bị mới: <b>'+d.dev+'</b>';if(d.at){var x=new Date(d.at);t+=' · '+('0'+x.getHours()).slice(-2)+':'+('0'+x.getMinutes()).slice(-2)+' '+x.getDate()+'/'+(x.getMonth()+1)}t+='<br>'}}catch(e){}
document.title='Đã đăng xuất';document.body.innerHTML='<div style="position:fixed;inset:0;z-index:2147483647;display:grid;place-items:center;padding:20px;background:linear-gradient(140deg,#0b3d60,#0d5a8c);font-family:system-ui,-apple-system,Segoe UI,sans-serif"><div style="background:#fff;border-radius:20px;max-width:390px;width:100%;padding:30px 26px;text-align:center;color:#17222c;box-shadow:0 24px 60px rgba(0,0,0,.3)"><div style="font-size:42px;line-height:1">🔒</div><h2 style="margin:12px 0 10px;font-size:20px;line-height:1.35">Tài khoản đã đăng nhập trên thiết bị khác</h2><p style="font-size:14.5px;line-height:1.6;color:#5a6873;margin:0 0 20px">'+t+'Mỗi tài khoản chỉ dùng trên 1 thiết bị, nên máy này đã bị đăng xuất.</p><a href="/logout" style="display:block;background:#0d5a8c;color:#fff;text-decoration:none;font-weight:700;border-radius:12px;padding:13px">Đăng nhập lại</a></div></div>'}
function ping(){if(b)return;b=1;fetch('/api/ping',{cache:'no-store',credentials:'same-origin'}).then(function(r){if(r.status===401)return r.json().catch(function(){return{}}).then(out)}).catch(function(){}).then(function(){b=0})}
setInterval(function(){if(!document.hidden)ping()},30000);document.addEventListener('visibilitychange',function(){if(!document.hidden)ping()});window.addEventListener('focus',ping)})();</script>`;
const CHAT_TAG = '\n<script src="/app/chat-ui.js?v=6" defer></script>\n' + VR_TAG + SESS_TAG;
// Bút giảng bài nổi trên mọi màn hình (bút, highlight, chữ, tẩy, sổ memo) — public/app/teach-ink.js. Sửa file thì tăng ?v=
const INK_TAG = '<script src="/app/teach-ink.js?v=2" defer></script>\n';
const N3_TAG = '<script src="/app/n3-tab.js?v=1" defer></script>\n';
const LOGI_TAG = '<script src="/pub/logi.js?v=2" defer></script>\n';   // popup ngành mới Logistics (18/11/2026)
const SKIN_TAG = '<link rel="stylesheet" href="/pub/skin/skin.css?v=1">\n';
const OR_TAG = '<link rel="stylesheet" href="/pub/or/or.css?v=7">\n<script src="/pub/or/or.js?v=7"></script>\n';   // giao diện Orizon nền loang xanh dương (11/12/2026)   // ảnh nền đầu Trang chủ (18/11/2026)
const SEARCH_TAG = '<script src="/pub/exam-search.js?v=1" defer></script>\n';   // tìm câu hỏi trong bộ đề (11/12/2026, cả bản dùng thử)
const DOCS_TAG = '<script src="/app/docs-extra.js?v=6" defer></script>\n';   // thẻ slide giảng ở tab Tài liệu (16/11/2026)   // tab JLPT N3 (12/11/2026) → trang /n3/
// In chìm tên học viên + chặn chuột phải / bôi đen / sao chép / in (public/pub/protect.js). Sửa file thì tăng ?v=
const PROTECT_V = 1;
const protectTag = (u, name) => '\n<script>window.__GWM=' + JSON.stringify(u ? { n: name || u, u } : null).replace(/</g, '\\u003c') +
  `</script><script src="/pub/protect.js?v=${PROTECT_V}"></script>\n`;
// trang app được chia 2 phần (mỗi file < 10MB) — ghép lại khi trả về
async function appPage(req, env, user) {
  const base = new URL(req.url).origin;
  const parts = await Promise.all(['/app/p1.html', '/app/p2.html'].map(p => env.ASSETS.fetch(new Request(base + p))));
  if (parts.some(r => !r.ok)) return new Response('Thiếu file trang học', { status: 500 });
  const { readable, writable } = new TransformStream();
  (async () => {
    for (const r of parts) await r.body.pipeTo(writable, { preventClose: true });
    const acc = accounts(env).get(user) || {};
    const w = writable.getWriter(); await w.write(enc.encode(protectTag(user, acc.name) + CHAT_TAG + INK_TAG + N3_TAG + DOCS_TAG + LOGI_TAG + SKIN_TAG + OR_TAG + SEARCH_TAG)); await w.close();   // in chìm + nút chat trợ lý
  })();
  return new Response(readable, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'X-Robots-Tag': 'noindex' } });
}

// ===== BẢN DÙNG THỬ: kiểm tra ĐẦU TIÊN, trước mọi bước đăng nhập =====
//  - đường dẫn /trial, /trial/...            → bản dùng thử (mọi tên miền)
//  - tên miền có chữ "trial": / , /index.html, /login → bản dùng thử; /logout → về /
//  - tên miền khác: giữ nguyên luồng đăng nhập của bản chính
const isTrialHost = url => url.hostname.toLowerCase().includes('trial');
async function trialPage(req, env) {
  const base = new URL(req.url).origin;
  let parts = [await env.ASSETS.fetch(new Request(base + '/trial/index.html'))];
  if (!parts[0].ok) parts = await Promise.all(['/trial/p1.html', '/trial/p2.html'].map(p => env.ASSETS.fetch(new Request(base + p))));
  if (parts.some(r => !r.ok)) return new Response('Thiếu file bản dùng thử', { status: 500 });
  const { readable, writable } = new TransformStream();
  (async () => { for (const r of parts) await r.body.pipeTo(writable, { preventClose: true }); const w = writable.getWriter(); await w.write(enc.encode(protectTag(null) + VR_TAG + OR_TAG + SEARCH_TAG)); await w.close(); })();
  return new Response(readable, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-cache', 'X-Robots-Tag': 'noindex' } });
}
function trialRoute(req, env, url) {
  const p = url.pathname;
  if (p === '/trial' || p.startsWith('/trial/')) return trialPage(req, env);
  if (isTrialHost(url)) {
    if (p === '/' || p === '/index.html' || p === '/login') return trialPage(req, env);
    if (p === '/logout') return new Response(null, { status: 302, headers: { Location: '/', 'Cache-Control': 'no-cache' } });
  }
  return null;
}

export async function handle(req, env, ctx) {
  const url = new URL(req.url);
  // Tên miền info.anhtrongtokuteigino.com (nếu gắn vào worker này) → luôn trả trang giới thiệu (bio)
  if (url.hostname.startsWith('info.') && req.method === 'GET' && !url.pathname.startsWith('/pub/')) return env.ASSETS.fetch(new Request(url.origin + '/pub/anhtrong/'));
  const trial = trialRoute(req, env, url);
  if (trial) return trial;
  const next = () => env.ASSETS.fetch(req);

  if (url.pathname === '/login' && req.method === 'POST') {
    const f = await req.formData();
    const u = String(f.get('u') || '').trim().toLowerCase();
    const p = String(f.get('p') || '');
    const dest = safeNext(f.get('next'));
    const ip = req.headers.get('CF-Connecting-IP') || 'x';
    if (await limited(env, ip, u)) return loginPage('Nhập sai quá nhiều lần. Vui lòng đợi 15 phút rồi thử lại.', u, dest);
    const acc = accounts(env).get(u);
    if (!acc || norm(acc.p) !== norm(p)) {
      await failed(env, ip, u);
      return loginPage('Sai tên đăng nhập hoặc mật khẩu, hoặc tài khoản đã bị khoá.', u, dest);
    }
    await passed(env, u);
    const exp = Date.now() + DAYS * 864e5, sid = newSid();
    const did = /^[0-9a-f]{32}$/.test(getCookie(req, 'gino_dev') || '') ? getCookie(req, 'gino_dev') : newSid();   // mã thiết bị
    if (!multi(env, u)) {
      // máy khác đang dùng tài khoản này → đá cả hai ra, khoá 5 phút; máy cũ đã tắt app / cùng máy → máy mới thay máy cũ
      const r = await claim(env, u, sid, deviceName(req), did);
      if (r.lock) {
        const res = loginPage(LOCKMSG(mins(r.lock)), u, dest);
        res.headers.append('Set-Cookie', `gino_dev=${did}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`);
        return res;
      }
    }
    const val = `${u}|${exp}|${sid}|${await sign(env, `${u}|${exp}|${sid}|${acc.p}`)}`;
    const h = new Headers({ Location: dest, 'Cache-Control': 'no-store' });
    h.append('Set-Cookie', `gino_dev=${did}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`);
    h.append('Set-Cookie', `${COOKIE}=${encodeURIComponent(val)}; Path=/; Max-Age=${DAYS * 86400}; HttpOnly; Secure; SameSite=Lax`);
    h.append('Set-Cookie', `gino_user=${encodeURIComponent(u)}; Path=/; Max-Age=${DAYS * 86400}; Secure; SameSite=Lax`);
    h.append('Set-Cookie', `gino_name=${encodeURIComponent(acc.name)}; Path=/; Max-Age=${DAYS * 86400}; Secure; SameSite=Lax`);
    // vé dùng 1 lần: mở app ngay sau khi đăng nhập; tải lại trang = đăng nhập lại (giống app JFT)
    h.append('Set-Cookie', `gino_once=1; Path=/; Max-Age=120; HttpOnly; Secure; SameSite=Lax`);
    if (f.get('keep')) h.append('Set-Cookie', `gino_keep=1; Path=/; Max-Age=${DAYS * 86400}; HttpOnly; Secure; SameSite=Lax`);
    else h.append('Set-Cookie', `gino_keep=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`);
    return new Response(null, { status: 303, headers: h });
  }
  if (url.pathname === '/logout') {
    const s = await currentUser(req, env);
    if (s && !multi(env, s.u)) await drop(env, s.u, s.sid);
    const h = new Headers({ Location: '/login', 'Cache-Control': 'no-store' });
    for (const c of CLEAR) h.append('Set-Cookie', c);
    return new Response(null, { status: 303, headers: h });
  }
  if (url.pathname.startsWith('/pub/') && req.method === 'GET') return next();
  // Trang giới thiệu (bio): link ngắn /me (tinyurl.com/anhtrongdaygino trỏ vào /me&alias=… nên nhận cả dạng /me&…)
  if (/^\/me(\/|&|$)/.test(url.pathname) && req.method === 'GET') return env.ASSETS.fetch(new Request(url.origin + '/pub/anhtrong/'));
  if (url.pathname === '/login') {
    const k = url.searchParams.get('k'), lk = Number(url.searchParams.get('l') || 0);
    const r = loginPage(k === '2' ? LOCKMSG(mins(lk || Date.now() + 5 * 60e3)) : k ? KICK : '', '', safeNext(url.searchParams.get('next')));
    return url.searchParams.get('k') ? new Response(r.body, { status: 200, headers: r.headers }) : r;
  }
  return harden(await guarded(req, env, ctx, url, next));
}

async function guarded(req, env, ctx, url, next) {
  const wantsHtml = req.method === 'GET' && (req.headers.get('Accept') || '').includes('text/html');
  const s = await currentUser(req, env);
  const st = s && !multi(env, s.u) ? await check(env, s.u, s.sid) : s ? 'ok' : 'none';
  if (st !== 'ok') {
    const kicked = typeof st === 'object';
    const h = new Headers({ 'Cache-Control': 'no-store' });
    if (s) for (const c of CLEAR) h.append('Set-Cookie', c);       // phiên cũ hết hiệu lực → xoá cookie
    if (wantsHtml) {
      const q = kicked ? (st.kicked.lock ? `k=2&l=${st.kicked.lock}&` : 'k=1&') : '';
      h.set('Location', `${url.origin}/login?${q}next=${encodeURIComponent(url.pathname + url.search)}`);
      return new Response(null, { status: 302, headers: h });
    }
    h.set('Content-Type', 'application/json; charset=utf-8');
    return new Response(JSON.stringify(kicked ? { kicked: true, ...st.kicked } : { login: true }), { status: 401, headers: h });
  }
  const user = s.u;
  if (url.pathname === '/api/ping' && !multi(env, user)) await touch(env, user, s.sid);   // báo máy này còn đang mở app
  if (url.pathname === '/api/ping') return new Response('{"ok":true}', { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
  if (url.pathname === '/api/chat' || url.pathname === '/api/chat/status') return chatAPI(req, env, user, ctx);
  const dest = req.headers.get('Sec-Fetch-Dest');
  const isDoc = req.method === 'GET' && (dest === 'document' || (!dest && (req.headers.get('Accept') || '').includes('text/html')));
  if (isDoc && (url.pathname === '/' || url.pathname === '/index.html')) {
    // không tick "Lưu đăng nhập" → tải lại trang là phải đăng nhập lại
    if (!getCookie(req, 'gino_once') && !getCookie(req, 'gino_keep')) return new Response(null, { status: 302, headers: { Location: '/login', 'Cache-Control': 'no-store' } });
    if (!multi(env, user)) await touch(env, user, s.sid);
    const o = await appPage(req, env, user);
    o.headers.set('Cache-Control', 'no-store');
    o.headers.set('X-Robots-Tag', 'noindex');
    o.headers.append('Set-Cookie', `gino_once=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`);
    return o;
  }
  const res = await next();
  const out = new Response(res.body, res);
  out.headers.set('Cache-Control', 'private, max-age=3600');
  out.headers.set('X-Robots-Tag', 'noindex');
  return out;
}
