import json, sys, html, os, glob, runpy, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lessons import L

def load(folder, start=None):
    """Lessons from source/<folder>/lesson_NN.py (each defines LESSON = dict(...)), numbered 1..N with no gaps."""
    out = list(start or [])
    for f in sorted(glob.glob(os.path.join(HERE, folder, 'lesson_*.py'))):
        out.append(runpy.run_path(f)['LESSON'])
    out.sort(key=lambda d: d['n'])
    assert [d['n'] for d in out] == list(range(1, len(out) + 1)), f'{folder}: lesson numbers must be 1..N with no gaps'
    return out

# Russian version (site root): lessons 1-10 in lessons.py, 11+ in source/lessons/.
# English version (/en/, for learners from any country): every lesson in source/lessons_en/, same keys,
# explanations in simple English and IPA instead of Russian-letter transcription.
LESSONS = {'ru': load('lessons', L), 'en': load('lessons_en')}

# More languages (explanations in the learner's language): source/lessons_<code>/lesson_NN.py.
# These files are translations of the English lesson: the English phrases, IPA and dialogue lines come from
# source/lessons_en/, the file gives only the text in its own language (see CLAUDE.md, "Other languages").
def overlay(o, e):
    n = e['n']
    assert len(o['snd']) == len(e['snd']), f'lesson {n}: snd count differs from English'
    assert len(o['phr']) == len(e['phr']) and all(len(a[1]) == len(b[1]) for a, b in zip(o['phr'], e['phr'])), f'lesson {n}: phr groups/phrases differ from English'
    assert len(o['dlg']) == len(e['dlg']), f'lesson {n}: dlg count differs from English'
    d = dict(o)
    d['snd'] = [[a[0], a[1], b[2], b[3]] for a, b in zip(o['snd'], e['snd'])]
    d['phr'] = [[a[0], [[p[0], p[1], tr] for p, tr in zip(b[1], a[1])]] for a, b in zip(o['phr'], e['phr'])]
    d['dlg'] = [[b[0], a[0], b[2], a[1]] for a, b in zip(o['dlg'], e['dlg'])]
    return d

EXTRA = ('es', 'fr', 'de', 'it', 'zh')
for code in EXTRA:
    raw = load('lessons_' + code)
    if raw:
        assert len(raw) <= len(LESSONS['en'])
        LESSONS[code] = [overlay(o, LESSONS['en'][o['n'] - 1]) for o in raw]
ORDER = [l for l in ('ru', 'en') + EXTRA if l in LESSONS]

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
    '.langbar{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:6px;margin:0 auto 12px}'
    '.langbar a,.langbar span{font-size:14px;font-weight:600;padding:5px 12px;border-radius:99px;border:1.5px solid #121212;color:#121212;text-decoration:none}'
    '.langbar span{background:#121212;color:var(--sign)}.langbar a:hover,.langbar a:focus-visible{background:rgba(0,0,0,.08)}'
    '</style>')

# Interface text for each language. Lesson content comes from the lesson files.
T = {
 'ru': dict(
    html_lang='ru', locale='ru_RU', dir='', name='Русский',
    site_name='Английский с нуля: бесплатный курс',
    modules={1: 'Модуль 1: база', 2: 'Модуль 2: к уровню B1', 3: 'Модуль 3: к уровню B1+', 4: 'Модуль 4: к уровню B2', 5: 'Модуль 5: B2'},
    module='Модуль {m}', lesson='Урок {n}', all_lessons='Все уроки', listen='Послушать', this_lesson='этот урок', new='новый',
    tr=('[', ']'), right='Верно!', correct='Правильно: ', answered='Отвечено {d} из {t}.',
    v_all='Отлично, все верно! Можно идти дальше.', v_good='Хорошо! Повтори фразы, где ошиблась.', v_again='Повтори фразы урока и пройди тест ещё раз.',
    next_lesson='Следующий урок {n}', newest='Это самый новый урок', tomorrow='Следующий урок появится завтра',
    tomorrow_p='Новый урок добавляется каждый день утром. А пока повтори фразы этого урока вслух и пройди тест ещё раз.',
    lesson_title='Урок {n}: {t} | Английский с нуля',
    lesson_desc='Урок {n} бесплатного курса английского с нуля на русском. {teaser} Фразы с озвучкой, транскрипция, диалог и тест.',
    lesson_search='Урок {n} из {total} курса английского с нуля, объяснения на русском: {t}. Фразы с озвучкой и транскрипцией русскими буквами, грамматика, диалог и тест. Оформлен как посадочный талон и табло аэропорта.',
    say_aloud='Нажимай жёлтые кнопки со звуком и повторяй вслух. Говорить вслух важнее, чем читать.',
    pass_label='План курса в виде посадочного талона', frm='Откуда', frm_s='с нуля', to='Куда', to_s='учёба и работа',
    l_short='Урок', time='Время', minutes='25 мин', sections='Разделы урока', phrases='Фразы', dialog='Диалог', quiz='Тест', hw='Задание', nxt='Дальше',
    dialog_h='Диалог: {t}', dialog_p='Прослушай целиком, потом по одной реплике. На второй раз читай вслух за себя (жёлтые реплики).', play_all='Прослушать весь диалог',
    quiz_h='Проверь себя', quiz_p='Выбери правильный вариант. Ошибаться можно, ошибка сразу покажет правильный ответ.',
    result='Результат', answer_all='Ответь на все вопросы.', reset='Пройти заново', hw_h='Задание до следующего урока',
    home_title='Английский с нуля бесплатно: курс для поездок, учёбы и работы',
    home_h1='Английский с нуля: для поездок, учёбы и работы',
    home_lead='Десять уроков базы, а дальше новый урок каждый день до уровня B2. Бытовой английский идёт вместе с учебным и рабочим: в аэропорту, в аудитории, в письме преподавателю. Объяснения на русском, каждая фраза с озвучкой.',
    home_p='Один урок занимает около 25 минут. Лучше проходить по уроку в два-три дня и каждый день 5 минут повторять фразы вслух.',
    start='Начать с урока 1 →', route_label='Маршрут курса', lessons_n='Уроков', new_s='Новый', every_day='каждый день',
    lessons_h='Уроки курса', lessons_p='Каждый урок: звуки или главная схема, фразы с озвучкой и транскрипцией, грамматика в одной таблице, диалог, тест и задание.',
    game_gate='Игра', game_h='Гонки Curious Fox', game_p='Бесплатная игра от автора курса: ночные гонки по пяти городам и сюжет, который учит английскому. Играй прямо в браузере, а с телефона её можно поставить как приложение.', game_btn='Играть в Гонки Curious Fox →',
    race_gate='Игра', race_h='Закрепи в гонке', race_p='Глава «{chapter}» в гонках Curious Fox повторяет фразы этого урока. Пройди её, а потом тест ниже.', race_btn='Играть главу →',
    newest_s='Самый новый урок', newest_p=' Новый урок появляется здесь каждый день утром.', open_l='Открыть урок {n} →',
    home_desc='Бесплатный курс английского с нуля до B2 с объяснениями на русском: {total} уроков, новый каждый день. Фразы для поездок, учёбы и работы, озвучка, транскрипция и тесты.',
    home_search='Главная страница курса английского с нуля, где каждый день добавляется новый урок, для поездок, учёбы и работы, с объяснениями на русском. Список уроков карточками, каждый открывает интерактивный урок с озвучкой и тестом. Оформлена в жёлто-чёрных цветах аэропортового табло.',
    ld_name='Английский с нуля: для поездок, учёбы и работы', ld_teaches='Английский язык (американский вариант) с нуля до B2',
    other='English version', other_title='This course in English, for learners from any country'),
 'en': dict(
    html_lang='en', locale='en_US', dir='en/', name='English',
    site_name='English from Zero: a free course',
    modules={1: 'Module 1: the basics', 2: 'Module 2: toward B1', 3: 'Module 3: toward B1+', 4: 'Module 4: toward B2', 5: 'Module 5: B2'},
    module='Module {m}', lesson='Lesson {n}', all_lessons='All lessons', listen='Listen', this_lesson='this lesson', new='new',
    tr=('/', '/'), right='Correct!', correct='Correct answer: ', answered='{d} of {t} answered.',
    v_all='Excellent, all correct! You are ready for the next lesson.', v_good='Good job! Repeat the phrases you missed.', v_again='Repeat the phrases of this lesson and try the quiz again.',
    next_lesson='Next: lesson {n}', newest='This is the newest lesson', tomorrow='The next lesson comes tomorrow',
    tomorrow_p='A new lesson is added every morning. Until then, say the phrases of this lesson out loud and take the quiz again.',
    lesson_title='Lesson {n}: {t} | Free English Course',
    lesson_desc='Lesson {n} of a free English course for beginners. {teaser} Phrases with audio and IPA, a dialogue and a quiz.',
    lesson_search='Lesson {n} of {total} of a free English course for beginners from any country, explained in simple English: {t}. Phrases with audio and IPA, grammar, a dialogue and a quiz. Designed like a boarding pass and an airport sign.',
    say_aloud='Press the yellow sound buttons and repeat out loud. Speaking is more important than reading.',
    pass_label='Course plan as a boarding pass', frm='From', frm_s='zero', to='To', to_s='study and work',
    l_short='Lesson', time='Time', minutes='25 min', sections='Lesson sections', phrases='Phrases', dialog='Dialogue', quiz='Quiz', hw='Homework', nxt='Next',
    dialog_h='Dialogue: {t}', dialog_p='Listen to the whole dialogue, then line by line. The second time, read the yellow lines out loud: that is you.', play_all='Play the whole dialogue',
    quiz_h='Check yourself', quiz_p='Choose the right answer. Mistakes are fine: you will see the correct answer right away.',
    result='Score', answer_all='Answer all the questions.', reset='Try again', hw_h='Homework for next time',
    home_title='Free English Course from Zero: English for Travel, Study and Work',
    home_h1='English from zero: for travel, study and work',
    home_lead='Ten lessons of basics, then a new lesson every day, all the way to B2. Everyday English goes together with English for study and work: at the airport, in class, in an email to your professor. Simple explanations in English, and every phrase has audio.',
    home_p='Free for everyone, in any country. One lesson takes about 25 minutes. Do one lesson every two or three days and say the phrases out loud for 5 minutes every day.',
    start='Start with lesson 1 →', route_label='Course route', lessons_n='Lessons', new_s='New', every_day='every day',
    lessons_h='Course lessons', lessons_p='Every lesson has: sounds or a key pattern, phrases with audio and IPA, grammar in one table, a dialogue, a quiz and homework.',
    game_gate='Game', game_h='Curious Fox Racing', game_p='A free game from the author of this course: night races through five cities and a story that teaches English. Play it in your browser, or install it on your phone like an app.', game_btn='Play Curious Fox Racing →',
    race_gate='Game', race_h='Practice in the race', race_p='The chapter "{chapter}" in Curious Fox Racing uses the phrases of this lesson. Play it, then take the quiz below.', race_btn='Play the chapter →',
    newest_s='Newest lesson', newest_p=' A new lesson appears here every morning.', open_l='Open lesson {n} →',
    home_desc='A free English course from zero to B2 for learners from any country: {total} lessons, a new one every day. Phrases for travel, study and work, with audio, IPA and quizzes.',
    home_search='Home page of a free English course for beginners from any country, explained in simple English, with a new lesson every day, for travel, study and work. Lesson cards open interactive lessons with audio and quizzes. Yellow and black airport-sign design.',
    ld_name='English from zero: for travel, study and work', ld_teaches='English (American) from zero to B2',
    other='Русская версия', other_title='Этот курс с объяснениями на русском'),
}
from ui import T_MORE
T.update(T_MORE)
from review_ui import REVIEW

# Helpers and saved progress, used by the scripts of lesson, review and home pages.
PROGRESS = ''.join(open(os.path.join(HERE, f), encoding='utf-8').read() for f in ('progress.js', 'menu.js'))
SHARED = r'''const ico='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor"/><path d="M16 8.5a5 5 0 010 7M18.5 6a8.5 8.5 0 010 12" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg>';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const btn=t=>`<button class="say" type="button" aria-pressed="false" data-say="${esc(t)}" aria-label="${esc(T.listen)}: ${esc(t)}">${ico}</button>`;
const note=s=>s?`<div class="ru">${esc(s)}</div>`:'';
const $=i=>document.getElementById(i);
''' + PROGRESS

JS = r'''<script>
{
const D=__DATA__,T=D.t;
__SHARED__
$('route').innerHTML=D.route.map(([k,r])=>`<li class="${k===D.n?'now':''}" data-lesson="${k}"><span class="n">${k}</span><a href="lesson-${String(k).padStart(2,'0')}.html">${esc(r)}</a><span class="t">${k===D.n?esc(T.this_lesson):''}</span></li>`).join('');
$('snd').innerHTML=D.snd.map(s=>`<div class="card"><div class="big">${esc(s[0])}</div><p>${esc(s[1])}</p><div class="ex">${btn(s[2])}<span><b>${esc(s[2])}</b> <span class="note">${esc(s[3])}</span></span></div></div>`).join('');
$('phr').innerHTML=D.phr.map(g=>`<div class="grp">${esc(g[0])}</div><div class="grid">${g[1].map(p=>`<div class="ph">${btn(p[0])}<div><b>${esc(p[0])}</b><span class="tr">${esc(T.tr[0]+p[1]+T.tr[1])}</span>${note(p[2])}</div></div>`).join('')}</div>`).join('');
$('dlg').innerHTML=D.dlg.map(d=>`<div class="line ${d[0]}">${btn(d[2])}<div class="bubble txt"><div class="who">${esc(d[1])}</div><b>${esc(d[2])}</b>${note(d[3])}</div></div>`).join('');
const qz=D.qz;let st={a:{}};const qEl=$('qz');
const draw=()=>{
qEl.innerHTML=qz.map((q,i)=>{const a=st.a[i];return `<div class="q"><h3>${i+1}. ${esc(q[0])}</h3><div class="opts">${q[1].map((o,j)=>{let c='';if(a!==undefined){if(j===q[2])c='right';else if(j===a)c='wrong'}return `<button type="button" data-q="${i}" data-o="${j}" class="${c}" ${a!==undefined?'disabled':''}>${esc(o)}</button>`}).join('')}</div><div class="fb">${a===undefined?'':a===q[2]?esc(T.right):esc(T.correct)+esc(q[1][q[2]])}</div></div>`}).join('');
const done=Object.keys(st.a).length,ok=qz.filter((q,i)=>st.a[i]===q[2]).length;
$('score').textContent=ok+'/'+qz.length;
$('verdict').textContent=done<qz.length?T.answered.replace('{d}',done).replace('{t}',qz.length):ok===qz.length?T.v_all:ok>=qz.length-2?T.v_good:T.v_again;
};
qEl.addEventListener('click',e=>{const b=e.target.closest('button[data-q]');if(!b)return;st.a[b.dataset.q]=+b.dataset.o;draw()});
$('reset').addEventListener('click',()=>{st={a:{}};draw()});
window.claude?.hot?.snapshot(()=>st);
const start=d=>{if(d&&d.a)st=d;draw()};
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data??{});
__PLAYER__
// Lesson done: automatically after the last quiz question, or by hand with the button.
const mark=$('mark');
const showDone=()=>{const on=progress.isDone(D.n);mark.textContent=on?T.marked:T.mark;mark.setAttribute('aria-pressed',on);document.querySelectorAll('#route li').forEach(li=>li.classList.toggle('done',progress.isDone(li.dataset.lesson)))};
mark.addEventListener('click',()=>{progress.setDone(D.n,!progress.isDone(D.n),true);showDone()});
qEl.addEventListener('click',e=>{if(e.target.closest('button[data-q]')&&Object.keys(st.a).length===qz.length){progress.setDone(D.n,true,true);showDone()}});
addEventListener('pageshow',showDone);
showDone();
}
</script>'''

# SEO: public address of the site. Every page gets title, description, canonical, hreflang and Open Graph tags;
# sitemap.xml and robots.txt are rebuilt on every run, so new lessons get into the sitemap automatically.
SITE = 'https://annsggh.github.io/english/'
OG_IMAGE = SITE + 'og-image.png'
# Anna's free game, shown on both home pages.
GAME_URL = 'https://annsggh.github.io/night-racers/'
# Telegram practice is kept in the source generator for future daily lessons.
BOT_URL = 'https://t.me/CuriousFoxEnglishBot'
BOT_LABEL = {
    'ru': 'Практиковаться в Telegram бесплатно 🦊',
    'en': 'Practise in Telegram for free 🦊',
    'es': 'Practica gratis en Telegram 🦊',
    'fr': 'Pratiquer gratuitement sur Telegram 🦊',
    'de': 'Kostenlos auf Telegram üben 🦊',
    'it': 'Fai pratica gratis su Telegram 🦊',
    'zh': '在 Telegram 免费练习 🦊',
}
# "Practice in the race" button in lessons: lesson number -> game chapter number.
# The link opens that chapter in the page language (?chapter=N&lang=xx). A lesson without an entry shows no button.
# Chapters come from the game (Curious Fox Racing v1.8.0); add new lessons here when the game adds chapters.
GAME_CHAPTERS = {  # chapter -> (English name, Russian name)
    1: ('First Night', 'Первая ночь'),
    2: ('Takedown', 'Таран'),
    3: ('Harbor Rain', 'Ливень в гавани'),
    4: ('Frost Hills', 'Морозные холмы'),
    5: ('Boss: Cobra', 'Босс: Кобра'),
}
GAME_LINKS = {1: 1, 3: 1, 4: 2, 2: 3, 10: 4, 7: 5}
# Google Search Console "HTML tag" verification code (content="..."), empty = no tag.
GOOGLE_VERIFY = ''
YANDEX_VERIFY = ''

def plain(s, limit=160):
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) > limit:
        s = s[:limit - 1].rsplit(' ', 1)[0].rstrip(' ,.:;') + '…'
    return s

def has_page(lang, file):
    """Does this page exist in that language? file is 'index.html', 'review.html' or 'lesson-NN.html'."""
    if file in ('index.html', 'review.html'):
        return True
    return int(file[7:9]) <= len(LESSONS[lang])

def url(lang, file):
    return SITE + T[lang]['dir'] + ('' if file == 'index.html' else file)

def alternates(file):
    """Language versions of one page, for hreflang and the sitemap."""
    return [(l, url(l, file)) for l in ORDER if has_page(l, file)]

def langbar(lang, file):
    """Language switch: every other language's version of the same page (or its home page if that lesson is not there yet)."""
    up = '../' if T[lang]['dir'] else ''
    items = []
    for o in ORDER:
        t = T[o]
        if o == lang:
            items.append(f'<span lang="{t["html_lang"]}">{t["name"]}</span>')
        else:
            target = file if has_page(o, file) else 'index.html'
            items.append(f'<a href="{up}{t["dir"]}{target}" lang="{t["html_lang"]}" hreflang="{t["html_lang"]}">{t["name"]}</a>')
    return f'<nav class="in langbar" aria-label="Language">{"".join(items)}</nav>'

def head(lang, title, search, desc, file, extra=''):
    t = T[lang]
    e = html.escape
    alt = alternates(file)
    hreflang = ''.join(f'<link rel="alternate" hreflang="{T[l]['html_lang']}" href="{u}">\n' for l, u in alt)
    if len(alt) > 1:
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{url("en", file)}">\n'
    verify = ''.join(f'<meta name="{k}" content="{e(v)}">\n' for k, v in (('google-site-verification', GOOGLE_VERIFY), ('yandex-verification', YANDEX_VERIFY)) if v)
    return f'''<!DOCTYPE html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url(lang, file)}">
{hreflang}<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(t['site_name'])}">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(lang, file)}">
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

def module_of(n): return (n - 1) // 10 + 1
def module_name(lang, m): return T[lang]['modules'].get(m, T[lang]['module'].format(m=m))
def module_lessons(lang, m): return [d for d in LESSONS[lang] if module_of(d['n']) == m]

JS_KEYS = ('listen', 'this_lesson', 'tr', 'right', 'correct', 'answered', 'v_all', 'v_good', 'v_again')

CLOSE = {'ru': 'Закрыть', 'en': 'Close', 'es': 'Cerrar', 'fr': 'Fermer', 'de': 'Schließen', 'it': 'Chiudi', 'zh': '关闭'}

def all_link(lang, cls=''):
    """"All lessons" button: menu.js opens the list from lessons_menu(); the link itself is the fallback."""
    attr = f' class="{cls}"' if cls else ''
    icon = '<span aria-hidden="true">☰</span> ' if cls else ''
    return f'<a{attr} href="index.html#all" data-all aria-haspopup="dialog">{icon}{T[lang]["all_lessons"]}</a>'

def lessons_menu(lang, current=0):
    """The list of all lessons by module, on every page."""
    item = lambda d: (f'<li><a href="lesson-{d["n"]:02d}.html" data-lesson="{d["n"]}"{" aria-current=page" if d["n"] == current else ""}>'
                      f'<span class="n">{d["n"]}</span><span>{html.escape(d["title"])}</span></a></li>')
    groups = ''.join(f'<h3>{module_name(lang, m)}</h3><ol>{"".join(map(item, module_lessons(lang, m)))}</ol>'
                     for m in range(1, module_of(len(LESSONS[lang])) + 1))
    return f'''<dialog class="menu" id="allLessons" aria-labelledby="allLessonsTitle">
<div class="bar"><h2 id="allLessonsTitle">{T[lang]['all_lessons']}</h2><button class="x" type="button" aria-label="{CLOSE[lang]}">×</button></div>
<div class="list">{groups}</div>
</dialog>
'''

def game_block(lang, n):
    if n not in GAME_LINKS:
        return ''
    t = T[lang]
    ch = GAME_LINKS[n]
    en_name, ru_name = GAME_CHAPTERS[ch]
    chapter = ru_name if lang == 'ru' else en_name
    link = f"{GAME_URL}?chapter={ch}&lang={lang}"
    return f'''<section class="band next" id="race">
<div class="in">
<span class="gate">{t['race_gate']}</span>
<h2>{t['race_h']}</h2>
<p class="lead">{t['race_p'].format(chapter=html.escape(chapter))}</p>
<div class="pager"><a class="go" href="{html.escape(link)}" rel="noopener">{t['race_btn']}</a></div>
</div>
</section>

'''

AUDIO_ERRORS = {
    'ru': 'Не удалось воспроизвести запись. Проверь подключение и попробуй снова.',
    'en': 'Could not play the recording. Check your connection and try again.',
    'es': 'No se pudo reproducir el audio. Comprueba tu conexión e inténtalo de nuevo.',
    'fr': 'Impossible de lire l’audio. Vérifie ta connexion et réessaie.',
    'de': 'Audio konnte nicht abgespielt werden. Prüfe deine Verbindung und versuche es erneut.',
    'it': 'Impossibile riprodurre l’audio. Controlla la connessione e riprova.',
    'zh': '无法播放录音。请检查网络连接后重试。',
}
NO_AUDIO = set()
PLAYER = open(os.path.join(HERE, 'player.js'), encoding='utf-8').read()

def lesson_audio(lang, d):
    # No MP3 yet (source/render_audio.py not run): the page falls back to the browser voice.
    index = AUDIO.get(str(d['n']))
    if not index:
        NO_AUDIO.add(d['n'])
        return dict(url=None, clips={}, dialog=None, error=AUDIO_ERRORS[lang])
    phrases = dict.fromkeys([s[2] for s in d['snd']] + [p[0] for _, pp in d['phr'] for p in pp]
                            + [r[2] for r in d['dlg']])
    tracks = {t: index['clips'][t] for t in phrases if t in index['clips']}
    if len(tracks) < len(phrases) or lang not in index['dialog']:
        NO_AUDIO.add(d['n'])
    path = ('../' if lang != 'ru' else '') + 'audio/' + index['file']
    # A stale recording of the dialogue would not match the page: use the browser voice for it then.
    dialog = index['dialog'].get(lang) if all(r[2] in index['clips'] for r in d['dlg']) else None
    return dict(url=path, clips=tracks, dialog=dialog, error=AUDIO_ERRORS[lang])

def lesson(lang, d):
    t, Ls = T[lang], LESSONS[lang]
    n, total = d['n'], len(Ls)
    file = f'lesson-{n:02d}.html'
    nxt = Ls[n] if n < total else None
    rows = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in d['gtable'][1])
    ths = ''.join(f'<th>{c}</th>' for c in d['gtable'][0])
    hw = ''.join(f'<li><span>{h}</span></li>' for h in d['hw'])
    prev = f'<a href="lesson-{n-1:02d}.html">← {t["lesson"].format(n=n-1)}</a>' if n > 1 else ''
    if nxt:
        nextblock = f'''<span class="gate">{t['next_lesson'].format(n=n+1)}</span>
<h2>{nxt['title']}</h2>
<p class="lead">{nxt['teaser']}</p>
<div class="pager">{prev}{all_link(lang)}<a class="go" href="lesson-{n+1:02d}.html">{t['lesson'].format(n=n+1)} →</a></div>'''
    else:
        nextblock = f'''<span class="gate">{t['newest']}</span>
<h2>{t['tomorrow']}</h2>
<p class="lead">{t['tomorrow_p']}</p>
<div class="pager">{prev}{all_link(lang)}</div>'''
    data = json.dumps({'n': n, 'route': [[x['n'], x['title']] for x in module_lessons(lang, module_of(n))], 'snd': d['snd'], 'phr': d['phr'], 'dlg': d['dlg'], 'qz': d['qz'], 'audio': lesson_audio(lang, d),
                       't': {k: t[k] for k in JS_KEYS} | {k: REVIEW[lang][k] for k in ('mark', 'marked')}}, ensure_ascii=False).replace('</', '<\\/')
    search = t['lesson_search'].format(n=n, total=total, t=d['title'])
    desc = plain(t['lesson_desc'].format(n=n, teaser=d['teaser']))
    return head(lang, t['lesson_title'].format(n=n, t=d['title']), search, desc, file) + f'''
<header class="band top">
{langbar(lang, file)}
<div class="in hero">
<div>
<h1>{t['lesson'].format(n=n)}{t.get('sep', '. ')}{d['title']}</h1>
<p class="lead">{d['lead']}</p>
<p>{t['say_aloud']}</p>
</div>
<div class="pass" aria-label="{t['pass_label']}">
<div class="main">
<div class="row">
<div><small>{t['frm']}</small><span class="code">0</span><small>{t['frm_s']}</small></div>
{PLANE}
<div style="text-align:right"><small>{t['to']}</small><span class="code">B2</span><small>{t['to_s']}</small></div>
</div>
<ol class="route" id="route"></ol>
</div>
<div class="stub">
<div><small>{t['l_short']}</small><strong style="font-size:28px">{n}/{total}</strong></div>
<div><small>{t['time']}</small><strong>{t['minutes']}</strong></div>
<div class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
</div>
</div>
</div>
</header>

<nav class="scroll" aria-label="{t['sections']}">
{all_link(lang, 'all')}<a href="#sounds">{d['snd_nav']}</a><a href="#phrases">{t['phrases']}</a><a href="#grammar">{d['g_nav']}</a><a href="#dialog">{t['dialog']}</a><a href="#quiz">{t['quiz']}</a><a href="#homework">{t['hw']}</a><a href="#next">{t['nxt']}</a><a href="review.html">{REVIEW[lang]['nav']}</a>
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
<h2>{t['dialog_h'].format(t=d['dlg_title'])}</h2>
<p>{t['dialog_p']}</p>
<button class="play" id="playAll" type="button" aria-pressed="false">{t['play_all']}</button>
<div class="dlg" id="dlg"></div>
<audio id="lessonPlayer" preload="none" hidden></audio>
<p id="audioStatus" class="note" role="status" style="position:fixed;bottom:1rem;left:1rem;right:1rem;margin:0;text-align:center;pointer-events:none"></p>
</div>
</section>

{game_block(lang, n)}<section class="band zone" id="quiz">
<div class="in quizw">
<div>
<h2>{t['quiz_h']}</h2>
<p>{t['quiz_p']}</p>
<div id="qz"></div>
</div>
<aside class="side" aria-live="polite">
<div class="note">{t['result']}</div>
<div class="score" id="score">0/{len(d['qz'])}</div>
<p id="verdict" class="note">{t['answer_all']}</p>
<button class="reset" id="reset" type="button">{t['reset']}</button>
</aside>
</div>
</section>

<section class="band" id="homework">
<div class="in">
<h2>{t['hw_h']}</h2>
<ol class="hw">{hw}</ol>
<div class="donebar"><button class="play" id="mark" type="button" aria-pressed="false">{REVIEW[lang]['mark']}</button><a href="review.html">{REVIEW[lang]['go']}</a></div>
</div>
</section>

<section class="band next" id="next">
<div class="in">
{nextblock}
</div>
</section>

''' + lessons_menu(lang, n) + JS.replace('__SHARED__', SHARED).replace('__PLAYER__', PLAYER).replace('__DATA__', data) + '\n</body>\n</html>\n'

REVIEW_JS = r'''<script>
{
const D=__DATA__,T=D.t;
__SHARED__
__PLAYER__
__REVIEW__
}
</script>'''

HOME_JS = r'''<script>
{
__PROGRESS__
const show = () => {
  const cards = [...document.querySelectorAll('.home a[data-lesson]')];
  let done = 0;
  for (const a of cards) {
    const on = progress.isDone(a.dataset.lesson);
    if (on) done++;
    a.classList.toggle('done', on);
    a.querySelector('.badge')?.remove();
    if (on) a.lastElementChild.insertAdjacentHTML('beforeend', '<span class="badge"></span>'), a.querySelector('.badge').textContent = __BADGE__;
  }
  document.getElementById('stStreak').textContent = progress.streak();
  document.getElementById('stDone').textContent = done + '/' + cards.length;
  document.getElementById('todayDone').hidden = !progress.read().days.includes(progress.today());
};
addEventListener('pageshow', show);
show();
}
</script>'''

def stat_row(lang, keys):
    r = REVIEW[lang]
    total = len(LESSONS[lang])
    return '<div class="stats">' + ''.join(
        f'<div><strong id="st{k.title()}">{f"0/{total}" if k == "done" else 0}</strong><span>{r[k]}</span></div>' for k in keys) + '</div>'

def review(lang):
    """Phrase cards from all lessons; the page itself shows only those from lessons marked as done."""
    t, r, Ls = T[lang], REVIEW[lang], LESSONS[lang]
    cards, clips = [], {}
    for d in Ls:
        audio = lesson_audio(lang, d)
        for group, phrases in d['phr']:
            for en, ipa, tr in phrases:
                cards.append(dict(n=d['n'], g=group, en=en, ipa=ipa, tr=tr))
                if en in audio['clips']:
                    clips[en] = [*audio['clips'][en], audio['url']]
    # listen: the English version has no translation to ask from, so its cards start from the sound.
    data = json.dumps({'cards': cards, 'lessons': [[d['n'], d['title']] for d in Ls], 'listen': lang == 'en',
                       'audio': dict(url=None, clips=clips, dialog=None, error=AUDIO_ERRORS[lang]),
                       't': r | {k: t[k] for k in ('listen', 'tr', 'lesson')}}, ensure_ascii=False).replace('</', '<\\/')
    return head(lang, r['title'], r['desc'], r['desc'], 'review.html') + f'''
<header class="band top slim">
{langbar(lang, 'review.html')}
<div class="in">
<h1>{r['h1']}</h1>
<p class="lead">{r['lead']}</p>
</div>
</header>

<nav class="scroll" aria-label="{r['nav']}">
{all_link(lang, 'all')}<a href="#lessons">{r['pick_h']}</a>
</nav>

<section class="band zone slim">
<div class="in">
<div class="flash" id="card" tabindex="-1" aria-live="polite"></div>
<audio id="lessonPlayer" preload="none" hidden></audio>
<p id="audioStatus" class="note" role="status"></p>
<div class="under">{stat_row(lang, ('streak', 'done', 'learned'))}</div>
</div>
</section>

<section class="band" id="lessons">
<div class="in">
<h2>{r['pick_h']}</h2>
<p>{r['pick_p']}</p>
<div class="pick" id="pick"></div>
<p class="note">{r['saved']}</p>
</div>
</section>

''' + lessons_menu(lang) + (REVIEW_JS.replace('__SHARED__', SHARED).replace('__PLAYER__', PLAYER)
           .replace('__REVIEW__', open(os.path.join(HERE, 'review.js'), encoding='utf-8').read())
           .replace('__DATA__', data)) + '\n</body>\n</html>\n'

def home(lang):
    t, r, Ls = T[lang], REVIEW[lang], LESSONS[lang]
    total = len(Ls)
    card = lambda d: f'<a href="lesson-{d["n"]:02d}.html" data-lesson="{d["n"]}"><span class="num">{d["n"]}</span><span><b>{d["title"]}</b><span class="d">{d["teaser"]}</span></span></a>'
    cards = ''.join(f'<h3 style="margin:22px 0 10px">{module_name(lang, m)}</h3><div class="home">' + ''.join(card(d) for d in module_lessons(lang, m)) + '</div>'
                    for m in range(1, module_of(total) + 1))
    last = Ls[-1]
    desc = plain(t['home_desc'].format(total=total))
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'Course', 'name': t['ld_name'],
                     'description': desc, 'url': url(lang, 'index.html'), 'inLanguage': t['html_lang'], 'isAccessibleForFree': True,
                     'educationalLevel': 'Beginner', 'teaches': t['ld_teaches'],
                     'provider': {'@type': 'Organization', 'name': t['site_name'], 'url': SITE}}, ensure_ascii=False)
    route = ''.join(f'<li class="{"now" if d is last else ""}"><span class="n">{d["n"]}</span><a href="lesson-{d["n"]:02d}.html">{html.escape(d["title"])}</a><span class="t">{t["new"] if d is last else ""}</span></li>' for d in module_lessons(lang, module_of(total)))
    return head(lang, t['home_title'], t['home_search'], desc, 'index.html',
                f'<script type="application/ld+json">{ld}</script>\n') + f'''
<header class="band top">
{langbar(lang, 'index.html')}
<div class="in hero">
<div>
<h1>{t['home_h1']}</h1>
<p class="lead">{t['home_lead']}</p>
<p>{t['home_p']}</p>
<div class="pager" style="margin-top:8px"><a class="go" href="lesson-01.html" style="background:#121212;color:#fff;border-color:#121212">{t['start']}</a></div>
</div>
<div class="pass" aria-label="{t['route_label']}">
<div class="main">
<div class="row">
<div><small>{t['frm']}</small><span class="code">0</span><small>{t['frm_s']}</small></div>
{PLANE}
<div style="text-align:right"><small>{t['to']}</small><span class="code">B2</span><small>{t['to_s']}</small></div>
</div>
<ol class="route">{route}</ol>
</div>
<div class="stub">
<div><small>{t['lessons_n']}</small><strong style="font-size:28px">{total}</strong></div>
<div><small>{t['new_s']}</small><strong>{t['every_day']}</strong></div>
<div class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
</div>
</div>
</div>
</header>
<nav class="scroll" aria-label="{t['lessons_h']}">
{all_link(lang, 'all')}<a href="review.html">{r['nav']}</a><a href="#game">{t['game_gate']}</a>
</nav>
<section class="band zone" id="review">
<div class="in">
<h2>{r['h1']}</h2>
<p class="lead">{r['home_p']}</p>
{stat_row(lang, ('streak', 'done'))}
<p id="todayDone" hidden>{r['home_today']}</p>
<a class="play" href="review.html">{r['home_btn']}</a>
</div>
</section>
<section class="band next" id="game">
<div class="in">
<span class="gate">{t['game_gate']}</span>
<h2>{t['game_h']}</h2>
<p class="lead">{t['game_p']}</p>
<div class="pager"><a class="go" href="{GAME_URL}" rel="noopener">{t['game_btn']}</a><a href="{BOT_URL}" target="_blank" rel="noopener noreferrer">{BOT_LABEL[lang]}</a></div>
</div>
</section>
<section class="band" id="all">
<div class="in">
<h2>{t['lessons_h']}</h2>
<p>{t['lessons_p']}</p>
{cards}
</div>
</section>
<section class="band next">
<div class="in">
<span class="gate">{t['newest_s']}</span>
<h2>{t['lesson'].format(n=last['n'])}{t.get('sep', '. ')}{last['title']}</h2>
<p class="lead">{last['teaser']}{t['newest_p']}</p>
<div class="pager"><a class="go" href="lesson-{last['n']:02d}.html">{t['open_l'].format(n=last['n'])}</a></div>
</div>
</section>
''' + lessons_menu(lang) + HOME_JS.replace('__PROGRESS__', PROGRESS).replace('__BADGE__', json.dumps(r['badge'], ensure_ascii=False)) + '\n</body>\n</html>\n'

if __name__ == '__main__':
    with open(os.path.join(HERE, 'audio_index.json'), encoding='utf-8') as f:
        AUDIO = json.load(f)
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
    files = []
    for lang in ORDER:
        d_out = os.path.join(out, T[lang]['dir'])
        os.makedirs(d_out, exist_ok=True)
        open(os.path.join(d_out, 'index.html'), 'w').write(home(lang))
        open(os.path.join(d_out, 'review.html'), 'w').write(review(lang))
        for d in LESSONS[lang]:
            open(os.path.join(d_out, f'lesson-{d["n"]:02d}.html'), 'w').write(lesson(lang, d))
    pages = ['index.html', 'review.html'] + [f'lesson-{n:02d}.html' for n in range(1, max(len(v) for v in LESSONS.values()) + 1)]
    sm = ''
    for p in pages:
        alt = alternates(p)
        links = ''.join(f'<xhtml:link rel="alternate" hreflang="{T[l]['html_lang']}" href="{u}"/>' for l, u in alt) if len(alt) > 1 else ''
        sm += ''.join(f'<url><loc>{u}</loc>{links}</url>\n' for _, u in alt)
    open(f'{out}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + sm + '</urlset>\n')
    open(f'{out}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
    counts = {l: len(LESSONS[l]) for l in ORDER}
    missing = [l for l in ORDER if counts[l] != counts['ru']]
    if missing:
        # Not 'ok': every lesson must exist in every language before publishing.
        print(f'ERROR: lesson counts differ: {counts}. Create the missing lesson files for {missing} '
              f'(source/lessons_en/ and source/lessons_<code>/, see CLAUDE.md), then run gen.py again.')
        sys.exit(1)
    print('ok', counts['ru'], ' '.join(f'{l} {counts[l]}' for l in ORDER[1:]))
    if NO_AUDIO:
        # The pages still work (browser voice), but the MP3 should be made: see CLAUDE.md.
        print('AUDIO MISSING for lessons', sorted(NO_AUDIO), '- run source/render_audio.py, then gen.py again')
