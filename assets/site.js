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
      if (right === qs.length && window.dtSparkle) setTimeout(window.dtSparkle, 0);
      s.hidden = false;
    }
  })));
})();
// Kaydırınca beliren öğeler
(function () {
  const els = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { els.forEach(x => x.classList.add('in')); return; }
  const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }), { threshold: .12 });
  els.forEach((x, i) => { x.style.transitionDelay = (i % 4) * 80 + 'ms'; io.observe(x); });
})();
// Okuma ilerleme çubuğu ve zaman çizelgesi çizgisi
(function () {
  const bar = document.querySelector('.progress'), tl = document.querySelector('.tl');
  function onScroll() {
    const h = document.documentElement, max = h.scrollHeight - h.clientHeight;
    if (bar) bar.style.width = (max > 0 ? h.scrollTop / max * 100 : 0) + '%';
    if (tl) { const r = tl.getBoundingClientRect(); const p = Math.min(1, Math.max(0, (innerHeight * .8 - r.top) / r.height)); tl.style.setProperty('--tl', p * 100 + '%'); }
  }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
})();
// Sayaçlar ve yazı makinesi
(function () {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('[data-count]').forEach(b => {
    const n = +b.dataset.count; if (still) { b.textContent = n; return; }
    const t0 = performance.now(), dur = 1200;
    (function f(t) { const k = Math.min(1, (t - t0) / dur); b.textContent = Math.round(n * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(f); })(t0);
  });
  const ty = document.getElementById('typer');
  if (ty && !still) { const s = ty.dataset.text; ty.textContent = ''; let i = 0; setTimeout(function go() { ty.textContent = s.slice(0, ++i); if (i < s.length) setTimeout(go, 55); }, 600); }
})();
// Tam puanda altın kıvılcım
window.dtSparkle = function () {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const cols = ['#f6c14e', '#e8622c', '#f3e6c8', '#8fb3b0'];
  for (let i = 0; i < 60; i++) {
    const s = document.createElement('i'); s.className = 'spark';
    s.style.left = innerWidth / 2 + 'px'; s.style.top = innerHeight / 2 + 'px';
    s.style.background = cols[i % 4];
    s.style.setProperty('--dx', (Math.random() - .5) * innerWidth * .9 + 'px');
    s.style.setProperty('--dy', (Math.random() - .3) * innerHeight * .8 + 'px');
    document.body.appendChild(s); setTimeout(() => s.remove(), 1500);
  }
};
