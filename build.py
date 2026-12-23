# works.json -> index.html (static, readable without JavaScript)
import json, datetime, html, sys, os
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(here, 'works.json'), encoding='utf-8'))
today = datetime.date.fromisoformat(d['updated'])
W = sorted(d['works'], key=lambda w: w['order'])
e = lambda s: html.escape(str(s or ''))
DOW = '월화수목금토일'
def ymd(s): return datetime.date.fromisoformat(s) if s else None
def md(s):
    t = ymd(s)
    if not t: return ''
    y = '' if t.year == today.year else f'{t.year}.'
    return f'{y}{t.month}.{t.day}({DOW[t.weekday()]})'
EMO = {'영상':'🎬','포스터·이미지':'🖼️','캐릭터·굿즈':'🧸','기획안·문서':'📑','프로그램·웹':'💻','제품':'📦'}
HOT = {'수상','발표 대기'}
def chip(s): return f'<span class="chip{" hot" if s in HOT else ""}{" win" if s=="수상" else ""}">{e(s)}</span>'

rows_ann, rows_due = [], []
for w in W:
    for a in w.get('apps', []):
        r = a.get('result', '')
        if a.get('announce') and ('대기' in r or '투표' in r):
            rows_ann.append((a['announce'], w, a))
        if a.get('deadline') and ymd(a['deadline']) >= today and ('준비' in r or '목표' in r):
            rows_due.append((a['deadline'], w, a))
rows_ann.sort(key=lambda x: x[0]); rows_due.sort(key=lambda x: x[0])

def ann_row(x):
    s, w, a = x
    late = ymd(s) < today
    when = e(a.get('announceText') or md(s))
    where = f' · <a href="{e(a["where"])}">확인할 곳</a>' if a.get('where') else ''
    return (f'<li class="{"late" if late else ""}"><div class="when">{when}{" ⚠️" if late else ""}</div>'
            f'<div class="txt"><b>{e(w["title"])}</b><br><span class="sub">{e(a["name"])}{(" · " + e(a["note"])) if a.get("note") else ""}{where}</span></div></li>')
def due_row(x):
    s, w, a = x
    return f'<li><div class="when">{md(s)}</div><div class="txt"><b>{e(w["title"])}</b><br><span class="sub">{e(a["name"])}</span></div></li>'

results = []
for w in W:
    for a in w.get('apps', []):
        r = a.get('result', '')
        if any(k in r for k in ('🏆', '미선정', '제출 못', '공식 상영작')):
            results.append(f'<li><b>{e(w["title"])}</b> — {e(r)}<br><span class="sub">{e(a["name"])}</span></li>')

def card(w):
    img = (f'<img src="{e(w["img"])}" alt="" loading="lazy">' if w.get('img')
           else f'<div class="emo">{EMO.get(w.get("cat"), "✨")}</div>')
    meta = ' · '.join(x for x in [w.get('cat'), w.get('period')] if x)
    apps = ''.join(
        f'<li><b>{e(a["short"])}</b> {e(a["result"])}'
        + (f' · 마감 {md(a["deadline"])}' if a.get('deadline') and '대기' not in a['result'] and '🏆' not in a['result'] and '미선정' not in a['result'] else '')
        + (f' · 발표 {e(a.get("announceText") or md(a["announce"]))}' if a.get('announce') and ('대기' in a['result'] or '투표' in a['result']) else '')
        + '</li>' for a in w.get('apps', []))
    links = ' '.join(f'<a class="btn" href="{e(u)}">{e(t)}</a>' for t, u in w.get('links', []))
    return (f'<article class="card"><div class="thumb">{img}</div><div class="body">'
            f'<div class="top">{chip(w["status"])}<span class="meta">{e(meta)}</span></div>'
            f'<h3>{e(w["title"])}</h3>'
            + (f'<p>{e(w["desc"])}</p>' if w.get('desc') else '')
            + (f'<ul class="apps">{apps}</ul>' if apps else '')
            + (f'<div class="links">{links}</div>' if links else '')
            + '</div></article>')

n_win = sum(1 for w in W if w['status'] == '수상') + sum(1 for w in W for a in w.get('apps', []) if '공식 상영작' in a.get('result', ''))
n_wait = sum(1 for w in W if w['status'] == '발표 대기')
proj = ''.join(card(w) for w in W if w['order'] < 100)
cont = ''.join(card(w) for w in W if w['order'] >= 100)

out = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>리슨스튜디오 제작기 — 공개 요약</title>
<style>
:root{{--ink:#1d1d1f;--sub:#6e6e73;--line:#e8e8ed;--bg:#f5f5f7;--accent:#e8624a}}
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.6 -apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:var(--ink);background:#fff;word-break:keep-all;overflow-wrap:anywhere}}
.wrap{{max-width:960px;margin:0 auto;padding:28px 18px 60px}}
header h1{{font-size:24px;margin:0 0 4px}}header h1 span{{color:var(--accent)}}
.upd{{color:var(--sub);font-size:14px;margin:0}}
.figs{{display:flex;gap:10px;margin:18px 0 6px;flex-wrap:wrap}}.fig{{background:var(--bg);border-radius:12px;padding:10px 16px;font-size:14px;color:var(--sub)}}.fig b{{display:block;font-size:22px;color:var(--ink)}}
h2{{font-size:19px;margin:36px 0 12px}}
ul.list{{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}}
ul.list li{{display:flex;gap:14px;padding:12px 2px;border-bottom:1px solid var(--line)}}
ul.list .txt{{flex:1;min-width:0;overflow-wrap:anywhere}}ul.list .when{{flex:0 0 108px;font-weight:700;color:var(--accent);font-size:15px}}
ul.list li.late .when{{color:#b26a00}}
ul.plain{{margin:0;padding-left:20px}}ul.plain li{{margin:6px 0}}
.sub{{color:var(--sub);font-size:14px}}a{{color:var(--accent)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(280px,100%),1fr));gap:16px}}
.card{{min-width:0;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:#fff;display:flex;flex-direction:column}}
.thumb{{aspect-ratio:16/9;background:var(--bg);display:flex;align-items:center;justify-content:center;overflow:hidden}}
.thumb img{{width:100%;height:100%;object-fit:cover}}.emo{{font-size:40px;opacity:.55}}
.body{{padding:14px 16px 16px}}.top{{display:flex;gap:8px;align-items:center;flex-wrap:wrap}}
.meta{{color:var(--sub);font-size:13px}}
.chip{{font-size:12px;font-weight:700;padding:2px 9px;border-radius:99px;background:var(--bg);color:var(--sub)}}
.chip.hot{{background:#fff;color:var(--accent);box-shadow:inset 0 0 0 1.5px var(--accent)}}.chip.win{{background:var(--accent);color:#fff;box-shadow:none}}
h3{{font-size:17px;margin:8px 0 4px;line-height:1.4}}.body p{{margin:0 0 6px;font-size:15px;color:#3a3a3c}}
ul.apps{{margin:6px 0 0;padding-left:18px;font-size:14px;color:#3a3a3c}}ul.apps li{{margin:3px 0}}
.links{{margin-top:10px;display:flex;flex-wrap:wrap;gap:6px}}.btn{{font-size:13px;text-decoration:none;border:1px solid var(--line);border-radius:99px;padding:4px 11px;color:var(--ink)}}
footer{{margin-top:48px;color:var(--sub);font-size:13px;border-top:1px solid var(--line);padding-top:14px}}
@media(max-width:560px){{ul.list .when{{flex-basis:96px;font-size:14px}}}}
</style></head><body><div class="wrap">
<header><h1><span>리슨스튜디오</span> 제작기</h1><p class="upd">공개 요약 · 마지막 고침 {today.year}.{today.month}.{today.day}</p>
<div class="figs"><div class="fig"><b>{len(W)}</b>작품·기획</div><div class="fig"><b>{n_win}</b>수상·상영</div><div class="fig"><b>{n_wait}</b>발표 대기</div></div></header>
<h2>📅 다가오는 발표</h2><ul class="list">{"".join(ann_row(x) for x in rows_ann)}</ul>
<h2>⏰ 다가오는 마감</h2><ul class="list">{"".join(due_row(x) for x in rows_due)}</ul>
<h2>🏆 나온 결과</h2><ul class="plain">{"".join(results)}</ul>
<h2>🗂️ 프로젝트</h2><div class="grid">{proj}</div>
<h2>🎯 공모전·영화제</h2><div class="grid">{cont}</div>
<footer>리슨스튜디오 · 감독 윤규미. 발표 대기 작품의 영상·그림은 심사 규정 때문에 발표 뒤에 올립니다.</footer>
</div></body></html>'''
open(os.path.join(here, 'index.html'), 'w', encoding='utf-8').write(out)
print('ok', len(rows_ann), len(rows_due), len(results))
