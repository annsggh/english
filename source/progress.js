// Learner's progress, kept in this browser only (localStorage), shared by all pages and languages.
// {done:{lesson:day}, cards:{'English phrase':[box,dueDay]}, days:[day,...], today:[day,cardsFinished,newCardsSeen]}; day = local calendar day number.
const progress = (() => {
  const KEY = 'english-course-progress';
  const obj = x => x && typeof x === 'object' && !Array.isArray(x) ? x : {};
  let memory = null; // used when the browser blocks storage
  const today = () => { const d = new Date(); return Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5; };
  const read = () => {
    let s = memory;
    if (!s) try { s = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
    s = obj(s);
    return {...s, done: obj(s.done), cards: obj(s.cards), days: Array.isArray(s.days) ? s.days : [], today: Array.isArray(s.today) ? s.today : [0, 0, 0]};
  };
  const update = change => {
    const s = read();
    change(s);
    try { localStorage.setItem(KEY, JSON.stringify(s)); memory = null; } catch (e) { memory = s; }
  };
  const addDay = s => { if (!s.days.includes(today())) s.days.push(today()); };
  const streak = () => {
    const days = new Set(read().days);
    let d = today(), n = 0;
    if (!days.has(d)) d--; // today is not over yet
    while (days.has(d)) { n++; d--; }
    return n;
  };
  const isDone = n => n in read().done;
  // studied: the lesson was done now, so today counts for the streak (not when old lessons are just ticked in the list).
  const setDone = (n, on, studied) => update(s => {
    if (on) { s.done[n] ??= today(); if (studied) addDay(s); } else delete s.done[n];
  });
  return {today, read, update, addDay, streak, isDone, setDone};
})();
