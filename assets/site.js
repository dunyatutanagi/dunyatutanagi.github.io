// Arama, kategori ve Türk tarihi filtresi (ana sayfa)
(function () {
  const q = document.getElementById('q'); if (!q) return;
  let cat = '', turk = false;
  const tr = s => s.toLocaleLowerCase('tr');
  function apply() {
    const t = tr(q.value.trim()); let total = 0;
    document.querySelectorAll('.catsec').forEach(sec => {
      let n = 0;
      sec.querySelectorAll('.card').forEach(c => {
        const show = (!cat || c.dataset.cat === cat) && (!turk || c.dataset.turk === '1') && (!t || c.dataset.q.includes(t));
        c.hidden = !show; if (show) n++;
      });
      sec.hidden = n === 0; total += n;
    });
    document.getElementById('empty').hidden = total > 0;
  }
  q.addEventListener('input', apply);
  document.querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => {
    if (b.dataset.turk) { turk = !turk; b.classList.toggle('on', turk); }
    else { document.querySelectorAll('.chip:not(.turk)').forEach(x => x.classList.remove('on')); b.classList.add('on'); cat = b.dataset.cat; }
    apply();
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

// Tarihte bugün: günün tarihine göre olay; birden fazla olay varsa döner
(function () {
  const AY = ['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'];
  const GUN = ['Pazar','Pazartesi','Salı','Çarşamba','Perşembe','Cuma','Cumartesi'];
  const pad = n => String(n).padStart(2, '0');
  const now = new Date();
  document.querySelectorAll('.todaystr').forEach(x => x.textContent = now.getDate() + ' ' + AY[now.getMonth()] + ' ' + now.getFullYear() + ', ' + GUN[now.getDay()]);
  const box = document.querySelector('.tday'); if (!box) return;
  let D; try { D = JSON.parse(box.dataset.tb); } catch (_) { return; }
  const ev = D.ev, up = D.up || '', cache = {};
  const $ = s => box.querySelector(s);
  const img = $('.tday-img img');
  async function wiki() { return {}; }  // dış kaynak yok: metin bizim
  let day = new Date(now), list = [], idx = 0, timer = null;
  function eventsFor(d) {
    const md = pad(d.getMonth() + 1) + '-' + pad(d.getDate());
    const exact = ev.filter(x => x.md === md);
    if (exact.length) return { list: exact, exact: true };
    const next = ev.find(x => x.md > md) || ev[0];
    return { list: ev.filter(x => x.md === next.md), exact: false };
  }
  async function show(i) {
    idx = i; const x = list[i]; if (!x) return;
    box.classList.add('swap');
    const [m, d] = x.md.split('-').map(Number);
    const isToday = day.toDateString() === now.toDateString();
    $('.tday-label').textContent = x._exact ? (isToday ? 'Tarihte bugün' : 'Tarihte') : 'Yaklaşan';
    $('.tday-date').textContent = d + ' ' + AY[m - 1];
    const lf = box.querySelector('.leaf'); if (lf) { lf.querySelector('.lm').textContent = AY[m - 1]; lf.querySelector('.ld').textContent = d; lf.style.animation = 'none'; void lf.offsetWidth; lf.style.animation = ''; }
    $('.tday-year').textContent = x.yt;
    const ag = $('.tday-ago'); if (ag) { const n = new Date().getFullYear() - x.y - (x.y < 0 ? 1 : 0); ag.textContent = n > 0 ? n + ' yıl önce' : ''; }
    $('.tday-text').textContent = x.t;
    $('.tday-ext').textContent = '';
    const k = x.k && D.konu[x.k];
    const more = $('.tday-more');
    if (k) { more.href = up + 'konu/' + x.k + '.html'; more.textContent = 'Videoyu izle'; more.hidden = false; }
    else { more.hidden = true; more.removeAttribute('href'); }
    $('.tday-dots').innerHTML = list.length > 1 ? list.map((_, j) => `<button class="${j === i ? 'on' : ''}" data-i="${j}" aria-label="Olay ${j + 1}"></button>`).join('') : '';
    $('.tday-dots').querySelectorAll('button').forEach(b => b.onclick = () => { show(+b.dataset.i); loop(); });
    setTimeout(() => box.classList.remove('swap'), 350);
    let src = k && k.img ? up + k.img : '';
    const w = await wiki(x.q);
    if (list[idx] !== x) return;
    $('.tday-ext').textContent = (k && k.s) || w.ext || '';
    if (!k && w.url) more.href = w.url;
    src = src || w.img || '';
    if (src) { img.onload = () => { img.hidden = false; box.classList.add('has-img'); }; img.src = src; }
    else { img.hidden = true; box.classList.remove('has-img'); }
  }
  function loop() { clearInterval(timer); if (list.length > 1) timer = setInterval(() => show((idx + 1) % list.length), 9000); }
  function load(d) {
    day = d; const r = eventsFor(d); list = r.list.map(x => Object.assign({}, x, { _exact: r.exact }));
    show(0); loop();
  }
  window.dtTarih = md => { const [m, d] = md.split('-').map(Number); load(new Date(now.getFullYear(), m - 1, d)); box.scrollIntoView({ behavior: 'smooth', block: 'center' }); };
  const nav = box.querySelector('.daynav');
  if (nav) {
    nav.querySelector('.prev').onclick = () => { const d = new Date(day); d.setDate(d.getDate() - 1); load(d); };
    nav.querySelector('.next').onclick = () => { const d = new Date(day); d.setDate(d.getDate() + 1); load(d); };
    nav.querySelector('.go-today').onclick = () => load(new Date(now));
  }
  load(new Date(now));
  document.querySelectorAll('.month').forEach(mo => {
    const md = pad(now.getMonth() + 1) + '-' + pad(now.getDate());
    if (mo.dataset.m === md.slice(0, 2)) mo.open = true;
    mo.querySelectorAll('li[data-md]').forEach(l => { if (l.dataset.md === md) l.classList.add('is-today'); });
    mo.querySelectorAll('button.d').forEach(b => b.onclick = () => window.dtTarih(b.dataset.md));
  });
})();
// Fon müziği: Web Audio ile çalınan sakin, melodik bir parça (Re minör, piyano/arp + yumuşak yaylı zemin + bas, yankı). Dosya yok, telif yok. Varsayılan kapalı.
(function () {
  const btn = document.createElement('button');
  btn.className = 'music'; btn.setAttribute('aria-label', 'Müziği aç/kapat');
  btn.innerHTML = '<svg class="note" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg><span class="bars"><i></i><i></i><i></i><i></i></span>';
  document.body.appendChild(btn);
  let vol = .6; try { const v = parseFloat(localStorage.getItem('dt-vol')); if (!isNaN(v)) vol = v; } catch (_) {}
  const panel = document.createElement('div'); panel.className = 'mvol'; panel.hidden = true;
  panel.innerHTML = '<span class="mvol-i" aria-hidden="true">🔉</span><input type="range" min="0" max="100" aria-label="Müzik sesi"><span class="mvol-v"></span>';
  document.body.appendChild(panel);
  const rng = panel.querySelector('input'), vv = panel.querySelector('.mvol-v');
  const paint = () => { rng.value = Math.round(vol * 100); vv.textContent = rng.value; rng.style.setProperty('--p', rng.value + '%'); panel.querySelector('.mvol-i').textContent = vol === 0 ? '🔇' : vol < .5 ? '🔉' : '🔊'; };
  paint();
  rng.addEventListener('input', () => { vol = rng.value / 100; paint(); try { localStorage.setItem('dt-vol', vol); } catch (_) {} if (master) master.gain.setTargetAtTime(1.2 * vol, ctx.currentTime, .05); });
  let ctx = null, master = null, on = false, timer = null, next = 0, step = 0;
  const hz = m => 440 * Math.pow(2, (m - 69) / 12);
  // Dm - Bb - F - C ; Dm - Gm - Bb - A
  const PROG = [[50, [62, 65, 69]], [46, [62, 65, 70]], [41, [60, 65, 69]], [48, [60, 64, 67]],
                [50, [62, 65, 69]], [43, [62, 67, 70]], [46, [62, 65, 70]], [45, [61, 64, 69]]];
  const ARP = [0, 1, 2, 1, 2, 1, 0, 1];
  const MEL = [[74, 77, 76, 74], [74, 72, 70, 69], [72, 69, 67, 65], [67, 69, 72, 71],
               [74, 76, 77, 81], [79, 77, 74, 70], [74, 72, 70, 72], [73, 73, 76, 76]];
  const BEAT = 60 / 66 / 2; // sekizlik süre
  function reverb() {
    const len = ctx.sampleRate * 2.8, ir = ctx.createBuffer(2, len, ctx.sampleRate);
    for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3); }
    const cv = ctx.createConvolver(); cv.buffer = ir; return cv;
  }
  function pluck(m, t, vol, dur) {
    const o = ctx.createOscillator(), o2 = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter();
    o.type = 'triangle'; o2.type = 'sine'; o.frequency.value = hz(m); o2.frequency.value = hz(m) * 2;
    f.type = 'lowpass'; f.frequency.setValueAtTime(3200, t); f.frequency.exponentialRampToValueAtTime(700, t + dur);
    const g2 = ctx.createGain(); g2.gain.value = .25;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .008); g.gain.exponentialRampToValueAtTime(.0005, t + dur);
    o.connect(f); o2.connect(g2); g2.connect(f); f.connect(g); g.connect(master.bus);
    o.start(t); o2.start(t); o.stop(t + dur + .05); o2.stop(t + dur + .05);
  }
  function pad(notes, t, len) {
    notes.forEach(m => [-6, 6].forEach(dt => {
      const o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter();
      o.type = 'sawtooth'; o.frequency.value = hz(m - 12); o.detune.value = dt;
      f.type = 'lowpass'; f.frequency.value = 650;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.018, t + 1.2); g.gain.setValueAtTime(.018, t + len - .6); g.gain.linearRampToValueAtTime(0, t + len + .4);
      o.connect(f); f.connect(g); g.connect(master.bus); o.start(t); o.stop(t + len + .5);
    }));
  }
  function bass(m, t, len) {
    const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'sine'; o.frequency.value = hz(m - 12);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.16, t + .05); g.gain.exponentialRampToValueAtTime(.001, t + len);
    o.connect(g); g.connect(master.dry); o.start(t); o.stop(t + len + .05);
  }
  function schedule() {
    while (next < ctx.currentTime + .4) {
      const bar = Math.floor(step / 8) % PROG.length, i = step % 8, [root, ch] = PROG[bar], t = next;
      if (i === 0) { bass(root, t, BEAT * 8); pad(ch, t, BEAT * 8); }
      pluck(ch[ARP[i]] - (i % 4 === 0 ? 12 : 0), t, .07, 1.4);
      const cycle = Math.floor(step / 64);
      if (cycle % 2 === 1 && i % 2 === 0) pluck(MEL[bar][i / 2], t + .01, .085, 2.2);
      next += BEAT; step++;
    }
  }
  function start() {
    ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
    if (ctx.state === 'suspended') ctx.resume();
    master = ctx.createGain(); master.gain.value = 0;
    const comp = ctx.createDynamicsCompressor(); master.connect(comp); comp.connect(ctx.destination);
    master.bus = ctx.createGain(); master.dry = ctx.createGain();
    const rv = reverb(), wet = ctx.createGain(); wet.gain.value = .45;
    master.bus.connect(master); master.bus.connect(rv); rv.connect(wet); wet.connect(master); master.dry.connect(master);
    next = ctx.currentTime + .1; step = 0; schedule(); timer = setInterval(schedule, 100);
    master.gain.linearRampToValueAtTime(1.2 * vol, ctx.currentTime + 2);
  }
  function stop() {
    clearInterval(timer); if (!master) return;
    const m = master, t = ctx.currentTime; m.gain.cancelScheduledValues(t); m.gain.setValueAtTime(m.gain.value, t); m.gain.linearRampToValueAtTime(0, t + .8);
    setTimeout(() => m.disconnect(), 1000); master = null;
  }
  function set(v) { on = v; btn.classList.toggle('on', on); panel.hidden = !on; try { localStorage.setItem('dt-muzik2', on ? '1' : '0'); } catch (_) {} on ? start() : stop(); }
  btn.onclick = () => set(!on);
  // Sadece kullanıcı daha önce açtıysa, sayfadaki ilk dokunuşta devam et
  let want = false; try { want = localStorage.getItem('dt-muzik2') === '1'; } catch (_) {}
  if (want) { btn.classList.add('on'); const go = e => { if (e.target.closest && e.target.closest('.music')) return; if (!on) set(true); removeEventListener('pointerdown', go); removeEventListener('keydown', go); }; addEventListener('pointerdown', go); addEventListener('keydown', go); }
})();
// Uygulama: service worker, alt menü, kaydet, yükleme önerisi
(function () {
  const up = document.body.dataset.up || '';
  if ('serviceWorker' in navigator) navigator.serviceWorker.register(up + 'sw.js').catch(() => {});
  // alt menüde bulunduğun sayfa
  const here = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.tabbar a').forEach(a => { if (a.getAttribute('href').endsWith(here)) a.classList.add('on'); });
  // kaydet
  const KEY = 'dt-saved';
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (_) { return []; } };
  const store = l => { try { localStorage.setItem(KEY, JSON.stringify(l)); } catch (_) {} };
  const btn = document.querySelector('.savebtn');
  if (btn) {
    const id = btn.dataset.id;
    const paint = () => { const on = load().some(x => x.id === id); btn.classList.toggle('on', on); btn.querySelector('span').textContent = on ? 'Kaydedildi' : 'Kaydet'; };
    btn.addEventListener('click', () => {
      let l = load();
      if (l.some(x => x.id === id)) l = l.filter(x => x.id !== id);
      else l.unshift({ id, t: btn.dataset.title, img: btn.dataset.img, cat: btn.dataset.cat });
      store(l); paint();
    });
    paint();
  }
  const grid = document.querySelector('.saved-grid');
  if (grid) {
    const esc = s => String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const l = load();
    document.querySelector('.saved-empty').hidden = l.length > 0;
    grid.innerHTML = l.map(x => `<a class="card" href="${up}konu/${esc(x.id)}.html"><div class="thumb">${x.img ? `<img src="${up}${esc(x.img)}" alt="" loading="lazy">` : ''}</div><div class="cb"><span class="meta">${esc(x.cat)}</span><h3>${esc(x.t)}</h3></div></a>`).join('');
  }
  // yükleme önerisi: Android'de tarayıcı istemi, iPhone'da kısa tarif; kapatılırsa 14 gün sormaz
  const box = document.querySelector('.install');
  const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  let later = 0; try { later = +localStorage.getItem('dt-install-x') || 0; } catch (_) {}
  if (!box || standalone || Date.now() - later < 14 * 864e5) return;
  const close = () => { box.hidden = true; try { localStorage.setItem('dt-install-x', Date.now()); } catch (_) {} };
  box.querySelector('.install-x').onclick = close;
  let ev = null;
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); ev = e; setTimeout(() => box.hidden = false, 4000); });
  box.querySelector('.install-go').onclick = async () => {
    if (ev) { ev.prompt(); await ev.userChoice; ev = null; box.hidden = true; }
    else close();
  };
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) && !/crios|fxios/i.test(navigator.userAgent);
  if (ios) {
    box.querySelector('.install-txt').textContent = 'Paylaş düğmesine (□↑) dokun, sonra "Ana Ekrana Ekle".';
    box.querySelector('.install-go').textContent = 'Tamam';
    setTimeout(() => box.hidden = false, 4000);
  }
})();
(function () {
  const KEY = 'dt-read';
  let read = []; try { read = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (_) {}
  const save = btn => btn && btn.dataset.id;
  const sb = document.querySelector('.savebtn');
  // Konu sayfası: okundu olarak işaretle
  if (save(sb) && !read.includes(sb.dataset.id)) { read.push(sb.dataset.id); try { localStorage.setItem(KEY, JSON.stringify(read)); } catch (_) {} }
  document.querySelectorAll('a.card[data-id]').forEach(c => {
    if (read.includes(c.dataset.id) && !c.querySelector('.okundu')) { const s = document.createElement('span'); s.className = 'okundu'; s.textContent = '✓ Okundu'; c.appendChild(s); }
  });
  const cards = [...new Set([...document.querySelectorAll('#konular a.card[data-id]')].map(c => c.dataset.id))];
  const rp = document.querySelector('.readprog');
  if (rp && cards.length) { const n = cards.filter(i => read.includes(i)).length; if (n) { rp.textContent = cards.length + ' konunun ' + n + ' tanesini okudun.'; rp.hidden = false; } }
  const rb = document.getElementById('rastgele');
  if (rb) rb.addEventListener('click', () => {
    const pool = cards.filter(i => !read.includes(i)); const list = pool.length ? pool : cards;
    if (list.length) location.href = 'konu/' + list[Math.floor(Math.random() * list.length)] + '.html';
  });
  const sh = document.querySelector('.sharebtn');
  if (sh) sh.addEventListener('click', async () => {
    const url = location.href.split('#')[0], title = sh.dataset.title;
    try {
      if (navigator.share) await navigator.share({ title, text: title + ' | Dünya Tutanağı', url });
      else { await navigator.clipboard.writeText(url); sh.querySelector('span').textContent = 'Bağlantı kopyalandı'; setTimeout(() => sh.querySelector('span').textContent = 'Paylaş', 2000); }
    } catch (_) {}
  });
})();
(function () {
  const pool = document.getElementById('pool'); if (!pool) return;
  let read = []; try { read = JSON.parse(localStorage.getItem('dt-read') || '[]'); } catch (_) {}
  const cards = [...pool.content.querySelectorAll('a.card')];
  cards.forEach(c => c.classList.remove('reveal'));
  const rd = cards.filter(c => read.includes(c.dataset.id));
  if (rd.length) {
    const sec = document.querySelector('.readsec'); sec.hidden = false;
    sec.querySelector('small').textContent = rd.length + ' / ' + cards.length;
    rd.forEach(c => sec.querySelector('.grid').appendChild(c.cloneNode(true)));
  }
  const left = cards.filter(c => !read.includes(c.dataset.id)).slice(0, 3);
  const saved = (() => { try { return JSON.parse(localStorage.getItem('dt-saved') || '[]'); } catch (_) { return []; } })();
  if (!saved.length && left.length) {
    const sec = document.querySelector('.startsec'); sec.hidden = false;
    left.forEach(c => sec.querySelector('.grid').appendChild(c.cloneNode(true)));
  }
})();
document.addEventListener('keydown', ev => {
  const q = document.getElementById('q');
  if (ev.key === '/' && q && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { ev.preventDefault(); q.focus(); q.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
});
(function () {
  const now = new Date(), seed = Math.floor((now - new Date(now.getFullYear(), 0, 0)) / 864e5) + now.getFullYear() * 400;
  const gq = document.querySelector('.gq');
  if (gq) {
    const pool = JSON.parse(gq.dataset.pool || '[]');
    if (pool.length) {
      const q = pool[seed % pool.length], key = 'dt-gq-' + now.toISOString().slice(0, 10);
      gq.querySelector('.gq-q').textContent = q.q;
      const box = gq.querySelector('.gq-o'), ex = gq.querySelector('.gq-x');
      const reveal = pick => {
        box.querySelectorAll('button').forEach((b, i) => { b.disabled = true; if (i === q.a) b.classList.add('ok'); else if (i === pick) b.classList.add('no'); });
        ex.innerHTML = ''; const s = document.createElement('span'); s.textContent = (pick === q.a ? 'Doğru! ' : 'Yanlış. ') + q.x + ' ';
        const a = document.createElement('a'); a.href = 'konu/' + q.id + '.html'; a.textContent = q.t + ' →'; ex.append(s, a); ex.hidden = false;
      };
      q.o.forEach((o, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = o; b.onclick = () => { try { localStorage.setItem(key, i); } catch (_) {} reveal(i); }; box.appendChild(b); });
      const prev = localStorage.getItem(key); if (prev !== null) reveal(+prev);
    }
  }
  const bm = document.querySelector('.bm');
  if (bm) {
    const facts = JSON.parse(bm.dataset.facts || '[]');
    // günün sırası: her gün farklı karışık bir dizi; "Başka bir bilgi" bu dizide ilerler, aynı bilgi tekrar etmez
    let r = seed; const rnd = () => (r = (r * 9301 + 49297) % 233280) / 233280;
    const order = facts.map((_, k) => k); for (let k = order.length - 1; k > 0; k--) { const j = Math.floor(rnd() * (k + 1)); [order[k], order[j]] = [order[j], order[k]]; }
    let i = 0;
    const show = () => { const f = facts[order[i % order.length]]; const el = bm.querySelector('.bm-f'); el.style.opacity = 0;
      setTimeout(() => { el.textContent = f.f; const l = bm.querySelector('.bm-l'); if (f.id) { l.textContent = f.t + ' →'; l.href = 'konu/' + f.id + '.html'; l.hidden = false; } else l.hidden = true; el.style.opacity = 1; }, 200); };
    if (facts.length) { show(); bm.querySelector('.bm-n').onclick = () => { i++; show(); }; }
  }
})();
document.querySelectorAll('.tile[data-go]').forEach(t => t.addEventListener('click', () => {
  const chip = [...document.querySelectorAll('.chip')].find(c => c.dataset.cat === t.dataset.go);
  if (chip) chip.click();
  const k = document.getElementById('konular'); if (k) k.scrollIntoView({ behavior: 'smooth' });
}));

(function () {
  const el = document.querySelector('.minimap'); if (!el) return;
  const up = el.dataset.up || '';
  const load = (src, css) => new Promise(r => { const t = document.createElement(css ? 'link' : 'script'); if (css) { t.rel = 'stylesheet'; t.href = src; } else t.src = src; t.onload = r; document.head.appendChild(t); });
  const go = async () => {
    await load(up + 'assets/leaflet/leaflet.css', true); await load(up + 'assets/leaflet/leaflet.js'); await load(up + 'assets/kara.js');
    const ll = [+el.dataset.lat, +el.dataset.lon];
    const m = L.map(el, { zoomSnap: .5, zoomControl: false, attributionControl: false, dragging: false, scrollWheelZoom: false, doubleClickZoom: false, boxZoom: false, keyboard: false, touchZoom: false }).setView(ll, 3.5);
    const g = []; for (let x = -360; x <= 360; x += 10) g.push([[-85, x], [85, x]]); for (let y = -80; y <= 80; y += 10) g.push([[y, -360], [y, 360]]);
    L.polyline(g, { color: '#2d4a48', weight: 1, opacity: .6, interactive: false }).addTo(m);
    if (window.DT_KARA) {
      L.geoJSON(DT_KARA, { interactive: false, style: { color: '#f6c14e', weight: 3.5, opacity: .12, fillOpacity: 0 } }).addTo(m);
      L.geoJSON(DT_KARA, { interactive: false, style: { color: '#c9a24a', weight: 1, opacity: .9, fillColor: '#24362c', fillOpacity: 1 } }).addTo(m);
    }
    L.marker(ll, { icon: L.divIcon({ className: 'pin big', html: '<span></span>', iconSize: [26, 26], iconAnchor: [13, 13] }) }).addTo(m);
  };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { if (es.some(x => x.isIntersecting)) { io.disconnect(); go(); } }, { rootMargin: '300px' }); io.observe(el); } else go();
})();
(function () {
  const box = document.querySelector('.bday'); const tb = document.querySelector('[data-tb]'); if (!box || !tb) return;
  const D = JSON.parse(tb.dataset.tb), AY = ['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'];
  const sd = box.querySelector('.bd-d'), sm = box.querySelector('.bd-m'), out = box.querySelector('.bd-out');
  AY.forEach((a, i) => sm.add(new Option(a, i + 1)));
  const GUN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  const fill = () => { const cur = +sd.value || 1, n = GUN[(+sm.value || 1) - 1]; sd.innerHTML = ''; for (let i = 1; i <= n; i++) sd.add(new Option(i, i)); sd.value = Math.min(cur, n); };
  sm.addEventListener('change', fill); fill();
  let saved = null; try { saved = JSON.parse(localStorage.getItem('dt-bday') || 'null'); } catch (_) {}
  if (saved) { sm.value = saved[1]; fill(); sd.value = saved[0]; }
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const run = () => {
    const d = +sd.value, m = +sm.value, md = String(m).padStart(2, '0') + '-' + String(d).padStart(2, '0');
    try { localStorage.setItem('dt-bday', JSON.stringify([d, m])); } catch (_) {}
    let hits = D.ev.filter(x => x.md === md), note = '';
    if (!hits.length) {
      const key = x => { const [a, b] = x.md.split('-').map(Number); return a * 31 + b; }, k = m * 31 + d;
      const near = D.ev.slice().sort((a, b) => Math.abs(key(a) - k) - Math.abs(key(b) - k))[0];
      hits = near ? [near] : []; if (near) { const [a, b] = near.md.split('-').map(Number); note = `Tam o gün listemizde yok, en yakını ${b} ${AY[a - 1]}:`; }
    }
    out.innerHTML = (note ? `<p class="bd-note">${esc(note)}</p>` : '') + hits.slice(0, 3).map(x =>
      `<div class="bd-ev"><b>${esc(x.yt)}</b><span>${esc(x.t)}</span>${x.k ? `<a href="konu/${esc(x.k)}.html">Videosunu izle →</a>` : ''}</div>`).join('');
    out.hidden = false;
  };
  box.querySelector('.bd-go').onclick = run; if (saved) run();
})();

// Kartlarda fareyle hafif 3B eğilme (yalnız masaüstü, hareket azaltma tercihine saygı)
if (matchMedia('(hover: hover) and (pointer: fine)').matches && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.querySelectorAll('.card, .reel .rimg, .tile').forEach(el => {
    el.addEventListener('mousemove', ev => { const r = el.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width - .5, y = (ev.clientY - r.top) / r.height - .5;
      el.style.transform = `perspective(900px) rotateY(${x * 6}deg) rotateX(${-y * 6}deg) translateY(-4px)`; });
    el.addEventListener('mouseleave', () => { el.style.transform = ''; });
  });
}
