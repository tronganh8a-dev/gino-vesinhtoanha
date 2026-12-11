#!/usr/bin/env python3
"""Bài kiểm tra Chương 3 (kiểu BTVN, 15 phút) → public/app/test/ch3.html.
Câu hỏi lấy NGUYÊN từ bộ đề trong app (const EXD trong p1+p2): chỉ câu chữ (không ảnh), ref 'Ch.3', đáp án 1 lựa chọn, không trùng.
Chạy: python3 src/test/gen_ch3.py  (sau khi build_server/build.py đã có p1/p2)."""
import json, re, html, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = open(ROOT + '/public/app/p1.html', encoding='utf-8').read() + open(ROOT + '/public/app/p2.html', encoding='utf-8').read()
EXD = json.JSONDecoder().raw_decode(S[S.index('const EXD = ') + 12:])[0]['exams']
EXIMG = json.JSONDecoder().raw_decode(S[S.index('const EXIMG = ') + 14:])[0]
N = 20; MIN = 15
pool, seen = [], set()
for k, v in EXD.items():
    for q in v['questions']:
        if 'Ch.3' not in q.get('ref', ''): continue
        if not re.fullmatch(r'[A-D]', q.get('ans', '')) or len(q['opts']) < 2: continue
        if not q.get('ejp') and not q.get('evi'): continue
        if q['jp'] in seen: continue
        seen.add(q['jp']); pool.append((k, q))
random.seed(3)
random.shuffle(pool)
pick = pool[:N]
def ruby(s):
    s = html.escape(s or '', quote=False)
    return re.sub(r'([一-鿿々〆ヶ〇]+)\[([^\]]+)\]', r'<ruby>\1<rt>\2</rt></ruby>', s)
def im(i):
    return EXIMG[i] if isinstance(i, int) and 0 <= i < len(EXIMG) and EXIMG[i] else None
Q = []
for k, q in pick:
    figs = [im(f) for f in q.get('figs', []) if im(f)]
    Q.append({'ref': q.get('ref', ''), 'jp': ruby(q['jp']), 'vn': html.escape(q.get('vn', ''), quote=False), 'figs': figs,
              'opts': [{'k': o['k'], 'jp': ruby(o.get('jp', '')), 'vn': html.escape(o.get('vn', ''), quote=False), 'img': im(o.get('img'))} for o in q['opts']],
              'ans': q['ans'], 'ex': html.escape(q.get('evi', '') or q.get('ejp', ''), quote=False)})
data = json.dumps({'min': MIN, 'q': Q}, ensure_ascii=False).replace('</', '<\\/')
TPL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tpl_ch3.html'), encoding='utf-8').read()
out = ROOT + '/public/app/test/ch3.html'
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write(TPL.replace('/*DATA*/null', data))
print('câu:', len(Q), '→', out)
