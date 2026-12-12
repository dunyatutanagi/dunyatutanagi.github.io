// Dünya Tutanağı: çevrimdışı açılış ve hızlı yükleme. Sayfalar: önce ağ (güncel kalsın), yoksa önbellek.
// Görseller/stiller: önce önbellek. Videolar önbelleğe alınmaz (büyük).
const V = 'dt-v12';
const SHELL = ['/', '/index.html', '/logo.png', '/assets/icon-192.png',
  '/kaydettiklerim.html', '/tarihte-bugun.html', '/haftanin-testi.html'];
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/video/')) return;
  const html = e.request.mode === 'navigate' || u.pathname.endsWith('.html') || u.pathname.endsWith('/');
  if (html) {
    e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(V).then(x => x.put(e.request, c)); return r; })
      .catch(() => caches.match(e.request).then(r => r || caches.match('/index.html'))));
  } else if (/\.(css|js)$/.test(u.pathname)) {
    // stil ve kod: önce ağ (tasarım hep güncel), yoksa önbellek
    e.respondWith(fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(e.request, c)); } return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true })));
  } else {
    e.respondWith(caches.match(e.request).then(r => r || fetch(e.request).then(n => {
      if (n.ok) { const c = n.clone(); caches.open(V).then(x => x.put(e.request, c)); } return n; })));
  }
});
