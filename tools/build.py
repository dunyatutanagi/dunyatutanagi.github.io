#!/usr/bin/env python3
"""Dünya Tutanağı sitesini data/ altındaki kayıtlardan üretir. Sadece Python standart kütüphanesi.

Çalıştırma: python tools/build.py
Girdi:  data/konular/*.json, data/tarihte_bugun.txt, data/yakinda.json
Çıktı:  index.html, konu/<id>.html, harita.html, zaman.html, tarihte-bugun.html,
        haftanin-testi.html, sitemap.xml, robots.txt
gizlilik.html'e dokunulmaz (Google OAuth onayı bu adrese bağlı).
"""
import datetime as dt
import html
import json
import pathlib
import random
import shutil
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT_KONU = ROOT / "konu"
SITE = "https://dunyatutanagi.github.io"
INSTAGRAM = "https://www.instagram.com/dunyatutanagi/"
YOUTUBE = ""  # kanal linki belli olunca eklenecek
TZ = dt.timezone(dt.timedelta(hours=3))  # İstanbul
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
SERIES = [
    ("Nasıl çalışır?", "Silahların ve teknolojinin içini açıyoruz."),
    ("X mi, Y mi?", "İki silahı, iki fikri yan yana koyuyoruz."),
    ("Bir taktik, bir dakika", "Savaşları kazandıran hamleler."),
    ("Tarihte bugün", "Bugün yaşanmış bir savaşın hikâyesi."),
    ("Az bilinen olay", "Kitaplarda pek geçmeyen anlar."),
    ("Rakamlarla", "Bir savaşı sayılarla anlamak."),
]

e = html.escape
MARQ = "".join(f"<span>{e(s)}</span><i>✦</i>" for s, _ in SERIES)
NOW = dt.datetime.now(TZ)


def year_text(y):
    if y is None or y == "":
        return ""
    y = int(y)
    return f"MÖ {-y}" if y < 0 else str(y)


def wiki(term):
    return "https://tr.wikipedia.org/w/index.php?search=" + urllib.parse.quote(term)


def load():
    items = []
    for p in sorted((DATA / "konular").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        d.setdefault("id", p.stem)
        items.append(d)
    items.sort(key=lambda d: d.get("date", ""), reverse=True)
    return items


def load_today_events():
    ev = []
    for line in (DATA / "tarihte_bugun.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        md, y, text, term = line.split("|")
        ev.append({"md": md, "y": int(y), "yt": year_text(y), "t": text, "w": wiki(term)})
    ev.sort(key=lambda x: (x["md"], x["y"]))
    return ev


def load_soon(items):
    p = DATA / "yakinda.json"
    done = {d.get("topic", "") for d in items}
    soon = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    return [x for x in soon if x.get("topic") not in done][:6]


def page(title, body, desc="", depth=0, extra_head="", path=""):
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
<meta property="og:image" content="{SITE}/assets/icon-512.png">
<meta property="og:url" content="{SITE}/{path}">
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
<nav><a href="{up}index.html#konular">Konular</a><a href="{up}tarihte-bugun.html">Tarihte bugün</a><a href="{up}haftanin-testi.html">Test</a><a href="{up}harita.html">Harita</a><a href="{up}zaman.html">Zaman</a></nav></header>
{body}
<footer><a href="{up}gizlilik.html">Gizlilik Politikası / Privacy Policy</a> · <a href="{INSTAGRAM}">Instagram</a> · © Dünya Tutanağı</footer>
<script src="{up}assets/site.js"></script>
</body>
</html>
"""


def follow_card(up=""):
    yt = f'<a class="btn ghost" href="{YOUTUBE}">YouTube</a>' if YOUTUBE else ""
    return f"""<section class="follow reveal"><img src="{up}logo.png" alt="">
<div><b>Her hafta içi yeni bir konu</b><p>Kısa videolar için takip et, konu önerini mesajla yaz.</p>
<a class="btn" href="{INSTAGRAM}">Instagram'da takip et</a>{yt}</div></section>"""


def thumb(d, up=""):
    img = (d.get("images") or [{}])[0].get("src")
    if img:
        return f'<img src="{up}{e(img)}" alt="" loading="lazy">'
    return f'<div class="ph"><img src="{up}logo.png" alt=""></div>'


def has_video(d):
    return bool(d.get("youtube_id") or d.get("video"))


def card(d, up=""):
    meta = " · ".join(x for x in [d.get("series", ""), year_text(d.get("year"))] if x)
    q = (d.get("title", "") + " " + d.get("topic", "") + " " + d.get("summary", "") + " " + d.get("place", "")).lower()
    badge = '<span class="badge">▶ Video</span>' if has_video(d) else ""
    return f"""<a class="card reveal" href="{up}konu/{e(d['id'])}.html" data-cat="{e(d.get('category', ''))}" data-q="{e(q)}">
<div class="thumb">{thumb(d, up)}{badge}</div><div class="cb"><span class="meta">{e(meta)}</span><h3>{e(d.get('title', ''))}</h3><p>{e(d.get('summary', ''))}</p></div></a>"""


def today_block(events, big=False):
    """Bugünün olayları. Derleme anında İstanbul tarihine göre yazılır, tarayıcı da kendi tarihine göre yeniler."""
    md = NOW.strftime("%m-%d")
    todays = [x for x in events if x["md"] == md]
    items = "".join(f'<li><b>{e(x["yt"])}</b> {e(x["t"])} <a href="{e(x["w"])}" rel="nofollow">Oku</a></li>' for x in todays)
    if not items:
        items = '<li class="none">Bugün için kayıtlı olay yok.</li>'
    cls = "today big" if big else "today"
    return f"""<section class="{cls} reveal" data-events="{e(json.dumps(events, ensure_ascii=False))}">
<p class="kicker">Tarihte bugün · <span class="today-date">{NOW.day} {AYLAR[NOW.month - 1]}</span></p><ul class="today-list">{items}</ul>
<p class="next"></p>{'' if big else '<a class="more-link" href="tarihte-bugun.html">Tüm takvim →</a>'}</section>"""


def weekly_quiz(items):
    """Son 7 günün konularından en fazla 10 soru; eksikse eski konulardan tamamlanır. Her hafta farklı sıralanır."""
    cutoff = (NOW - dt.timedelta(days=7)).strftime("%Y-%m-%d")
    rnd = random.Random(NOW.strftime("%G-%V"))
    groups = []
    for fresh in (True, False):
        g = [dict(q, topic=d.get("title", ""), id=d["id"]) for d in items
             if (d.get("date", "") >= cutoff) == fresh for q in d.get("quiz", [])]
        rnd.shuffle(g)
        groups += g
    return groups[:10]


def quiz_html(qs, up="", show_topic=False):
    out = ""
    for n, q in enumerate(qs):
        opts = "".join(f'<button data-i="{i}">{e(o)}</button>' for i, o in enumerate(q["options"]))
        src = f' <a class="from" href="{up}konu/{e(q["id"])}.html">Konuya git →</a>' if show_topic else ""
        out += (f'<div class="q" data-answer="{int(q["answer"])}"><p><b>{n + 1}.</b> {e(q["q"])}</p>'
                f'<div class="opts">{opts}</div><p class="ex" hidden>{e(q.get("explain", ""))}{src}</p></div>')
    return out


def build_index(items, events, soon):
    cats = sorted({d.get("category", "") for d in items if d.get("category")})
    chips = '<button class="chip on" data-cat="">Tümü</button>' + "".join(
        f'<button class="chip" data-cat="{e(c)}">{e(c)}</button>' for c in cats)
    cards = "\n".join(card(d) for d in items)
    feat = ""
    if items:
        d = next((x for x in items if has_video(x)), items[0])
        meta = " · ".join(x for x in [d.get("series", ""), d.get("category", ""), year_text(d.get("year"))] if x)
        feat = f"""<a class="featured reveal" href="konu/{e(d['id'])}.html"><div class="fimg">{thumb(d)}{'<span class="play">▶</span>' if has_video(d) else ''}</div>
<div class="fb"><p class="kicker">Öne çıkan</p><span class="meta">{e(meta)}</span><h2>{e(d.get('title', ''))}</h2><p>{e(d.get('summary', ''))}</p>
<span class="btn">{'İzle ve oku' if has_video(d) else 'Oku'}</span></div></a>"""
    nq = len(weekly_quiz(items))
    series = "".join(f'<div class="sr reveal"><b>{e(s)}</b><span>{e(t)}</span></div>' for s, t in SERIES)
    soon_html = "".join(f'<li class="reveal"><span class="meta">{e(x["series"])}</span><b>{e(x["topic"])}</b><small>{e(x.get("angle", ""))}</small></li>' for x in soon)
    soon_sec = f'<section class="soon"><h2>Yakında</h2><p class="lede">Sıradaki videolar. Görmek istediğin bir konu varsa Instagram\'dan yaz.</p><ul>{soon_html}</ul></section>' if soon else ""
    body = f"""<main>
<section class="hero"><div class="eye"><span class="ring"></span><span class="ring r2"></span><img src="logo.png" alt="Dünya Tutanağı logosu: altın çerçeveli göz"><span class="beam"></span></div>
<h1 class="up d1"><span class="stamp">DÜNYA TUTANAĞI</span></h1><p class="sub up d2"><span id="typer" data-text="Askeri tarih, bir dakikada.">Askeri tarih, bir dakikada.</span><span class="caret"></span></p>
<p class="up d3">Savaşlar, silahlar, taktikler ve tarihin dönüm noktaları; herkesin anlayacağı sade bir dille. Her konunun kısa videosu, okuması 3 dakikalık yazısı, kaynakları ve küçük bir testi burada.</p>
<div class="up d4"><a class="btn" href="{INSTAGRAM}">Instagram'da takip et</a><a class="btn ghost" href="#konular">Konulara göz at</a></div>
<div class="stats up d4"><div><b data-count="{len(items)}">0</b><span>konu</span></div><div><b data-count="{len(events)}">0</b><span>tarihte bugün olayı</span></div><div><b data-count="{sum(len(d.get('quiz', [])) for d in items)}">0</b><span>test sorusu</span></div></div></section>
{feat}
<div class="duo">{today_block(events)}
<a class="weekly reveal" href="haftanin-testi.html"><p class="kicker">Haftanın testi</p><h3>{nq} soruda bu haftayı ne kadar hatırlıyorsun?</h3><p>Bitirince puan kartını hikâyende paylaş, arkadaşlarına meydan oku.</p><span class="btn">Teste başla</span></a></div>
<div class="marquee" aria-hidden="true"><div>{MARQ}{MARQ}</div></div>
<section class="lib" id="konular"><h2>Konular</h2><input id="q" type="search" placeholder="Ara: Cannae, denizaltı, Çanakkale..." aria-label="Konu ara">
<div class="chips">{chips}</div>
<div class="grid" id="grid">{cards}</div>
<p class="empty" id="empty" hidden>Bu aramaya uyan konu yok. Yeni konular her hafta içi ekleniyor.</p></section>
<section class="series"><h2>Seriler</h2><div class="sgrid">{series}</div></section>
{soon_sec}
{follow_card()}
</main>"""
    return page("Dünya Tutanağı: askeri tarih kısa videoları", body,
                "Dünya Tutanağı: savaşlar, silahlar ve taktikler hakkında herkesin anlayacağı dilde kısa askeri tarih videoları ve yazıları.")


def build_konu(d, items):
    up = "../"
    imgs = d.get("images", [])
    video = ""
    if d.get("youtube_id"):
        video = f'<div class="video reveal"><iframe src="https://www.youtube-nocookie.com/embed/{e(d["youtube_id"])}" title="{e(d.get("title", ""))}" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
    elif d.get("video"):
        poster = imgs[0]["src"] if imgs else ""
        video = f'<div class="video reveal"><video src="{up}{e(d["video"])}" controls playsinline preload="metadata" poster="{up}{e(poster)}"></video></div>'
    insta = f'<p class="insta"><a class="btn ghost" href="{e(d["instagram_url"])}">Instagram\'da izle</a></p>' if d.get("instagram_url") else ""
    hero = ""
    if imgs and not video:
        hero = f'<figure class="hero-img up d3"><img src="{up}{e(imgs[0]["src"])}" alt="{e(imgs[0].get("alt", ""))}"></figure>'

    def fig(i):
        cap = f"<figcaption>{e(i['caption'])}</figcaption>" if i.get("caption") else ""
        return f'<figure class="reveal"><img src="{up}{e(i["src"])}" alt="{e(i.get("alt", ""))}" loading="lazy">{cap}</figure>'

    paras = d.get("article", [])
    rest = imgs if video else imgs[1:]
    slots = {}
    if paras:
        for k, im in enumerate(rest):  # görselleri paragrafların arasına eşit dağıt
            slots.setdefault(min(len(paras) - 1, (k * len(paras)) // max(1, len(rest))), []).append(im)
    body_html = ""
    for n, p in enumerate(paras):
        body_html += f'<p class="reveal">{e(p)}</p>'
        for im in slots.get(n, []):
            body_html += fig(im)
    facts = "".join(f"<li>{e(f)}</li>" for f in d.get("key_facts", []))
    facts = f'<aside class="facts reveal"><b>Kısaca</b><ul>{facts}</ul></aside>' if facts else ""
    src = "".join(f'<li><a href="{e(s["url"])}" rel="nofollow">{e(s.get("title", s["url"]))}</a></li>' for s in d.get("sources", []))
    quiz = ""
    if d.get("quiz"):
        qs = [dict(q, topic=d.get("title", ""), id=d["id"]) for q in d["quiz"]]
        quiz = f'<section class="quiz reveal"><h2>Kendini dene</h2>{quiz_html(qs, up)}<p class="score" hidden></p></section>'
    more = [x for x in items if x["id"] != d["id"]][:3]
    more_html = f'<section class="more"><h2>Bunları da oku</h2><div class="grid">{"".join(card(x, up) for x in more)}</div></section>' if more else ""
    meta = " · ".join(x for x in [d.get("series", ""), d.get("category", ""), d.get("place", ""), year_text(d.get("year"))] if x)
    minutes = max(1, round(sum(len(p.split()) for p in paras) / 180))
    body = f"""<main class="article">
<p class="meta up d1">{e(meta)} · {minutes} dk okuma</p>
<h1 class="up d2">{e(d.get('title', ''))}</h1>
<p class="lead up d3">{e(d.get('summary', ''))}</p>
{hero}{video}{insta}{facts}{body_html}{quiz}
<section class="sources"><h2>Kaynaklar</h2><ul>{src}</ul></section>
{follow_card(up)}
{more_html}
<p><a href="{up}index.html#konular">← Tüm konular</a></p>
</main>"""
    og = '<meta property="og:type" content="article">'
    if imgs:
        og += f'<meta property="og:image" content="{SITE}/{e(imgs[0]["src"])}">'
    return page(f"{d.get('title', '')} | Dünya Tutanağı", body, d.get("summary", ""), depth=1, extra_head=og, path=f"konu/{d['id']}.html")


def build_map(items):
    pts = [{"id": d["id"], "t": d.get("title", ""), "p": d.get("place", ""), "y": year_text(d.get("year")),
            "lat": d["lat"], "lon": d["lon"]} for d in items if d.get("lat") is not None and d.get("lon") is not None]
    head = ('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">'
            '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>')
    body = f"""<main class="wide"><h1 class="up d1">Harita</h1><p class="up d2">Konuların geçtiği yerler. Bir noktaya dokun, konuyu aç. Her yeni videoyla yeni noktalar ekleniyor. ({len(pts)} yer)</p>
<div id="map" class="up d3"></div></main>
<script>
window.addEventListener('load', function () {{
const pts = {json.dumps(pts, ensure_ascii=False)};
const m = L.map('map').setView([36, 32], 4);
L.tileLayer('https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{maxZoom: 18, attribution: '&copy; OpenStreetMap &copy; CARTO'}}).addTo(m);
const esc = s => String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
const icon = L.divIcon({{className: 'pin', html: '<span></span>', iconSize: [22, 22]}});
pts.forEach(p => L.marker([p.lat, p.lon], {{icon}}).addTo(m).bindPopup(`<b>${{esc(p.t)}}</b><br>${{esc(p.p)}} ${{esc(p.y)}}<br><a href="konu/${{esc(p.id)}}.html">Konuyu aç</a>`));
}});
</script>"""
    return page("Harita | Dünya Tutanağı", body, "Askeri tarih olaylarının haritası.", extra_head=head, path="harita.html")


def build_timeline(items, events):
    rows = [(int(d["year"]), 0, f"""<li class="reveal own"><span class="yr">{e(year_text(d['year']))}</span><a href="konu/{e(d['id'])}.html"><b>{e(d.get('title', ''))}</b></a>
<small>{e(d.get('year_label', '') or d.get('place', ''))} · sitede konusu var</small></li>""") for d in items if d.get("year") not in (None, "")]
    rows += [(x["y"], 1, f"""<li class="reveal"><span class="yr">{e(x['yt'])}</span><span>{e(x['t'])}</span>
<small>{int(x['md'][3:])} {AYLAR[int(x['md'][:2]) - 1]} · <a href="{e(x['w'])}" rel="nofollow">Vikipedi</a></small></li>""") for x in events]
    rows.sort(key=lambda r: (r[0], r[1]))
    body = f"""<main><h1 class="up d1">Zaman çizelgesi</h1><p class="up d2">MÖ 216'dan bugüne savaş tarihi, eskiden yeniye. Altın çerçeveliler sitedeki konular.</p>
<ol class="tl">{"".join(r[2] for r in rows)}</ol></main>"""
    return page("Zaman çizelgesi | Dünya Tutanağı", body, "Askeri tarih olayları, eskiden yeniye.", path="zaman.html")


def build_today(events):
    by_month = {}
    for x in events:
        by_month.setdefault(int(x["md"][:2]), []).append(x)
    cal = ""
    for m in range(1, 13):
        lis = "".join(f'<li data-md="{x["md"]}"><span class="d">{int(x["md"][3:])} {AYLAR[m - 1]}</span><b>{e(x["yt"])}</b> {e(x["t"])} <a href="{e(x["w"])}" rel="nofollow">Oku</a></li>' for x in by_month.get(m, []))
        cal += f'<details class="month reveal" data-m="{m:02d}"><summary>{AYLAR[m - 1]} <small>{len(by_month.get(m, []))} olay</small></summary><ul>{lis}</ul></details>'
    body = f"""<main><h1 class="up d1">Tarihte bugün</h1><p class="up d2">Her gün yenilenir: bugün tarihte hangi savaş, hangi dönüm noktası yaşandı?</p>
{today_block(events, big=True)}
<h2>Takvim</h2>{cal}</main>"""
    return page("Tarihte bugün | Dünya Tutanağı", body, "Askeri tarihte bugün ne oldu? Her gün yenilenen savaş tarihi takvimi.", path="tarihte-bugun.html")


def build_weekly(items):
    qs = weekly_quiz(items)
    week = NOW.strftime("%G-%V")
    body = f"""<main class="article"><p class="meta up d1">Haftanın testi · {NOW.isocalendar()[1]}. hafta</p><h1 class="up d2">Bu haftayı ne kadar hatırlıyorsun?</h1>
<p class="lead up d3">Videolarımızdan {len(qs)} soru. Bitirince puan kartını indir, Instagram hikâyende paylaş ve @dunyatutanagi'yi etiketle.</p>
<section class="quiz weeklyquiz" data-week="{e(week)}">{quiz_html(qs, "", show_topic=True)}<p class="score" hidden></p>
<div class="share" hidden><canvas id="card" width="1080" height="1920"></canvas><div class="sharebtns"><button class="btn" id="shareBtn">Puan kartını paylaş</button><a class="btn ghost" id="dlBtn" download="dunyatutanagi-puan.png" href="#">İndir</a></div></div></section>
{follow_card()}</main>"""
    return page("Haftanın testi | Dünya Tutanağı", body, "Haftanın askeri tarih testi, paylaşılabilir puan kartıyla.", path="haftanin-testi.html")


def build_misc(items):
    urls = ["", "tarihte-bugun.html", "haftanin-testi.html", "harita.html", "zaman.html", "gizlilik.html"] + [f"konu/{d['id']}.html" for d in items]
    sm = "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n',
        encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")


def main():
    items, events = load(), load_today_events()
    soon = load_soon(items)
    if OUT_KONU.exists():
        shutil.rmtree(OUT_KONU)
    OUT_KONU.mkdir()
    for d in items:
        (OUT_KONU / f"{d['id']}.html").write_text(build_konu(d, items), encoding="utf-8")
    (ROOT / "index.html").write_text(build_index(items, events, soon), encoding="utf-8")
    (ROOT / "harita.html").write_text(build_map(items), encoding="utf-8")
    (ROOT / "zaman.html").write_text(build_timeline(items, events), encoding="utf-8")
    (ROOT / "tarihte-bugun.html").write_text(build_today(events), encoding="utf-8")
    (ROOT / "haftanin-testi.html").write_text(build_weekly(items), encoding="utf-8")
    build_misc(items)
    print(f"{len(items)} konu, {len(events)} tarihte bugün olayı üretildi")


if __name__ == "__main__":
    main()
