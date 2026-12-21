const player = $('lessonPlayer');
const audioStatus = $('audioStatus');
const all = $('playAll');
let active = null, frame = 0;
const stop = () => {
  cancelAnimationFrame(frame);
  frame = 0;
  if (active) {
    active.button.classList.remove('on');
    active.button.setAttribute('aria-pressed','false');
  }
  active = null;
  player.pause();
};
const fail = token => {
  if (active !== token) return;
  stop();
  audioStatus.textContent = D.audio.error;
};
const check = () => {
  if (!active) return;
  if (player.currentTime >= active.end || player.ended) stop();
  else if (!player.paused && !frame) frame = requestAnimationFrame(() => { frame = 0; check(); });
};
const play = (range, button) => {
  if (active?.button === button) { stop(); return; }
  stop();
  audioStatus.textContent = '';
  if (!range) { audioStatus.textContent = D.audio.error; return; }
  const [begin,end] = range;
  const token = {end,button};
  active = token;
  button.classList.add('on');
  button.setAttribute('aria-pressed','true');
  try {
    if (!player.src) player.src = D.audio.url;
    player.currentTime = begin;
    Promise.resolve(player.play()).catch(() => fail(token));
  } catch { fail(token); }
};
player.addEventListener('playing',check);
player.addEventListener('timeupdate',check);
player.addEventListener('ended',stop);
player.addEventListener('error',() => fail(active));
document.addEventListener('click',e => {
  const b = e.target.closest('.say');
  if (b) play(Object.hasOwn(D.audio.clips,b.dataset.say) ? D.audio.clips[b.dataset.say] : null,b);
});
all.addEventListener('click',() => play(D.audio.dialog,all));
