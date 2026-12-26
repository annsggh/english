const player = $('lessonPlayer');
const audioStatus = $('audioStatus');
const all = $('playAll');
// MP3 from audio/ when the lesson has it; otherwise the browser's own English voice.
let active = null, frame = 0, voice = null;
const synth = 'speechSynthesis' in window ? speechSynthesis : null;
const pick = () => { try { const v = synth.getVoices(); voice = v.find(x => /en-US/i.test(x.lang) && /Google|Samantha|Natural/i.test(x.name)) || v.find(x => /^en-(US|GB)/i.test(x.lang)) || v.find(x => /^en/i.test(x.lang)) || null; } catch (e) {} };
if (synth) { pick(); synth.onvoiceschanged = pick; }
const stop = () => {
  cancelAnimationFrame(frame);
  frame = 0;
  if (active) {
    active.cancelled = true;
    active.button.classList.remove('on');
    active.button.setAttribute('aria-pressed','false');
  }
  active = null;
  player.pause();
  try { synth?.cancel(); } catch (e) {}
};
const fail = token => {
  if (!token || active !== token) return;
  stop();
  audioStatus.textContent = D.audio.error;
};
const check = () => {
  if (!active || active.speech) return;
  if (player.currentTime >= active.end || player.ended) stop();
  else if (!player.paused && !frame) frame = requestAnimationFrame(() => { frame = 0; check(); });
};
const claim = button => {
  if (active?.button === button) { stop(); return null; }
  stop();
  audioStatus.textContent = '';
  const token = {button};
  active = token;
  button.classList.add('on');
  button.setAttribute('aria-pressed','true');
  return token;
};
const play = (range, button) => {
  const token = claim(button);
  if (!token) return;
  const [begin,end,file] = range; // file: only on the review page, where clips come from many lessons
  token.end = end;
  try {
    const src = file || D.audio.url;
    if (player.getAttribute('src') !== src) player.src = src;
    player.currentTime = begin;
    Promise.resolve(player.play()).catch(() => fail(token));
  } catch { fail(token); }
};
const say = (t, rate) => new Promise(res => {
  try {
    const u = new SpeechSynthesisUtterance(t);
    u.lang = 'en-US'; if (voice) u.voice = voice; u.rate = rate;
    u.onend = u.onerror = res;
    synth.speak(u);
  } catch (e) { res(); }
});
const speak = async (texts, button, rate) => {
  const token = claim(button);
  if (!token) return;
  token.speech = true;
  if (!synth) { fail(token); return; }
  for (const t of texts) { if (token.cancelled) return; await say(t, rate); }
  if (active === token) stop();
};
player.addEventListener('playing',check);
player.addEventListener('timeupdate',check);
player.addEventListener('ended',stop);
player.addEventListener('error',() => fail(active));
document.addEventListener('click',e => {
  const b = e.target.closest('.say');
  if (!b) return;
  const t = b.dataset.say;
  if (Object.hasOwn(D.audio.clips,t)) play(D.audio.clips[t],b);
  else speak([t],b,.85);
});
all?.addEventListener('click',() => {
  if (D.audio.url && D.audio.dialog) play(D.audio.dialog,all);
  else speak([...document.querySelectorAll('#dlg .say')].map(b => b.dataset.say),all,.9);
});
