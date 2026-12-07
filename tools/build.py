#!/usr/bin/env python3
"""Dünya Tutanağı sitesini data/konular/*.json kayıtlarından üretir.

Sadece Python standart kütüphanesi kullanır. Çalıştırma: python tools/build.py
Üretilenler: index.html, konu/<id>.html, harita.html, zaman.html, sitemap.xml, robots.txt
gizlilik.html'e dokunulmaz.
"""
import html
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "konular"
OUT_KONU = ROOT / "konu"
SITE = "https://dunyatutanagi.github.io"
INSTAGRAM = "https://www.instagram.com/dunyatutanagi/"
YOUTUBE = ""  # kanal linki belli olunca eklenecek

e = html.escape


def year_text(y):
    if y is None or y == "":
        return ""
    y = int(y)
    return f"MÖ {-y}" if y < 0 else str(y)


def load():
    items = []
    for p in sorted(DATA.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        d.setdefault("id", p.stem)
        items.append(d)
    items.sort(key=lambda d: d.get("date", ""), reverse=True)
    return items


def page(title, body, desc="", depth=0, extra_head=""):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/logo.png">
<meta name="theme-color" content="#0f1e1f">
<link rel="manifest" href="{up}manifest.webmanifest">
<link rel="icon" href="{up}logo.png">
<link rel="apple-touch-icon" href="{up}assets/icon-192.png">
<link rel="stylesheet" href="{up}assets/site.css">
{extra_head}
</head>
<body>
<div class="bg-grid" aria-hidden="true"></div><div class="progress" aria-hidden="true"></div>
<header class="top"><a class="brand" href="{up}index.html"><img src="{up}logo.png" alt="">DÜNYA TUTANAĞI</a>
<nav><a href="{up}index.html">Konular</a><a href="{up}harita.html">Harita</a><a href="{up}zaman.html">Zaman çizelgesi</a></nav></header>
{body}
<footer><a href="{up}gizlilik.html">Gizlilik Politikası / Privacy Policy</a> · <a href="{INSTAGRAM}">Instagram</a> · © Dünya Tutanağı</footer>
</body>
</html>
"""


def follow_card(up=""):
    yt = f'<a class="btn ghost" href="{YOUTUBE}">YouTube</a>' if YOUTUBE else ""
    return f"""<section class="follow reveal"><img src="{up}logo.png" alt="">
<div><b>Her hafta içi yeni bir konu</b><p>Kısa videolar için takip et.</p>
<a class="btn" href="{INSTAGRAM}">Instagram'da takip et</a>{yt}</div></section>"""


def card(d, up=""):
    img = (d.get("images") or [{}])[0].get("src")
    pic = f'<img src="{up}{e(img)}" alt="" loading="lazy">' if img else f'<div class="ph"><img src="{up}logo.png" alt=""></div>'
    meta = " · ".join(x for x in [d.get("series", ""), year_text(d.get("year"))] if x)
    return f"""<a class="card reveal" href="{up}konu/{e(d['id'])}.html" data-cat="{e(d.get('category', ''))}" data-q="{e((d.get('title', '') + ' ' + d.get('topic', '') + ' ' + d.get('summary', '') + ' ' + d.get('place', '')).lower())}">
{pic}<div class="cb"><span class="meta">{e(meta)}</span><h3>{e(d.get('title', ''))}</h3><p>{e(d.get('summary', ''))}</p></div></a>"""


SERIES = ["Nasıl çalışır?", "X mi, Y mi?", "Bir taktik, bir dakika", "Tarihte bugün", "Az bilinen olay", "Rakamlarla"]
MARQ = "".join(f"<span>{e(x)}</span><i>✦</i>" for x in SERIES)


def build_index(items):
    cats = sorted({d.get("category", "") for d in items if d.get("category")})
    chips = '<button class="chip on" data-cat="">Tümü</button>' + "".join(
        f'<button class="chip" data-cat="{e(c)}">{e(c)}</button>' for c in cats)
    cards = "\n".join(card(d) for d in items)
    body = f"""<main>
<section class="hero"><div class="eye"><span class="ring"></span><span class="ring r2"></span><img src="logo.png" alt="Dünya Tutanağı logosu: altın çerçeveli göz"><span class="beam"></span></div>
<h1 class="up d1"><span class="stamp">DÜNYA TUTANAĞI</span></h1><p class="sub up d2"><span id="typer" data-text="Askeri tarih, bir dakikada.">Askeri tarih, bir dakikada.</span><span class="caret"></span></p>
<p class="up d3">Savaşlar, silahlar, taktikler ve tarihin dönüm noktaları; herkesin anlayacağı sade bir dille. Her konunun kısa videosu, okuması 3 dakikalık yazısı, kaynakları ve küçük bir testi burada.</p>
<div class="up d4"><a class="btn" href="{INSTAGRAM}">Instagram'da takip et</a><a class="btn ghost" href="harita.html">Haritayı aç</a></div>
<div class="stats up d4"><div><b data-count="{len(items)}">0</b><span>konu</span></div><div><b data-count="{sum(1 for d in items if d.get('lat') is not None)}">0</b><span>harita noktası</span></div><div><b data-count="{sum(len(d.get('quiz', [])) for d in items)}">0</b><span>test sorusu</span></div></div></section>
<div class="marquee" aria-hidden="true"><div>{MARQ}{MARQ}</div></div>
<section class="lib"><input id="q" type="search" placeholder="Ara: Cannae, denizaltı, Çanakkale..." aria-label="Konu ara">
<div class="chips">{chips}</div>
<div class="grid" id="grid">{cards}</div>
<p class="empty" id="empty" hidden>Bu aramaya uyan konu yok. Yeni konular her hafta içi ekleniyor.</p>
<p class="count">{len(items)} konu · yenileri her hafta içi ekleniyor</p></section>
</main>
<script src="assets/site.js"></script>"""
    return page("Dünya Tutanağı: askeri tarih kısa videoları", body,
                "Dünya Tutanağı: savaşlar, silahlar ve taktikler hakkında herkesin anlayacağı dilde kısa askeri tarih videoları ve yazıları.")


def build_konu(d):
    up = "../"
    video = ""
    if d.get("youtube_id"):
        video = f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{e(d["youtube_id"])}" title="{e(d.get("title", ""))}" allowfullscreen loading="lazy"></iframe></div>'
    elif d.get("instagram_url"):
        video = f'<p><a class="btn" href="{e(d["instagram_url"])}">Videoyu Instagram\'da izle</a></p>'
    imgs = "".join(f'<figure><img src="{up}{e(i["src"])}" alt="{e(i.get("alt", ""))}" loading="lazy">'
                   f'{"<figcaption>" + e(i["caption"]) + "</figcaption>" if i.get("caption") else ""}</figure>'
                   for i in d.get("images", []))
    art = "".join(f"<p class=\"reveal\">{e(p)}</p>" for p in d.get("article", []))
    facts = "".join(f"<li>{e(f)}</li>" for f in d.get("key_facts", []))
    facts = f'<aside class="facts reveal"><b>Kısaca</b><ul>{facts}</ul></aside>' if facts else ""
    src = "".join(f'<li><a href="{e(s["url"])}" rel="nofollow">{e(s.get("title", s["url"]))}</a></li>' for s in d.get("sources", []))
    quiz = ""
    if d.get("quiz"):
        qs = ""
        for n, q in enumerate(d["quiz"]):
            opts = "".join(f'<button data-i="{i}">{e(o)}</button>' for i, o in enumerate(q["options"]))
            qs += f'<div class="q" data-answer="{int(q["answer"])}"><p><b>{n + 1}.</b> {e(q["q"])}</p><div class="opts">{opts}</div><p class="ex" hidden>{e(q.get("explain", ""))}</p></div>'
        quiz = f'<section class="quiz reveal"><h2>Kendini dene</h2>{qs}<p class="score" hidden></p></section>'
    meta = " · ".join(x for x in [d.get("series", ""), d.get("category", ""), d.get("place", ""), year_text(d.get("year"))] if x)
    body = f"""<main class="article">
<p class="meta up d1">{e(meta)}</p>
<h1 class="up d2">{e(d.get('title', ''))}</h1>
<p class="lead up d3">{e(d.get('summary', ''))}</p>
{video}{facts}{art}{imgs}{quiz}
<section class="sources"><h2>Kaynaklar</h2><ul>{src}</ul></section>
{follow_card(up)}
<p><a href="{up}index.html">← Tüm konular</a></p>
</main>
<script src="{up}assets/site.js"></script>"""
    return page(f"{d.get('title', '')} | Dünya Tutanağı", body, d.get("summary", ""), depth=1)


def build_map(items):
    pts = [{"id": d["id"], "t": d.get("title", ""), "p": d.get("place", ""), "y": year_text(d.get("year")),
            "lat": d["lat"], "lon": d["lon"]} for d in items if d.get("lat") is not None and d.get("lon") is not None]
    head = ('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">'
            '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>')
    body = f"""<main class="wide"><h1>Harita</h1><p>Konuların geçtiği yerler. Bir noktaya dokun, konuyu aç. ({len(pts)} yer)</p>
<div id="map"></div></main>
<script>
const pts = {json.dumps(pts, ensure_ascii=False)};
const m = L.map('map').setView([38, 30], 3);
L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{maxZoom: 18, attribution: '&copy; OpenStreetMap'}}).addTo(m);
const esc = s => String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
pts.forEach(p => L.marker([p.lat, p.lon]).addTo(m).bindPopup(`<b>${{esc(p.t)}}</b><br>${{esc(p.p)}} ${{esc(p.y)}}<br><a href="konu/${{esc(p.id)}}.html">Konuyu aç</a>`));
</script>"""
    return page("Harita | Dünya Tutanağı", body, "Askeri tarih olaylarının haritası.", extra_head=head)


def build_timeline(items):
    dated = sorted([d for d in items if d.get("year") not in (None, "")], key=lambda d: int(d["year"]))
    rows = "".join(f"""<li class="reveal"><span class="yr">{e(year_text(d['year']))}</span><a href="konu/{e(d['id'])}.html"><b>{e(d.get('title', ''))}</b></a>
<small>{e(d.get('year_label', '') or d.get('place', ''))}</small></li>""" for d in dated)
    body = f"""<main><h1>Zaman çizelgesi</h1><p>Konular, eskiden yeniye.</p><ol class="tl">{rows}</ol></main>"""
    return page("Zaman çizelgesi | Dünya Tutanağı", body, "Askeri tarih olayları, eskiden yeniye.")


def build_misc(items):
    urls = ["", "harita.html", "zaman.html", "gizlilik.html"] + [f"konu/{d['id']}.html" for d in items]
    sm = "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n',
        encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


def main():
    items = load()
    if OUT_KONU.exists():
        shutil.rmtree(OUT_KONU)
    OUT_KONU.mkdir()
    for d in items:
        (OUT_KONU / f"{d['id']}.html").write_text(build_konu(d), encoding="utf-8")
    (ROOT / "index.html").write_text(build_index(items), encoding="utf-8")
    (ROOT / "harita.html").write_text(build_map(items), encoding="utf-8")
    (ROOT / "zaman.html").write_text(build_timeline(items), encoding="utf-8")
    build_misc(items)
    print(f"{len(items)} konu üretildi")


if __name__ == "__main__":
    main()
