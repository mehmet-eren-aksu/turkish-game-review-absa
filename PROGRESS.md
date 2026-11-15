# İlerleme

## Şu an
Aşama 3 — etiketleme. Şema onaylandı (`plan/taxonomy.md`). Fable 1. partiyi etiketledi: 100 / 1.400. Altın set hazır: 140 puzzle + 100 Okey (`data/samples/gold_pool.jsonl`).

## Sıradaki adım
Yeni kota penceresinde önce `tools/label_gold.html` yazılacak (Eren'in altın seti etiketleme aracı; Fable etiketlerini göstermez). Sonra `/etiketle` ile etiket partilerine devam edilecek: kalan 13 parti (1.300 yorum), Fable için son gün 16 Kasım. Her partiden önce ve sonra kota ölçülüp buraya kaydedilecek; 5 saatlik limit %88'e ulaşınca yeni parti başlatılmayacak.

## Aşamalar
- [x] 0 Kurulum
- [x] 1 Veri toplama ve temizlik
- [x] 2 Kategori şeması (Fable) → Eren onayı
- [ ] 3 Örneklem + Fable etiketleri + Eren'in altın seti
- [ ] 4 Eğitim (baseline + BERTurk)
- [ ] 5 Değerlendirme
- [ ] 6 Analiz
- [ ] 7 Okey genelleme testi
- [ ] 8 Pano + README + yayın

## Notlar
- Fable 5.2 ile yapılacak işler (1–4'ün kodu, 2, 3) 16 Kasım'a kadar bitmeli. Öncelik bunlarda.

- 15 Kasım 2026: oyun listesi 7 puzzle oyununa çıktı (Color Block Jam / Rollic eklendi). Fable havuzu oyun başına 200 (toplam 1.400), altın set oyun başına 20 puzzle (toplam 140) + 100 Okey. Stüdyo toplamlarında her oyun eşit ağırlıkta.
- 15 Kasım 2026 kararları: Match Factory çıkarıldı (mağazada 75 Türkçe yorum), yerine Toy Blast (`net.peakgames.amy`, onaylandı). Keşif örneklemi Fable havuzunun içinden seçilecek ve şema onayından sonra etiketlenecek. Fable havuzu = min(200, altın set sonrası kalan). Panoda oyun başına n ve güven aralığı gösterilecek. Taslak şemaya `yaniltici_reklam` aday olarak eklendi.
- Temiz yorum sayıları (15 Kasım 2026, `data/aggregates/clean_counts.json`; temiz satır / tekil metin): Royal Match 12.741 / 12.272 · Royal Kingdom 3.450 / 3.368 · Toon Blast 10.058 / 9.187 · Toy Blast 11.731 / 10.872 · Pixel Flow 257 / 257 · Magic Sort 415 / 410 · Color Block Jam 712 / 710 · 101 Okey Plus 20.488 / 20.145 (30.000 tavanına takıldı).
- Tekilleştirme kuralı değişti: aynı metinli farklı `review_id`'li yorumlar veride kalıyor (`dup_text_group`), örneklemlerde metin başına tek yorum. 539 metin birden fazla oyunda geçiyor.
- Örneklem (`src/sample.py`, seed=42, sayılar `data/aggregates/sample_counts.json`): altın set 7 × 20 = 140, Fable havuzu 7 × 200 = 1.400, keşif örneklemi 7 × 57 = 399 (havuzun içinden). Pixel Flow ve Magic Sort'ta yorum az olduğu için havuz yıldızlara tam dengeli değil. Okey altın seti (100) henüz ayrılmadı.
- Dil filtresi düzeltildi: Azerbaycanca sanılan kısa/yazım hatalı Türkçe yorumlar artık tutuluyor (kural `plan/plan.md` Aşama 1'de).
- country parametresi (tr, de, nl, at, us) sonucu değiştirmiyor: beş mağaza da birebir aynı review_id'leri döndürdü. Yorum listesini `lang` belirliyor.
- Şema (15 Kasım 2026): 10 üst kategori + `diger`. `genel` sadece başka konu yoksa yazılır; ödeme işlemi sorunları ve ilerleme kaybı `hesap_destek`te; internetsiz oynanamama `teknik`/`cevrimdisi`.
- Fable havuzunun sırası karıştırıldı (seed=42), böylece her 100'lük parti bütün oyunları içeriyor. Parti aracı: `src/label_batch.py` (yıldızı göstermez).
- Kota (1. partiden sonra, 15 Kasım 2026): 5 saatlik limit %85, haftalık (tüm modeller) %61, haftalık Fable %32. Partinin tek başına ne kadar harcadığı ölçülmedi (öncesinde ölçüm alınmamıştı).

## Oturum günlüğü
(her oturum sonunda: tarih — ne yapıldı — sorunlar)
- 15 Kasım 2026 — Kurulum; 8 oyunun çekimi ve temizliği (Match Factory çıktı, Toy Blast girdi); tekilleştirme ve dil filtresi düzeltmeleri; altın set (140 puzzle + 100 Okey) ve Fable havuzu (1.400); şema onayı; Fable 1. parti (100 / 1.400). Sorunlar: dört oyunda Türkçe yorum az (Pixel Flow 257, Magic Sort 415, Color Block Jam 712); 5 saatlik kota %85'e ulaştığı için etiketleme 1. partide durdu.

## Kota günlüğü
5 saatlik limit %88 olunca yeni parti başlatılmaz. Ölçüm: partiden hemen önce ve sonra.

| Tarih | İş | 5 sa önce | 5 sa sonra | Haftalık tüm | Haftalık Fable |
|---|---|---|---|---|---|
| 15 Kas 23:35 | Parti 2 | %8 | %8 (sayaç gecikmeli güncelleniyor) | %46 | %2 |
| 15 Kas 23:40 | Parti 3 | %8 | %15 (parti 2 ve 3 birlikte: +7) | %47 | %4 |
| 15 Kas 23:46 | Parti 4 | %15 | %15 (sayaç henüz güncellenmedi) | %47 | %4 |
| 15 Kas 23:52 | Parti 5 | %15 | %20 (parti 4 ve 5 birlikte: +5) | %48 | %6 |
| 15 Kas 23:58 | Parti 6 | %20 | %20 (sayaç henüz güncellenmedi) | %48 | %6 |
| 16 Kas 00:04 | Parti 7 | %20 | %26 (parti 6 ve 7 birlikte: +6) | %49 | %7 |
| 16 Kas 00:10 | Parti 8 | %26 | %26 (sayaç henüz güncellenmedi) | %49 | %7 |
| 16 Kas 00:16 | Parti 9 | %26 | %31 (parti 8 ve 9 birlikte: +5) | %49 | %9 |
| 16 Kas 00:22 | Parti 10 | %31 | %31 (sayaç henüz güncellenmedi) | %49 | %9 |
| 16 Kas 00:28 | Parti 11 | %31 | %37 (parti 10 ve 11 birlikte: +6) | %50 | %10 |
| 16 Kas 00:34 | Parti 12 | %37 | %37 (sayaç henüz güncellenmedi) | %50 | %10 |
| 16 Kas 00:40 | Parti 13 | %37 | %42 (parti 12 ve 13 birlikte: +5) | %51 | %11 |
| 16 Kas 00:46 | Parti 14 (son) | %42 | %42 (sayaç henüz güncellenmedi) | %51 | %11 |
