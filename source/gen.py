import json, sys, html, os, glob, runpy, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lessons import L

# Lessons 11+ live one per file: source/lessons/lesson_NN.py, each defines LESSON = dict(...)
for f in sorted(glob.glob(os.path.join(HERE, 'lessons', 'lesson_*.py'))):
    L.append(runpy.run_path(f)['LESSON'])
L.sort(key=lambda d: d['n'])
assert [d['n'] for d in L] == list(range(1, len(L) + 1)), 'lesson numbers must be 1..N with no gaps'
TOTAL = len(L)

# Modules of 10 lessons. The boarding-pass route shows the lessons of the current module.
MODULES = {1: 'Модуль 1: база', 2: 'Модуль 2: к уровню B1', 3: 'Модуль 3: к уровню B1+', 4: 'Модуль 4: к уровню B2', 5: 'Модуль 5: B2'}
def module_of(n): return (n - 1) // 10 + 1
def module_name(m): return MODULES.get(m, f'Модуль {m}')
def module_lessons(m): return [d for d in L if module_of(d['n']) == m]

CSS = open(os.path.join(HERE, 'style.css.txt')).read().replace(
    '</style>',
    '.route a{color:inherit;text-decoration:none}.route a:hover{text-decoration:underline}'
    '.pager{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}'
    '.pager a{display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;border-radius:99px;border:1px solid #555;color:#fff;text-decoration:none}'
    '.pager a.go{background:var(--sign);color:#121212;border-color:var(--sign);font-weight:800}'
    '.home{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:12px}'
    '.home a{display:grid;grid-template-columns:48px minmax(0,1fr);gap:14px;align-items:start;background:var(--zone);border-radius:14px;padding:16px;color:var(--ink);text-decoration:none}'
    '.home a:hover,.home a:focus-visible{outline:2px solid var(--ink)}'
    '.home .num{width:48px;height:48px;border-radius:50%;background:var(--sign);color:#121212;display:grid;place-items:center;font-weight:800;font-size:20px}'
    '.home b{display:block;font-size:19px;margin-bottom:4px}.home span.d{color:var(--soft);font-size:15px}'
    '</style>')

JS = r'''<script>
{
const D=__DATA__;
const ico='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor"/><path d="M16 8.5a5 5 0 010 7M18.5 6a8.5 8.5 0 010 12" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg>';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const btn=t=>`<button class="say" type="button" data-say="${esc(t)}" aria-label="Послушать: ${esc(t)}">${ico}</button>`;
const $=i=>document.getElementById(i);
$('route').innerHTML=D.route.map(([k,r])=>`<li class="${k===D.n?'now':''}"><span class="n">${k}</span><a href="lesson-${String(k).padStart(2,'0')}.html">${esc(r)}</a><span class="t">${k===D.n?'этот урок':''}</span></li>`).join('');
$('snd').innerHTML=D.snd.map(s=>`<div class="card"><div class="big">${esc(s[0])}</div><p>${esc(s[1])}</p><div class="ex">${btn(s[2])}<span><b>${esc(s[2])}</b> <span class="note">${esc(s[3])}</span></span></div></div>`).join('');
$('phr').innerHTML=D.phr.map(g=>`<div class="grp">${esc(g[0])}</div><div class="grid">${g[1].map(p=>`<div class="ph">${btn(p[0])}<div><b>${esc(p[0])}</b><span class="tr">[${esc(p[1])}]</span><div class="ru">${esc(p[2])}</div></div></div>`).join('')}</div>`).join('');
$('dlg').innerHTML=D.dlg.map(d=>`<div class="line ${d[0]}">${btn(d[2])}<div class="bubble txt"><div class="who">${esc(d[1])}</div><b>${esc(d[2])}</b><div class="ru">${esc(d[3])}</div></div></div>`).join('');
const qz=D.qz;let st={a:{}};const qEl=$('qz');
const draw=()=>{
qEl.innerHTML=qz.map((q,i)=>{const a=st.a[i];return `<div class="q"><h3>${i+1}. ${esc(q[0])}</h3><div class="opts">${q[1].map((o,j)=>{let c='';if(a!==undefined){if(j===q[2])c='right';else if(j===a)c='wrong'}return `<button type="button" data-q="${i}" data-o="${j}" class="${c}" ${a!==undefined?'disabled':''}>${esc(o)}</button>`}).join('')}</div><div class="fb">${a===undefined?'':a===q[2]?'Верно!':'Правильно: '+esc(q[1][q[2]])}</div></div>`}).join('');
const done=Object.keys(st.a).length,ok=qz.filter((q,i)=>st.a[i]===q[2]).length;
$('score').textContent=ok+'/'+qz.length;
$('verdict').textContent=done<qz.length?`Отвечено ${done} из ${qz.length}.`:ok===qz.length?'Отлично, все верно! Можно идти дальше.':ok>=qz.length-2?'Хорошо! Повтори фразы, где ошиблась.':'Повтори фразы урока и пройди тест ещё раз.';
};
qEl.addEventListener('click',e=>{const b=e.target.closest('button[data-q]');if(!b)return;st.a[b.dataset.q]=+b.dataset.o;draw()});
$('reset').addEventListener('click',()=>{st={a:{}};draw()});
window.claude?.hot?.snapshot(()=>st);
const start=d=>{if(d&&d.a)st=d;draw()};
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data??{});
let voice=null;
const pick=()=>{try{const v=speechSynthesis.getVoices();voice=v.find(x=>/en-US/i.test(x.lang)&&/Google|Samantha|Natural/i.test(x.name))||v.find(x=>/^en-(US|GB)/i.test(x.lang))||v.find(x=>/^en/i.test(x.lang))||null}catch(e){}};
if('speechSynthesis' in window){pick();speechSynthesis.onvoiceschanged=pick}
const speak=(t,b,rate=.85)=>new Promise(res=>{
try{const u=new SpeechSynthesisUtterance(t);u.lang='en-US';if(voice)u.voice=voice;u.rate=rate;
if(b)b.classList.add('on');u.onend=u.onerror=()=>{if(b)b.classList.remove('on');res()};speechSynthesis.speak(u)}catch(e){if(b)b.classList.remove('on');res()}});
document.addEventListener('click',e=>{const b=e.target.closest('.say');if(!b)return;try{speechSynthesis.cancel()}catch(x){}speak(b.dataset.say,b)});
$('playAll').addEventListener('click',async()=>{try{speechSynthesis.cancel()}catch(x){}for(const b of document.querySelectorAll('#dlg .say')){await speak(b.dataset.say,b,.9)}});
}
</script>'''

# SEO: public address of the site. Every page gets title, description, canonical and Open Graph tags;
# sitemap.xml and robots.txt are rebuilt on every run, so new lessons get into the sitemap automatically.
SITE = 'https://annsggh.github.io/english/'
SITE_NAME = 'Английский с нуля: бесплатный курс'
OG_IMAGE = SITE + 'og-image.png'
# Google Search Console "HTML tag" verification code (content="..."), empty = no tag.
GOOGLE_VERIFY = ''
YANDEX_VERIFY = ''

def plain(s, limit=160):
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) > limit:
        s = s[:limit - 1].rsplit(' ', 1)[0].rstrip(' ,.:;') + '…'
    return s

def head(title, search, desc, path, extra=''):
    url = SITE + path
    e = html.escape
    verify = ''.join(f'<meta name="{k}" content="{e(v)}">\n' for k, v in (('google-site-verification', GOOGLE_VERIFY), ('yandex-verification', YANDEX_VERIFY)) if v)
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE_NAME)}">
<meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f6c900">
{verify}{extra}<meta name="claude:search" content="{e(search)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;600;800&display=swap" rel="stylesheet">
{CSS}
</head>
<body>
'''

PLANE = '<svg class="plane" viewBox="0 0 48 48" aria-hidden="true"><path d="M4 26l40-14-6 10-30 8z" fill="#121212"/><path d="M14 28l10 12 4-1-4-12z" fill="#d7261e"/></svg>'

def lesson(d):
    n = d['n']
    nxt = L[n] if n < len(L) else None
    rows = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in d['gtable'][1])
    ths = ''.join(f'<th>{c}</th>' for c in d['gtable'][0])
    hw = ''.join(f'<li><span>{h}</span></li>' for h in d['hw'])
    prev = f'<a href="lesson-{n-1:02d}.html">← Урок {n-1}</a>' if n > 1 else ''
    if nxt:
        nextblock = f'''<span class="gate">Следующий урок {n+1}</span>
<h2>{nxt['title']}</h2>
<p class="lead">{nxt['teaser']}</p>
<div class="pager">{prev}<a href="index.html">Все уроки</a><a class="go" href="lesson-{n+1:02d}.html">Урок {n+1} →</a></div>'''
    else:
        nextblock = f'''<span class="gate">Это самый новый урок</span>
<h2>Следующий урок появится завтра</h2>
<p class="lead">Новый урок добавляется каждый день утром. А пока повтори фразы этого урока вслух и пройди тест ещё раз.</p>
<div class="pager">{prev}<a href="index.html">Все уроки</a></div>'''
    data = json.dumps({'n': n, 'route': [[x['n'], x['title']] for x in module_lessons(module_of(n))], 'snd': d['snd'], 'phr': d['phr'], 'dlg': d['dlg'], 'qz': d['qz']}, ensure_ascii=False).replace('</', '<\\/')
    search = f"Урок {n} из {TOTAL} курса английского с нуля, объяснения на русском: {d['title']}. Фразы с озвучкой и транскрипцией русскими буквами, грамматика, диалог и тест. Оформлен как посадочный талон и табло аэропорта."
    desc = plain(f"Урок {n} бесплатного курса английского с нуля на русском. {d['teaser']} Фразы с озвучкой, транскрипция, диалог и тест.")
    return head(f"Урок {n}: {d['title']} | Английский с нуля", search, desc, f"lesson-{n:02d}.html") + f'''
<header class="band top">
<div class="in hero">
<div>
<h1>Урок {n}. {d['title']}</h1>
<p class="lead">{d['lead']}</p>
<p>Нажимай жёлтые кнопки со звуком и повторяй вслух. Говорить вслух важнее, чем читать.</p>
</div>
<div class="pass" aria-label="План курса в виде посадочного талона">
<div class="main">
<div class="row">
<div><small>Откуда</small><span class="code">0</span><small>с нуля</small></div>
{PLANE}
<div style="text-align:right"><small>Куда</small><span class="code">B2</span><small>учёба и работа</small></div>
</div>
<ol class="route" id="route"></ol>
</div>
<div class="stub">
<div><small>Урок</small><strong style="font-size:28px">{n}/{TOTAL}</strong></div>
<div><small>Время</small><strong>25 мин</strong></div>
<div class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
</div>
</div>
</div>
</header>

<nav class="scroll" aria-label="Разделы урока">
<a href="index.html">Все уроки</a><a href="#sounds">{d['snd_nav']}</a><a href="#phrases">Фразы</a><a href="#grammar">{d['g_nav']}</a><a href="#dialog">Диалог</a><a href="#quiz">Тест</a><a href="#homework">Задание</a><a href="#next">Дальше</a>
</nav>

<section class="band zone" id="sounds">
<div class="in">
<h2>{d['snd_title']}</h2>
<p>{d['snd_intro']}</p>
<div class="snd" id="snd"></div>
</div>
</section>

<section class="band" id="phrases">
<div class="in">
<h2>{d['phr_title']}</h2>
<p>{d['phr_intro']}</p>
<div id="phr"></div>
</div>
</section>

<section class="band zone" id="grammar">
<div class="in gram">
<div>
<h2>{d['g_title']}</h2>
{''.join(f'<p>{p}</p>' for p in d['g_text'])}
</div>
<div class="scroll">
<table>
<thead><tr>{ths}</tr></thead>
<tbody>{rows}</tbody>
</table>
</div>
</div>
</section>

<section class="band" id="dialog">
<div class="in">
<h2>Диалог: {d['dlg_title']}</h2>
<p>Прослушай целиком, потом по одной реплике. На второй раз читай вслух за себя (жёлтые реплики).</p>
<button class="play" id="playAll" type="button">Прослушать весь диалог</button>
<div class="dlg" id="dlg"></div>
</div>
</section>

<section class="band zone" id="quiz">
<div class="in quizw">
<div>
<h2>Проверь себя</h2>
<p>Выбери правильный вариант. Ошибаться можно, ошибка сразу покажет правильный ответ.</p>
<div id="qz"></div>
</div>
<aside class="side" aria-live="polite">
<div class="note">Результат</div>
<div class="score" id="score">0/{len(d['qz'])}</div>
<p id="verdict" class="note">Ответь на все вопросы.</p>
<button class="reset" id="reset" type="button">Пройти заново</button>
</aside>
</div>
</section>

<section class="band" id="homework">
<div class="in">
<h2>Задание до следующего урока</h2>
<ol class="hw">{hw}</ol>
</div>
</section>

<section class="band next" id="next">
<div class="in">
{nextblock}
</div>
</section>

''' + JS.replace('__DATA__', data) + '\n</body>\n</html>\n'

def home():
    card = lambda d: f'<a href="lesson-{d["n"]:02d}.html"><span class="num">{d["n"]}</span><span><b>{d["title"]}</b><span class="d">{d["teaser"]}</span></span></a>'
    cards = ''.join(f'<h3 style="margin:22px 0 10px">{module_name(m)}</h3><div class="home">' + ''.join(card(d) for d in module_lessons(m)) + '</div>'
                    for m in range(1, module_of(TOTAL) + 1))
    last = L[-1]
    search = "Главная страница курса английского с нуля, где каждый день добавляется новый урок, для поездок, учёбы и работы, с объяснениями на русском. Список уроков карточками, каждый открывает интерактивный урок с озвучкой и тестом. Оформлена в жёлто-чёрных цветах аэропортового табло."
    desc = plain(f"Бесплатный курс английского с нуля до B2 с объяснениями на русском: {TOTAL} уроков, новый каждый день. Фразы для поездок, учёбы и работы, озвучка, транскрипция и тесты.")
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'Course', 'name': 'Английский с нуля: для поездок, учёбы и работы',
                     'description': desc, 'url': SITE, 'inLanguage': 'ru', 'isAccessibleForFree': True,
                     'educationalLevel': 'Beginner', 'teaches': 'Английский язык (американский вариант) с нуля до B2',
                     'provider': {'@type': 'Organization', 'name': SITE_NAME, 'url': SITE}}, ensure_ascii=False)
    return head('Английский с нуля бесплатно: курс для поездок, учёбы и работы', search, desc, '',
                f'<script type="application/ld+json">{ld}</script>\n') + f'''
<header class="band top">
<div class="in hero">
<div>
<h1>Английский с нуля: для поездок, учёбы и работы</h1>
<p class="lead">Десять уроков базы, а дальше новый урок каждый день до уровня B2. Бытовой английский идёт вместе с учебным и рабочим: в аэропорту, в аудитории, в письме преподавателю. Объяснения на русском, каждая фраза с озвучкой.</p>
<p>Один урок занимает около 25 минут. Лучше проходить по уроку в два-три дня и каждый день 5 минут повторять фразы вслух.</p>
<div class="pager" style="margin-top:8px"><a class="go" href="lesson-01.html" style="background:#121212;color:#fff;border-color:#121212">Начать с урока 1 →</a></div>
</div>
<div class="pass" aria-label="Маршрут курса">
<div class="main">
<div class="row">
<div><small>Откуда</small><span class="code">0</span><small>с нуля</small></div>
{PLANE}
<div style="text-align:right"><small>Куда</small><span class="code">B2</span><small>учёба и работа</small></div>
</div>
<ol class="route">{''.join(f'<li class="{"now" if d is last else ""}"><span class="n">{d["n"]}</span><a href="lesson-{d["n"]:02d}.html">{html.escape(d["title"])}</a><span class="t">{"новый" if d is last else ""}</span></li>' for d in module_lessons(module_of(TOTAL)))}</ol>
</div>
<div class="stub">
<div><small>Уроков</small><strong style="font-size:28px">{TOTAL}</strong></div>
<div><small>Новый</small><strong>каждый день</strong></div>
<div class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
</div>
</div>
</div>
</header>
<section class="band">
<div class="in">
<h2>Уроки курса</h2>
<p>Каждый урок: звуки или главная схема, фразы с озвучкой и транскрипцией, грамматика в одной таблице, диалог, тест и задание.</p>
{cards}
</div>
</section>
<section class="band next">
<div class="in">
<span class="gate">Самый новый урок</span>
<h2>Урок {last['n']}. {last['title']}</h2>
<p class="lead">{last['teaser']} Новый урок появляется здесь каждый день утром.</p>
<div class="pager"><a class="go" href="lesson-{last['n']:02d}.html">Открыть урок {last['n']} →</a></div>
</div>
</section>
</body>
</html>
'''

out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
os.makedirs(out, exist_ok=True)
open(f'{out}/index.html', 'w').write(home())
for d in L:
    open(f'{out}/lesson-{d["n"]:02d}.html', 'w').write(lesson(d))
open(f'{out}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{SITE}{p}</loc></url>\n' for p in [''] + [f'lesson-{d["n"]:02d}.html' for d in L]) + '</urlset>\n')
open(f'{out}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
print('ok', len(L))
