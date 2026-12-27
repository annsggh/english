// "All lessons" button: opens the list of all lessons over the current page.
// Without JavaScript (or with Ctrl/Cmd+click) the button is a plain link to the list on the home page.
{
  const menu = document.getElementById('allLessons');
  const open = e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || !menu.showModal) return;
    e.preventDefault();
    for (const a of menu.querySelectorAll('a[data-lesson]')) a.classList.toggle('done', progress.isDone(a.dataset.lesson));
    menu.showModal();
    const now = menu.querySelector('[aria-current]');
    if (now) { now.focus({preventScroll: true}); now.scrollIntoView({block: 'center'}); }
  };
  document.querySelectorAll('a[data-all]').forEach(a => a.addEventListener('click', open));
  // A click on the dark area outside the list or on × closes it (Esc works by itself).
  menu.addEventListener('click', e => { if (e.target === menu || e.target.closest('.x')) menu.close(); });
  addEventListener('pagehide', () => menu.close());
}
