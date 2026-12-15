#!/usr/bin/env python3
"""Dünya Tutanağı sitesini data/ altındaki kayıtlardan üretir. Sadece Python standart kütüphanesi.

Çalıştırma: python tools/build.py
Girdi:  data/konular/*.json, data/tarihte_bugun.txt, data/yakinda.json
Çıktı:  index.html, konu/<id>.html, harita.html, zaman.html, tarihte-bugun.html,
        haftanin-testi.html, sitemap.xml, robots.txt
gizlilik.html'e dokunulmaz (Google OAuth onayı bu adrese bağlı).
"""
import datetime as dt
import hashlib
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
YOUTUBE = "https://www.youtube.com/@dunyatutanagi"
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

CATS = ["Muharebeler", "Silahlar ve teknoloji", "Taktik ve strateji", "Komutanlar", "Asker hayatı", "Keşifler", "Felaketler", "Medeniyetler", "İcatlar ve bilim", "Tarihin gizemleri"]
CAT_MAP = {"silahlar": "Silahlar ve teknoloji", "silahlar ve teknoloji": "Silahlar ve teknoloji", "teknoloji": "Silahlar ve teknoloji",
           "muharebeler": "Muharebeler", "savaşlar": "Muharebeler", "muharebeler ve kuşatmalar": "Muharebeler",
           "taktik": "Taktik ve strateji", "taktikler": "Taktik ve strateji", "taktik ve strateji": "Taktik ve strateji",
           "komutanlar": "Komutanlar", "asker hayatı": "Asker hayatı",
           "keşifler": "Keşifler", "keşif": "Keşifler", "felaketler": "Felaketler", "felaket": "Felaketler",
           "medeniyetler": "Medeniyetler", "medeniyet": "Medeniyetler", "icatlar ve bilim": "İcatlar ve bilim",
           "icat": "İcatlar ve bilim", "tarihin gizemleri": "Tarihin gizemleri", "gizem": "Tarihin gizemleri"}
SERIES_CAT = {"Nasıl çalışır?": "Silahlar ve teknoloji", "X mi, Y mi?": "Silahlar ve teknoloji", "Bir taktik, bir dakika": "Taktik ve strateji"}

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


def normalize(d):
    """Kategoriyi sabit listeye oturt; Türk tarihi ayrı bir işaret."""
    raw = (d.get("category") or "").strip()
    turk = d.get("turk_tarihi") or "türk" in raw.lower() or "osmanlı" in raw.lower()
    cat = CAT_MAP.get(raw.lower()) or SERIES_CAT.get(d.get("series", "")) or "Muharebeler"
    d["category"], d["turk"] = cat, bool(turk)
    return d


def load():
    items = []
    for p in sorted((DATA / "konular").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        d.setdefault("id", p.stem)
        items.append(normalize(d))
    items.sort(key=lambda d: d.get("date", ""), reverse=True)
    return items


def load_today_events():
    ev = []
    for line in (DATA / "tarihte_bugun.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("|")
        md, y, text, term = parts[:4]
        x = {"md": md, "y": int(y), "yt": year_text(y), "t": text, "q": term}
        if len(parts) > 4 and parts[4].strip():
            x["k"] = parts[4].strip()
        ev.append(x)
    ev.sort(key=lambda x: (x["md"], x["y"]))
    return ev


def load_soon(items):
    p = DATA / "yakinda.json"
    done = {d.get("topic", "") for d in items}
    soon = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    return [x for x in soon if x.get("topic") not in done][:6]


def _ver(rel):
    try:
        return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()[:8]
    except OSError:
        return "1"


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
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Dünya Tutanağı">
<link rel="stylesheet" href="{up}assets/site.css?v={_ver("assets/site.css")}">
{extra_head}
</head>
<body data-up="{up}">
<div class="bg-grid" aria-hidden="true"></div><div class="progress" aria-hidden="true"></div>
<header class="top"><a class="brand" href="{up}index.html"><img src="{up}logo.png" alt="">DÜNYA TUTANAĞI</a>
<nav><a href="{up}index.html#konular">Konular</a><a href="{up}tarihte-bugun.html">Tarihte bugün</a><a href="{up}haftanin-testi.html">Test</a><a href="{up}harita.html">Harita</a><a href="{up}zaman.html">Zaman</a><a href="{up}kaydettiklerim.html">Kaydettiklerim</a></nav></header>
{body}
<footer><div class="fcols"><div class="fabout"><a class="brand" href="{up}index.html"><img src="{up}logo.png" alt="">DÜNYA TUTANAĞI</a><p>Savaşlar, keşifler, icatlar ve medeniyetler. Tarihin dönüm noktaları, herkesin anlayacağı dilde.</p></div>
<div><b>Keşfet</b><a href="{up}index.html#konular">Konular</a><a href="{up}tarihte-bugun.html">Tarihte bugün</a><a href="{up}haftanin-testi.html">Haftanın testi</a><a href="{up}harita.html">Harita</a><a href="{up}zaman.html">Zaman çizelgesi</a></div>
<div><b>Takip et</b><a href="{INSTAGRAM}">Instagram</a><a href="{YOUTUBE}">YouTube</a><a href="{up}kaydettiklerim.html">Kaydettiklerim</a></div></div>
<p class="fbottom"><a href="{up}gizlilik.html">Gizlilik Politikası / Privacy Policy</a> · © Dünya Tutanağı</p></footer>
<nav class="tabbar" aria-label="Uygulama menüsü"><a href="{up}index.html" data-tab="home"><svg viewBox="0 0 24 24"><path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg><span>Ana sayfa</span></a><a href="{up}tarihte-bugun.html" data-tab="cal"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg><span>Bugün</span></a><a href="{up}haftanin-testi.html" data-tab="quiz"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5v.5"/></svg><span>Test</span></a><a href="{up}harita.html" data-tab="map"><svg viewBox="0 0 24 24"><path d="M9 4l-6 2v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/></svg><span>Harita</span></a><a href="{up}kaydettiklerim.html" data-tab="save"><svg viewBox="0 0 24 24"><path d="M6 3h12v18l-6-4-6 4z"/></svg><span>Kaydettiklerim</span></a></nav>
<div class="install" hidden><img src="{up}assets/icon-192.png" alt=""><div><b>Dünya Tutanağı uygulaması</b><span class="install-txt">Ana ekrana ekle, tek dokunuşla aç.</span></div><button class="install-go">Yükle</button><button class="install-x" aria-label="Kapat">×</button></div>
<script src="{up}assets/site.js?v={_ver("assets/site.js")}"></script>
</body>
</html>
"""


def follow_card(up=""):
    yt = f'<a class="btn ghost" href="{YOUTUBE}">YouTube</a>' if YOUTUBE else ""
    return f"""<section class="follow reveal"><img src="{up}logo.png" alt="">
<div><b>Her hafta içi yeni video</b><p>Tarih, bir dakikada.</p>
<a class="btn" href="{INSTAGRAM}">Takip et</a>{yt}</div></section>"""


def thumb(d, up=""):
    img = (d.get("images") or [{}])[0].get("src")
    if img:
        return f'<img src="{up}{e(img)}" alt="" loading="lazy">'
    return f'<div class="ph"><img src="{up}logo.png" alt=""></div>'


def has_video(d):
    return bool(d.get("youtube_id") or d.get("video"))


def event_date(d, events):
    """Konu bir 'Tarihte bugün' olayına bağlıysa o günün tarihi (ör. '29 Nisan 1916')."""
    for x in events:
        if x.get("k") == d["id"]:
            return f'{int(x["md"][3:])} {AYLAR[int(x["md"][:2]) - 1]} {x["yt"]}', x["md"]
    return "", ""


def card(d, up="", events=()):
    when, _ = event_date(d, events)
    meta = " · ".join(x for x in [d.get("category", ""), when or year_text(d.get("year"))] if x)
    q = (d.get("title", "") + " " + d.get("topic", "") + " " + d.get("summary", "") + " " + d.get("place", "")).lower()
    badges = ('<span class="badge">▶ Video</span>' if has_video(d) else "") + ('<span class="badge tr">Türk tarihi</span>' if d.get("turk") else "")
    return f"""<a class="card reveal" href="{up}konu/{e(d['id'])}.html" data-cat="{e(d.get('category', ''))}" data-turk="{1 if d.get('turk') else 0}" data-q="{e(q)}" data-id="{e(d['id'])}">
<div class="thumb">{thumb(d, up)}<div class="badges">{badges}</div></div><div class="cb"><span class="meta">{e(meta)}</span><h3>{e(d.get('title', ''))}</h3><p>{e(d.get('summary', ''))}</p></div></a>"""


def ago(y):
    try:
        y = int(y)
    except (TypeError, ValueError):
        return ""
    n = NOW.year - y - (1 if y < 0 else 0)
    return f"{n} yıl önce" if n > 0 else ""


def today_block(events, items, up="", big=False):
    """Günün olayı. HTML derleme günüyle gelir; tarayıcı kendi tarihine göre yeniden çizer. Dış siteye bağlantı yok."""
    md = NOW.strftime("%m-%d")
    todays = [x for x in events if x["md"] == md] or [x for x in events if x["md"] > md][:1] or events[:1]
    x = todays[0]
    lab = "Tarihte bugün" if x["md"] == md else "Yaklaşan"
    xd = f'{int(x["md"][3:])} {AYLAR[int(x["md"][:2]) - 1]}'
    konu = {d["id"]: {"t": d.get("title", ""), "s": d.get("summary", ""), "img": (d.get("images") or [{}])[0].get("src", "")} for d in items}
    data = e(json.dumps({"ev": events, "konu": konu, "up": up}, ensure_ascii=False))
    nav = '<div class="daynav"><button class="prev" aria-label="Önceki gün">‹</button><button class="go-today">Bugün</button><button class="next" aria-label="Sonraki gün">›</button></div>' if big else ""
    tb_art = art("tarihte-bugun", up)
    tb_style = f' style="--art:url(\'{tb_art}\')"' if tb_art else ""
    return f"""<section class="tday{' big' if big else ''}{' hasart' if tb_art else ''}" data-tb="{data}"{tb_style}>
<div class="tday-img"><img alt="" hidden><div class="leaf" aria-hidden="true"><span class="lm">{AYLAR[int(x["md"][:2]) - 1]}</span><b class="ld">{int(x["md"][3:])}</b><i></i><i></i></div><span class="tday-ago">{ago(x["y"])}</span><span class="tday-year">{e(x["yt"])}</span></div>
<div class="tday-body"><p class="kicker"><span class="tday-label">{lab}</span> · <span class="tday-date">{xd}</span></p>
<h2 class="tday-text">{e(x["t"])}</h2><p class="tday-ext"></p>
<div class="tday-links"><a class="btn tday-more" href="#" hidden>Videoyu izle</a></div>
<div class="tday-dots"></div>{nav}</div></section>"""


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
        tag = f'<span class="qtopic">{e(q.get("topic", ""))}</span>' if show_topic and q.get("topic") else ""
        out += (f'<div class="q" data-answer="{int(q["answer"])}">{tag}<p><b>{n + 1}.</b> {e(q["q"])}</p>'
                f'<div class="opts">{opts}</div><p class="ex" hidden>{e(q.get("explain", ""))}{src}</p></div>')
    return out


def library(items, events):
    present = [c for c in CATS if any(d["category"] == c for d in items)]
    chips = '<button class="chip on" data-cat="">Tümü</button>' + "".join(
        f'<button class="chip" data-cat="{e(c)}">{e(c)}</button>' for c in present)
    if any(d.get("turk") for d in items):
        chips += '<button class="chip turk" data-turk="1">Türk tarihi</button>'
    secs = ""
    for c in present:
        cs = "\n".join(card(d, "", events) for d in items if d["category"] == c)
        n = sum(1 for d in items if d["category"] == c)
        secs += f'<section class="catsec" data-cat="{e(c)}"><h3 class="cath">{e(c)} <small>{n}</small></h3><div class="grid">{cs}</div></section>'
    return f"""<section class="lib" id="konular"><h2>Konular</h2><input id="q" type="search" placeholder="Ara: Cannae, denizaltı, Çanakkale..." aria-label="Konu ara">
<div class="chips">{chips}</div>{secs}
<p class="empty" id="empty" hidden>Sonuç yok.</p></section>"""


CAT_STYLE = {
    "Muharebeler": ("#e2543a", '<path d="M5 19L19 5M14 5h5v5M5 5l14 14M10 19H5v-5"/>'),
    "Silahlar ve teknoloji": ("#d9a441", '<circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4M5 5l2.5 2.5M16.5 16.5L19 19M5 19l2.5-2.5M16.5 7.5L19 5"/>'),
    "Taktik ve strateji": ("#4fb3a9", '<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/><path d="M8 11l3 3 5-6"/>'),
    "Komutanlar": ("#c9a3ff", '<path d="M4 18h16l-2-10-4 4-2-6-2 6-4-4z"/>'),
    "Asker hayatı": ("#8fbf6a", '<path d="M4 14a8 8 0 0 1 16 0v2H4z"/><path d="M2 16h20"/>'),
    "Keşifler": ("#5aa9e6", '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>'),
    "Felaketler": ("#ff8a4c", '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>'),
    "Medeniyetler": ("#e8c07a", '<path d="M3 21h18M5 21V10M9 21V10M15 21V10M19 21V10M2 10l10-6 10 6z"/>'),
    "İcatlar ve bilim": ("#7fd1ff", '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>'),
    "Tarihin gizemleri": ("#b48cff", '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/><path d="M9.5 9a1.8 1.8 0 1 1 2.5 1.6c-.5.3-.8.7-.8 1.2v.4"/>'),
}


def journey(items):
    """Ana sayfa: konuları 'kaç yıl önce'ye göre logaritmik bir zaman şeridine dizer."""
    import math
    pts = []
    for d in items:
        try:
            y = int(d.get("year"))
        except (TypeError, ValueError):
            continue
        pts.append((max(1, NOW.year - y), y, d))
    if len(pts) < 2:
        return ""
    amax = max(a for a, _, _ in pts)
    if amax > 600:  # çok eski konular varsa logaritmik ölçek
        lo, hi = math.log10(5), math.log10(amax * 1.6)
        pos = lambda a: 100 - (math.log10(max(a, 5)) - lo) / (hi - lo) * 100
        marks = [(a, f"{a:,} yıl önce".replace(",", ".")) for a in (10000, 1000, 100, 10) if 5 <= a <= amax * 1.6]
    else:  # yıl ekseninde doğrusal
        y0 = (min(y for _, y, _ in pts) // 10) * 10 - 10
        pos = lambda a: ((NOW.year - a) - y0) / (NOW.year - y0) * 92 + 2
        marks = [(NOW.year - yy, str(yy)) for yy in range(y0 + (10 - y0 % 25) % 25, NOW.year, 25)]
    ticks = "".join(f'<span class="jt" style="left:{pos(a):.2f}%"><i></i>{lab}</span>' for a, lab in marks)
    dots = ""
    for n, (a, y, d) in enumerate(sorted(pts, key=lambda t: -t[0])):
        img = (d.get("images") or [{}])[0].get("src", "")
        side = "up" if n % 2 == 0 else "down"
        dots += (f'<a class="jd {side}" style="left:{pos(a):.2f}%" href="konu/{e(d["id"])}.html">'
                 f'<span class="jimg">{f"<img src=\"{e(img)}\" alt=\"\" loading=\"lazy\">" if img else ""}</span>'
                 f'<span class="jy">{e(year_text(y))}</span><span class="jtt">{e(d.get("title", ""))}</span></a>')
    return (f'<section class="journey reveal"><div class="rhead"><div><p class="kicker">Zaman yolculuğu</p><h2>Konularımız zaman şeridinde</h2></div></div>'
            f'<div class="jwrap"><div class="jline">{ticks}{dots}<span class="jnow">Bugün</span></div></div></section>')


ART_SLUG = {"Muharebeler": "muharebeler", "Silahlar ve teknoloji": "silahlar", "Taktik ve strateji": "taktik",
            "Komutanlar": "komutanlar", "Asker hayatı": "asker-hayati", "Keşifler": "kesifler", "Felaketler": "felaketler",
            "Medeniyetler": "medeniyetler", "İcatlar ve bilim": "icatlar", "Tarihin gizemleri": "gizemler"}


def art(slug, up=""):
    """assets/art/<slug>.jpg varsa yolunu döndürür (yoksa boş)."""
    return f"/assets/art/{slug}.jpg?v={_ver('assets/art/'+slug+'.jpg')}" if (ROOT / "assets" / "art" / f"{slug}.jpg").exists() else ""


def explore(items):
    tiles = ""
    for c, (col, icon) in CAT_STYLE.items():
        n = sum(1 for d in items if d.get("category") == c)
        lab = f"{n} konu" if n else "Yakında"
        attr = f' data-go="{e(c)}"' if n else ""
        bg = art(ART_SLUG.get(c, ""))
        bgs = f";--bg:url('{bg}')" if bg else ""
        tiles += (f'<button type="button" class="tile{" soon" if not n else ""}{" hasart" if bg else ""}"{attr} style="--c:{col}{bgs}">'
                  f'<svg viewBox="0 0 24 24">{icon}</svg><b>{e(c)}</b><small>{lab}</small></button>')
    return f'<section class="explore"><h2>Keşfet</h2><div class="tiles">{tiles}</div></section>'


def extras(items, events):
    """Ana sayfa: günün sorusu, biliyor muydun, bu hafta tarihte."""
    pool = [dict(q=q["q"], o=q["options"], a=int(q["answer"]), x=q.get("explain", ""), t=d.get("title", ""), id=d["id"])
            for d in items for q in d.get("quiz", [])]
    facts = [dict(f=f, t=d.get("title", ""), id=d["id"]) for d in items for f in d.get("key_facts", [])
             if len(f) > 40 and ":" not in f[:25] and f.rstrip().endswith((".", "!"))]
    bp = DATA / "biliyor_muydun.txt"
    if bp.exists():
        facts += [dict(f=l.strip(), t="", id="") for l in bp.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    week = []
    for k in range(7):
        day = NOW + dt.timedelta(days=k)
        md = day.strftime("%m-%d")
        for x in events:
            if x["md"] == md:
                week.append((day, x))
    week = week[:6]
    wk = "".join(f'<li><span class="wd">{day.day} {AYLAR[day.month - 1]}</span><b>{e(x["yt"])}</b> {e(x["t"])}'
                 + (f' <a href="konu/{e(x["k"])}.html">Videosu var ▶</a>' if x.get("k") else "") + "</li>" for day, x in week)
    dq = f"""<div class="xbox gq reveal" data-pool="{e(json.dumps(pool, ensure_ascii=False))}"><p class="kicker">Günün sorusu</p>
<p class="gq-q"></p><div class="opts gq-o"></div><p class="gq-x" hidden></p></div>""" if pool else ""
    bf = f"""<div class="xbox bm reveal{' hasart' if art('biliyor-muydun') else ''}" style="--art:url('{art('biliyor-muydun')}')" data-facts="{e(json.dumps(facts, ensure_ascii=False))}"><p class="kicker">Biliyor muydun?</p>
<p class="bm-f"></p><a class="bm-l" href="#"></a><div class="bm-nav"><button type="button" class="bm-n" aria-label="Başka bir bilgi">Başka bir bilgi ↻</button></div></div>""" if facts else ""
    bw = f'<div class="xbox bw reveal"><p class="kicker">Bu hafta tarihte</p><ul>{wk}</ul><a class="more-l" href="tarihte-bugun.html">Tüm takvim →</a></div>' if wk else ""
    bd = ('<div class="xbox bday reveal"><p class="kicker">Doğum gününde tarihte</p><h3>Senin doğduğun gün neler olmuş?</h3>'
          '<div class="bday-in"><select class="bd-d" aria-label="Gün"></select><select class="bd-m" aria-label="Ay"></select><button type="button" class="btn bd-go">Göster</button></div>'
          '<div class="bd-out" hidden></div></div>')
    return f'<section class="extras">{dq}{bf}{bw}</section><section class="extras2">{bd}</section>' if (dq or bf or bw) else ""


def build_index(items, events, soon):
    feat = ""
    if items:
        d = next((x for x in items if has_video(x)), items[0])
        when, _ = event_date(d, events)
        meta = " · ".join(x for x in [d.get("category", ""), when or year_text(d.get("year"))] if x)
        feat = f"""<a class="featured reveal" href="konu/{e(d['id'])}.html"><div class="fimg">{thumb(d)}{'<span class="play">▶</span>' if has_video(d) else ''}</div>
<div class="fb"><p class="kicker">Son video</p><span class="meta">{e(meta)}</span><h2>{e(d.get('title', ''))}</h2><p>{e(d.get('summary', ''))}</p>
<span class="btn">{'İzle' if has_video(d) else 'Oku'}</span></div></a>"""
    vids = [x for x in items if has_video(x) and x.get("images")][:8]
    reels = ""
    for n, d in enumerate(vids):
        img = (d.get("images") or [{}])[0].get("src", "")
        reels += (f'<a class="reel" href="konu/{e(d["id"])}.html"><div class="rimg"><img src="{e(img)}" alt="" loading="{"eager" if n < 4 else "lazy"}">'
                  f'<span class="rplay" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span>'
                  + f'</div><span class="meta">' + ('<span class="rnew">YENİ</span>' if n == 0 else "") + f'{e(d.get("category", ""))}</span><b>{e(d.get("title", ""))}</b></a>')
    cine = (f'<section class="reels"><div class="rhead"><div><p class="kicker">Son videolar</p><h2>Bir dakikada tarih</h2></div>'
            f'<a class="btn ghost" href="{YOUTUBE}">Tümü YouTube\'ta</a></div><div class="rail">{reels}</div></section>') if vids else ""
    wqs = weekly_quiz(items)
    nq = len(wqs)
    wprev = f'<p class="wprev">“{e(wqs[0]["q"])}”</p>' if wqs else ""
    nvid = sum(1 for d in items if has_video(d))
    soon_html = "".join(f'<li class="reveal"><span class="meta">{e(x["series"])}</span><b>{e(x["topic"])}</b><small>{e(x.get("angle", ""))}</small></li>' for x in soon)
    soon_sec = f'<section class="soon"><h2>Sıradaki videolar</h2><ul>{soon_html}</ul></section>' if soon else ""
    body = f"""<main>
{cine}
<p class="datebar up d1"><span class="live"></span><span class="todaystr">{NOW.day} {AYLAR[NOW.month - 1]} {NOW.year}</span></p>
<div class="duo2">{today_block(events, items)}
<a class="weekly reveal" href="haftanin-testi.html"><span class="wq" aria-hidden="true">?</span><p class="kicker">Haftanın testi</p><h3>{nq} soru. Kaçını bilirsin?</h3>{wprev}<span class="btn">Başla</span></a></div>
{extras(items, events)}
{explore(items)}
{journey(items)}
<section class="hero mini"><div class="eye"><span class="ring"></span><span class="ring r2"></span><img src="logo.png" alt="Dünya Tutanağı logosu: altın çerçeveli göz"><span class="beam"></span></div>
<div><h1 class="up d1"><span class="stamp">DÜNYA TUTANAĞI</span></h1><p class="sub up d2"><span id="typer" data-text="Tarihin dönüm noktaları, bir dakikada.">Tarihin dönüm noktaları, bir dakikada.</span><span class="caret"></span></p>
<p class="up d3">Savaşlar, keşifler, icatlar ve medeniyetler.</p>
<div class="stats up d4"><div><b data-count="{len(items)}">0</b><span>konu</span></div><div><b data-count="{nvid}">0</b><span>video</span></div><div><b data-count="{sum(len(d.get('quiz', [])) for d in items)}">0</b><span>soru</span></div></div>
<div class="up d4"><a class="btn" href="{INSTAGRAM}">Instagram</a><a class="btn" href="{YOUTUBE}">YouTube</a><a class="btn ghost" href="#konular">Konular</a><button class="btn ghost" id="rastgele" type="button">Şansına bir konu</button></div><p class="readprog" hidden></p></div></section>
<div class="marquee" aria-hidden="true"><div>{MARQ}{MARQ}</div></div>
{library(items, events)}
{soon_sec}
{follow_card()}
</main>"""
    return page("Dünya Tutanağı: askeri tarih kısa videoları", body,
                "Dünya Tutanağı: savaşlar, silahlar ve taktikler hakkında herkesin anlayacağı dilde kısa askeri tarih videoları ve yazıları.")


def build_konu(d, items, events):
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
    # Kaynaklar düz yazı (dış bağlantı yok); Vikipedi kaynak sayılmaz
    seen, src = set(), ""
    for s_ in d.get("sources", []):
        t = (s_.get("title") or "").strip()
        if not t or "wiki" in (t + s_.get("url", "")).lower() or t in seen:
            continue
        seen.add(t)
        src += f"<li>{e(t)}</li>"
    quiz = ""
    if d.get("quiz"):
        qs = [dict(q, topic=d.get("title", ""), id=d["id"]) for q in d["quiz"]]
        quiz = f'<section class="quiz reveal"><h2>Kendini dene</h2>{quiz_html(qs, up)}<p class="score" hidden></p></section>'
    others = [x for x in items if x["id"] != d["id"]]
    more = ([x for x in others if x.get("category") == d.get("category")] + [x for x in others if x.get("category") != d.get("category")])[:3]
    more_html = f'<section class="more"><h2>Bunları da oku</h2><div class="grid">{"".join(card(x, up, events) for x in more)}</div></section>' if more else ""
    idx = next(i for i, x in enumerate(items) if x["id"] == d["id"])
    pn = ""
    for j, lab, cls in ((idx + 1, "← Önceki konu", "prev"), (idx - 1, "Sonraki konu →", "next")):
        if 0 <= j < len(items):
            pn += f'<a class="pn {cls}" href="{e(items[j]["id"])}.html"><small>{lab}</small><b>{e(items[j].get("title", ""))}</b></a>'
    pn = f'<nav class="prevnext">{pn}</nav>' if pn else ""
    where = ""
    if d.get("lat") is not None and d.get("lon") is not None:
        where = (f'<section class="where reveal"><h2>Nerede oldu?</h2><div class="minimap" data-lat="{d["lat"]}" data-lon="{d["lon"]}" data-up="{up}"></div>'
                 f'<p class="where-p"><span>📍 {e(d.get("place", ""))}</span><a href="{up}harita.html">Tüm konular haritada →</a></p></section>')
    same = [x for x in events if str(x["y"]) == str(d.get("year")) and x.get("k") != d["id"]][:5]
    sameyr = ""
    if same:
        li = "".join(f'<li><span class="wd">{int(x["md"][3:])} {AYLAR[int(x["md"][:2]) - 1]}</span>{e(x["t"])}'
                     + (f' <a href="{e(x["k"])}.html">Konuya git →</a>' if x.get("k") else "") + "</li>" for x in same)
        sameyr = f'<section class="sameyr reveal"><h2>{e(year_text(d.get("year")))} yılında başka neler oldu?</h2><ul>{li}</ul></section>'

    when, _ = event_date(d, events)
    meta = " · ".join(x for x in [d.get("category", ""), "Türk tarihi" if d.get("turk") else "", d.get("place", ""), when or year_text(d.get("year"))] if x)
    minutes = max(1, round(sum(len(p.split()) for p in paras) / 180))
    info = "".join(f"<li><span>{k}</span><b>{e(str(v))}</b></li>" for k, v in [("Kategori", d.get("category", "")), ("Yer", d.get("place", "")), ("Tarih", when or year_text(d.get("year"))), ("Üzerinden", ago(d.get("year"))), ("Okuma", f"{minutes} dk")] if v)
    side_more = "".join(f'<li><a href="{e(x["id"])}.html"><span>{e(x.get("category", ""))}</span>{e(x.get("title", ""))}</a></li>' for x in more)
    side = (f'<aside class="kside"><div class="sbox"><b>Bir bakışta</b><ul class="info">{info}</ul></div>'
            + (f'<div class="sbox"><b>Kısaca</b><ul>{"".join(f"<li>{e(f)}</li>" for f in d.get("key_facts", []))}</ul></div>' if d.get("key_facts") else "")
            + (f'<div class="sbox"><b>Kaynaklar</b><ul>{src}</ul></div>' if src else "")
            + (f'<div class="sbox"><b>Bunları da oku</b><ul class="smore">{side_more}</ul></div>' if side_more else "")
            + '</aside>')
    body = f"""<main class="article"><div class="kwrap"><div class="kmain">
<header class="kcover">{f'<img class="kcimg" src="{up}{e(d["images"][0]["src"])}" alt="" loading="eager">' if d.get('images') else ''}
<p class="meta up d1">{e(meta)} · {minutes} dk okuma</p>
<h1 class="up d2">{e(d.get('title', ''))}</h1>
<button class="savebtn up d2" data-id="{e(d['id'])}" data-title="{e(d.get('title', ''))}" data-img="{e((d.get('images') or [{}])[0].get('src', ''))}" data-cat="{e(d.get('category', ''))}"><svg viewBox="0 0 24 24"><path d="M6 3h12v18l-6-4-6 4z"/></svg><span>Kaydet</span></button><button class="sharebtn up d2" type="button" data-title="{e(d.get('title', ''))}"><svg viewBox="0 0 24 24"><path d="M12 3v12M7 8l5-5 5 5M5 14v6h14v-6"/></svg><span>Paylaş</span></button>
<p class="lead up d3">{e(d.get('summary', ''))}</p></header>
{hero}{video}{insta}{facts}{body_html}{where}{sameyr}{quiz}
{f'<section class="sources"><h2>Kaynaklar</h2><ul>{src}</ul></section>' if src else ''}
{follow_card(up)}
{more_html}
{pn}
<p><a href="{up}index.html#konular">← Tüm konular</a></p>
</div>{side}</div></main>"""
    og = '<meta property="og:type" content="article">'
    if imgs:
        og += f'<meta property="og:image" content="{SITE}/{e(imgs[0]["src"])}">'
    return page(f"{d.get('title', '')} | Dünya Tutanağı", body, d.get("summary", ""), depth=1, extra_head=og, path=f"konu/{d['id']}.html")


def build_map(items):
    pts = [{"id": d["id"], "t": d.get("title", ""), "p": d.get("place", ""), "y": year_text(d.get("year")),
            "lat": d["lat"], "lon": d["lon"]} for d in items if d.get("lat") is not None and d.get("lon") is not None]
    # Harita dış sunucuya (karo servisine) bağlı değil: kara şekilleri assets/kara.js içinde (Natural Earth, kamu malı).
    head = '<link rel="stylesheet" href="assets/leaflet/leaflet.css"><script src="assets/leaflet/leaflet.js"></script><script src="assets/kara.js"></script>'
    lst = "".join(f'<li><a href="konu/{e(p["id"])}.html"><b>{e(p["y"])}</b> {e(p["t"])} <span>{e(p["p"])}</span></a></li>' for p in sorted(pts, key=lambda x: str(x["y"])))
    body = f"""<main class="wide"><h1 class="up d1">Harita</h1><p class="up d2">{len(pts)} yer. Bir noktaya dokun, konuyu aç.</p>
<div id="map" class="savas-haritasi"></div>
<ul class="maplist">{lst}</ul></main>
<script>
window.addEventListener('load', function () {{
const pts = {json.dumps(pts, ensure_ascii=False)};
const m = L.map('map', {{zoomSnap: .25, minZoom: 2, maxZoom: 9, worldCopyJump: true, attributionControl: true, preferCanvas: true}});
m.attributionControl.setPrefix(false).addAttribution('Kıyılar: Natural Earth');
const grat = [];
for (let x = -180; x <= 180; x += 15) grat.push([[-85, x], [85, x]]);
for (let y = -75; y <= 75; y += 15) grat.push([[y, -180], [y, 180]]);
L.polyline(grat, {{color: '#2d4a48', weight: 1, opacity: .55, interactive: false}}).addTo(m);
if (window.DT_KARA) {{
  L.geoJSON(DT_KARA, {{interactive: false, style: {{color: '#f6c14e', weight: 3.5, opacity: .12, fillOpacity: 0}}}}).addTo(m);
  L.geoJSON(DT_KARA, {{interactive: false, style: {{color: '#c9a24a', weight: 1, opacity: .9, fillColor: '#24362c', fillOpacity: 1}}}}).addTo(m);
}}
const esc = s => String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
const ll = [];
pts.forEach(p => {{
  const icon = L.divIcon({{className: 'pin', html: `<span></span><em>${{esc(p.y)}}</em>`, iconSize: [22, 22], iconAnchor: [11, 11]}});
  L.marker([p.lat, p.lon], {{icon}}).addTo(m).bindPopup(`<b>${{esc(p.t)}}</b><br>${{esc(p.p)}} · ${{esc(p.y)}}<br><a href="konu/${{esc(p.id)}}.html">Konuyu aç →</a>`);
  ll.push([p.lat, p.lon]);
}});
if (ll.length > 1) m.fitBounds(ll, {{padding: [40, 40], maxZoom: 5}}); else m.setView(ll[0] || [36, 32], 4);
const lbl = () => m.getContainer().classList.toggle('etiketli', m.getZoom() >= 4);
m.on('zoomend', lbl); lbl();
}});
</script>"""
    return page("Harita | Dünya Tutanağı", body, "Askeri tarih olaylarının haritası.", extra_head=head, path="harita.html")


def build_timeline(items, events):
    rows = [(int(d["year"]), 0, f"""<li class="reveal own"><span class="yr">{e(year_text(d['year']))}</span><a href="konu/{e(d['id'])}.html"><b>{e(d.get('title', ''))}</b></a>
<small>{e(d.get('year_label', '') or d.get('place', ''))}</small></li>""") for d in items if d.get("year") not in (None, "")]
    rows += [(x["y"], 1, f"""<li class="reveal"><span class="yr">{e(x['yt'])}</span><span>{e(x['t'])}</span>
<small>{int(x['md'][3:])} {AYLAR[int(x['md'][:2]) - 1]}</small></li>""") for x in events]
    rows.sort(key=lambda r: (r[0], r[1]))
    body = f"""<main><h1 class="up d1">Zaman çizelgesi</h1><p class="up d2">MÖ 216'dan bugüne.</p>
<ol class="tl">{"".join(r[2] for r in rows)}</ol></main>"""
    return page("Zaman çizelgesi | Dünya Tutanağı", body, "Askeri tarih olayları, eskiden yeniye.", path="zaman.html")


def build_today(events, items):
    by_month = {}
    for x in events:
        by_month.setdefault(int(x["md"][:2]), []).append(x)
    cal = ""
    for m in range(1, 13):
        lis = "".join(f'<li data-md="{x["md"]}"><button class="d" data-md="{x["md"]}">{int(x["md"][3:])} {AYLAR[m - 1]}</button><b>{e(x["yt"])}</b> {e(x["t"])} '
                      + (f'<a class="own" href="konu/{e(x["k"])}.html">Videosu var ▶</a>' if x.get("k") else '') + '</li>'
                      for x in by_month.get(m, []))
        cal += f'<details class="month reveal" data-m="{m:02d}"><summary>{AYLAR[m - 1]} <small>{len(by_month.get(m, []))} olay</small></summary><ul>{lis}</ul></details>'
    body = f"""<main><p class="datebar up d1"><span class="live"></span><span class="todaystr">{NOW.day} {AYLAR[NOW.month - 1]} {NOW.year}</span></p>
{today_block(events, items, big=True)}
<h2>Takvim</h2>{cal}</main>"""
    return page("Tarihte bugün | Dünya Tutanağı", body, "Askeri tarihte bugün ne oldu? Savaş tarihi takvimi.", path="tarihte-bugun.html")


def build_weekly(items):
    qs = weekly_quiz(items)
    week = NOW.strftime("%G-%V")
    body = f"""<main class="article"><p class="meta up d1">Haftanın testi · {NOW.isocalendar()[1]}. hafta</p><h1 class="up d2">Kaçını bilirsin?</h1>
<p class="lead up d3">{len(qs)} soru.</p>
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


def build_saved(items=(), events=()):
    pool = "".join(card(d, "", events) for d in items)
    body = f"""<main class="wide"><h1 class="up d1">Kaydettiklerim</h1>
<p class="up d2 saved-empty">Henüz bir konu kaydetmedin. Bir konunun sayfasında <b>Kaydet</b>'e dokun, burada dursun.</p>
<div class="grid saved-grid"></div>
<section class="readsec" hidden><h2>Okuduklarım <small></small></h2><div class="grid read-grid"></div></section>
<section class="startsec" hidden><h2>Buradan başla</h2><div class="grid start-grid"></div></section>
<template id="pool">{pool}</template></main>"""
    return page("Kaydettiklerim | Dünya Tutanağı", body, "Kaydettiğin konular.", path="kaydettiklerim.html")


def main():
    items, events = load(), load_today_events()
    soon = load_soon(items)
    if OUT_KONU.exists():
        shutil.rmtree(OUT_KONU)
    OUT_KONU.mkdir()
    for d in items:
        (OUT_KONU / f"{d['id']}.html").write_text(build_konu(d, items, events), encoding="utf-8")
    (ROOT / "index.html").write_text(build_index(items, events, soon), encoding="utf-8")
    (ROOT / "harita.html").write_text(build_map(items), encoding="utf-8")
    (ROOT / "zaman.html").write_text(build_timeline(items, events), encoding="utf-8")
    (ROOT / "tarihte-bugun.html").write_text(build_today(events, items), encoding="utf-8")
    (ROOT / "haftanin-testi.html").write_text(build_weekly(items), encoding="utf-8")
    (ROOT / "kaydettiklerim.html").write_text(build_saved(items, events), encoding="utf-8")
    build_misc(items)
    print(f"{len(items)} konu, {len(events)} tarihte bugün olayı üretildi")


if __name__ == "__main__":
    main()
