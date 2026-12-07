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
// Tarihte bugün: tarayıcının tarihine göre yenile, kayıt yoksa en yakın olayı göster
(function () {
  const AY = ['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'];
  const now = new Date(), md = String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  document.querySelectorAll('.today[data-events]').forEach(box => {
    let ev; try { ev = JSON.parse(box.dataset.events); } catch (_) { return; }
    box.querySelector('.today-date').textContent = now.getDate() + ' ' + AY[now.getMonth()];
    const list = box.querySelector('.today-list'), todays = ev.filter(x => x.md === md);
    const li = x => `<li><b>${esc(x.yt)}</b> ${esc(x.t)} <a href="${esc(x.w)}" rel="nofollow">Oku</a></li>`;
    if (todays.length) { list.innerHTML = todays.map(li).join(''); box.querySelector('.next').textContent = ''; return; }
    const up = ev.filter(x => x.md > md).concat(ev.filter(x => x.md <= md));
    const nx = up[0]; if (!nx) return;
    const [m, d] = nx.md.split('-').map(Number);
    list.innerHTML = `<li class="none">Bugün için kayıtlı olay yok. Yaklaşan:</li>` + up.filter(x => x.md === nx.md).map(li).join('');
    box.querySelector('.next').textContent = d + ' ' + AY[m - 1] + ' tarihinde.';
  });
  document.querySelectorAll('.month').forEach(mo => {
    if (mo.dataset.m === md.slice(0, 2)) mo.open = true;
    mo.querySelectorAll('li[data-md]').forEach(l => { if (l.dataset.md === md) l.classList.add('is-today'); });
  });
})();
// Haftanın testi: paylaşılabilir puan kartı (1080x1920, Instagram hikâyesi boyutu)
(function () {
  const quiz = document.querySelector('.weeklyquiz'); if (!quiz) return;
  const total = quiz.querySelectorAll('.q').length; let shown = false;
  new MutationObserver(() => {
    const s = quiz.querySelector('.score'); if (shown || s.hidden) return; shown = true;
    const right = quiz.querySelectorAll('.q').length - quiz.querySelectorAll('.opts button.no').length;
    draw(right);
  }).observe(quiz, { subtree: true, attributes: true, attributeFilter: ['hidden'] });
  function draw(right) {
    const c = document.getElementById('card'), g = c.getContext('2d'), logo = new Image();
    logo.onload = logo.onerror = () => {
      const bg = g.createRadialGradient(540, 600, 100, 540, 900, 1200); bg.addColorStop(0, '#1d3a39'); bg.addColorStop(1, '#0b1718');
      g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
      g.strokeStyle = 'rgba(143,179,176,.12)'; g.lineWidth = 2;
      for (let x = 0; x <= 1080; x += 60) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 1920); g.stroke(); }
      for (let y = 0; y <= 1920; y += 60) { g.beginPath(); g.moveTo(0, y); g.lineTo(1080, y); g.stroke(); }
      if (logo.naturalWidth) { const w = 640, h = w * logo.naturalHeight / logo.naturalWidth; g.drawImage(logo, 540 - w / 2, 260, w, h); }
      g.textAlign = 'center'; g.fillStyle = '#f3e6c8'; g.font = '800 72px system-ui, sans-serif'; g.fillText('DÜNYA TUTANAĞI', 540, 760);
      g.fillStyle = '#e8622c'; g.font = '800 44px system-ui, sans-serif'; g.fillText('HAFTANIN TESTİ', 540, 850);
      g.fillStyle = '#f6c14e'; g.font = '900 300px system-ui, sans-serif'; g.fillText(right + '/' + total, 540, 1200);
      g.fillStyle = '#f3e6c8'; g.font = '700 60px system-ui, sans-serif';
      const msg = right === total ? 'Tam puan! Gerçek bir tarihçi.' : right >= total * .7 ? 'Çok iyi! Az kalsın tam puan.' : 'Fena değil. Rövanş ister misin?';
      g.fillText(msg, 540, 1340);
      g.fillStyle = '#8fb3b0'; g.font = '600 48px system-ui, sans-serif'; g.fillText('Sen kaç yaparsın?', 540, 1560);
      g.fillStyle = '#f6c14e'; g.font = '800 52px system-ui, sans-serif'; g.fillText('dunyatutanagi.github.io', 540, 1640);
      g.fillStyle = '#f3e6c8'; g.font = '700 46px system-ui, sans-serif'; g.fillText('@dunyatutanagi', 540, 1720);
      const url = c.toDataURL('image/png'); document.getElementById('dlBtn').href = url;
      quiz.querySelector('.share').hidden = false;
      document.getElementById('shareBtn').onclick = async () => {
        try {
          const blob = await (await fetch(url)).blob(), file = new File([blob], 'dunyatutanagi-puan.png', { type: 'image/png' });
          if (navigator.canShare && navigator.canShare({ files: [file] })) await navigator.share({ files: [file], text: 'Haftanın testinde ' + right + '/' + total + ' yaptım! dunyatutanagi.github.io' });
          else document.getElementById('dlBtn').click();
        } catch (_) {}
      };
    };
    logo.src = 'logo.png';
  }
})();
