// Review page: phrase cards from finished lessons. A phrase you know comes back after a longer break,
// a phrase you forgot comes back in a few cards and again tomorrow.
const DAILY = 20, NEW = 15, // cards a day; at most NEW of them seen for the first time
  BREAK = [0, 1, 2, 4, 9, 20, 45], LEARNED = 4;
let queue = [], open = false, extra = false;
const missed = new Set();
const cardEl = $('card');

const build = (size, maxNew) => {
  const s = progress.read(), now = progress.today();
  const seen = new Set(), due = [], fresh = [];
  for (const c of D.cards) {
    if (!(c.n in s.done) || seen.has(c.en)) continue;
    seen.add(c.en);
    const p = s.cards[c.en];
    if (!p) fresh.push(c);
    else if (p[1] <= now) due.push([p, c]);
  }
  // Hard phrases first; new ones from the lesson finished last.
  due.sort((a, b) => a[0][0] - b[0][0] || a[0][1] - b[0][1]);
  fresh.sort((a, b) => s.done[b.n] - s.done[a.n] || a.n - b.n);
  const old = due.map(x => x[1]);
  const nNew = Math.min(fresh.length, maxNew, Math.max(Math.ceil(size / 4), size - old.length));
  const list = [...old.slice(0, size - nNew), ...fresh.slice(0, nNew)];
  for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; }
  return list;
};
// today = [day, cards finished, new cards seen]
const dayCount = s => s.today[0] === progress.today() ? [s.today[0], s.today[1] || 0, s.today[2] || 0] : [progress.today(), 0, 0];
const finishedToday = () => dayCount(progress.read())[1];
const restart = () => {
  missed.clear();
  open = false;
  const [, n, fresh] = dayCount(progress.read());
  queue = extra ? build(DAILY, NEW) : build(Math.max(0, DAILY - n), Math.max(0, NEW - fresh));
};

const stats = () => {
  const s = progress.read();
  $('stStreak').textContent = progress.streak();
  $('stDone').textContent = D.lessons.filter(l => l[0] in s.done).length + '/' + D.lessons.length;
  $('stLearned').textContent = new Set(D.cards.filter(c => s.cards[c.en]?.[0] >= LEARNED).map(c => c.en)).size;
};
const picker = () => {
  $('pick').innerHTML = D.lessons.map(([n, title]) => { const on = progress.isDone(n); return `<button type="button" data-lesson="${n}" aria-pressed="${on}"><span class="n">${on ? '✓' : n}</span><span>${esc(title)}</span></button>`; }).join('');
};
const draw = () => {
  stats();
  const c = queue[0];
  if (!c) {
    const any = D.lessons.some(l => progress.isDone(l[0]));
    const more = any && build(DAILY, NEW).length > 0;
    cardEl.innerHTML = any
      ? `<h2>${esc(finishedToday() ? T.finish_h : T.nothing_h)}</h2><p>${esc(more ? T.finish_p : T.nothing_p)}</p>${more ? `<button class="play" type="button" data-act="more">${esc(T.more)}</button>` : ''}`
      : `<h2>${esc(T.empty_h)}</h2><p>${esc(T.empty_p)}</p><a class="play" href="#lessons">${esc(T.empty_btn)}</a>`;
    return;
  }
  const front = D.listen ? `<div class="hear">${btn(c.en)}</div>` : `<div class="ask">${esc(c.tr)}</div>`;
  const answer = `<div class="ans">${btn(c.en)}<div><b lang="en">${esc(c.en)}</b><span class="tr">${esc(T.tr[0] + c.ipa + T.tr[1])}</span>${D.listen && c.tr ? `<div class="ru">${esc(c.tr)}</div>` : ''}</div></div>`;
  cardEl.innerHTML = `<div class="meta"><span>${esc(T.lesson.replace('{n}', c.n))} · ${esc(c.g)}</span><span>${esc(T.left.replace('{n}', queue.length))}</span></div>`
    + (open && D.listen ? '' : front)
    + (open ? answer + `<div class="acts"><button type="button" class="no" data-act="no">${esc(T.no)}</button><button type="button" class="yes" data-act="yes">${esc(T.yes)}</button></div>`
            : `<p class="note">${esc(T.prompt)}</p><button class="play" type="button" data-act="show">${esc(T.show)}</button>`);
};
const grade = knew => {
  const c = queue.shift(), again = missed.has(c.en);
  progress.update(s => {
    const now = progress.today(), box = s.cards[c.en]?.[0];
    s.today = dayCount(s);
    if (box === undefined) s.today[2]++;
    if (!knew) s.cards[c.en] = [1, now + BREAK[1]];
    else if (!again) {
      const next = box === undefined ? 3 : Math.min(box + 1, BREAK.length - 1); // known at first sight: skip the short breaks
      s.cards[c.en] = [next, now + BREAK[next]];
    }
    if (knew) s.today[1]++;
    if (knew && !queue.length) progress.addDay(s);
  });
  if (!knew) { missed.add(c.en); queue.splice(3, 0, c); }
  open = false;
};
const hear = () => cardEl.querySelector('.say')?.click();
cardEl.addEventListener('click', e => {
  const act = e.target.closest('[data-act]')?.dataset.act;
  if (!act) return;
  stop();
  if (act === 'show') open = true;
  else if (act === 'more') { extra = true; restart(); }
  else grade(act === 'yes');
  draw();
  cardEl.focus({preventScroll: true});
  if (open || (D.listen && queue.length)) hear();
});
$('pick').addEventListener('click', e => {
  const b = e.target.closest('[data-lesson]');
  if (!b) return;
  const n = b.dataset.lesson;
  progress.setDone(n, !progress.isDone(n));
  stop();
  restart();
  picker();
  draw();
  $('pick').querySelector(`[data-lesson="${n}"]`).focus({preventScroll: true});
});
restart();
picker();
draw();
