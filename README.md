# dunyatutanagi.github.io

Dünya Tutanağı'nın sitesi. Her konu `data/konular/<id>.json` dosyasında durur; `python tools/build.py` ana sayfayı, konu sayfalarını, haritayı ve zaman çizelgesini üretir. `data/` değişince GitHub Actions siteyi kendisi yeniden üretir.

Ayrıca `data/tarihte_bugun.txt` (her satır `AA-GG|yıl|olay|Vikipedi arama terimi`, MÖ için eksi yıl) ve `data/yakinda.json` (sıradaki konular) okunur. Site her gün 00:05 İstanbul'da kendiliğinden yeniden üretilir (Tarihte bugün ve Haftanın testi).

`gizlilik.html` elle yazılmıştır ve Google OAuth onayına bağlıdır: adresi değişmemeli.

## Konu kaydı alanları

| Alan | Açıklama |
|---|---|
| id, title, topic, series, category | Kimlik, başlık, konu, seri, tür (filtre için) |
| date | Yayın tarihi (YYYY-AA-GG), sıralama için |
| year, year_label | Zaman çizelgesi yılı (MÖ için eksi sayı) ve kısa not |
| place, lat, lon | Harita noktası (yoksa boş bırak) |
| summary, article[], key_facts[] | Tek cümle özet, paragraflar, kısa bilgiler |
| images[] | `{src, alt, caption}`; dosyalar `img/<id>/` altında |
| youtube_id, instagram_url | Video bağlantıları |
| sources[] | `{title, url}` |
| quiz[] | `{q, options[], answer (0'dan), explain}` |
| video | (isteğe bağlı) `video/<id>.mp4`, YouTube kimliği yoksa sitede oynatılır |
