// Arama ve kategori filtresi (ana sayfa)
(function () {
  const q = document.getElementById('q'), grid = document.getElementById('grid');
  if (!q || !grid) return;
  let cat = '';
  const tr = s => s.toLocaleLowerCase('tr');
  function apply() {
    const t = tr(q.value.trim()); let n = 0;
    grid.querySelectorAll('.card').forEach(c => {
      const show = (!cat || c.dataset.cat === cat) && (!t || c.dataset.q.includes(t));
      c.hidden = !show; if (show) n++;
    });
    document.getElementById('empty').hidden = n > 0;
  }
  q.addEventListener('input', apply);
  document.querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.chip').forEach(x => x.classList.remove('on'));
    b.classList.add('on'); cat = b.dataset.cat; apply();
  }));
})();
// Quiz (konu sayfası)
(function () {
  const qs = document.querySelectorAll('.quiz .q');
  if (!qs.length) return;
  let done = 0, right = 0;
  qs.forEach(q => q.querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
    if (q.dataset.done) return;
    q.dataset.done = 1; done++;
    const a = +q.dataset.answer, i = +b.dataset.i;
    if (a === i) right++; else b.classList.add('no');
    q.querySelectorAll('button')[a].classList.add('ok');
    q.querySelector('.ex').hidden = false;
    if (done === qs.length) {
      const s = document.querySelector('.quiz .score');
      s.textContent = `${qs.length} sorudan ${right} doğru. ` + (right === qs.length ? 'Tam puan!' : 'Videoyu izleyip tekrar dene.');
      s.hidden = false;
    }
  })));
})();
