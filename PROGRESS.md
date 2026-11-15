# İlerleme

## Şu an
Aşama 1 — veri toplama. 8 oyundan 7'sinin tam çekimi ve temizliği bitti (`data/clean/{game}.parquet`). Toy Blast'ın sadece sayım çekimi yapıldı (3.000 tavanına takıldı).

## Sıradaki adım
Aşama 1'i kapat: Toy Blast için tam çekim (tavan 30.000) + temizlik. Sonra Aşama 3'ün örneklem adımı (altın set 20/oyun → Fable havuzu min(200, kalan)) ve Aşama 2 (keşif örneklemi havuzun içinden).

## Aşamalar
- [x] 0 Kurulum
- [ ] 1 Veri toplama ve temizlik
- [ ] 2 Kategori şeması (Fable) → Eren onayı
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
- Temiz yorum sayıları (15 Kasım 2026, `data/aggregates/clean_counts.json`): Royal Match 12.272 · Royal Kingdom 3.368 · Toon Blast 9.187 · Pixel Flow 257 · Magic Sort 410 · Color Block Jam 710 · 101 Okey Plus 20.145 (30.000 tavanına takıldı). Toy Blast: sayım çekiminde 3.000 hamdan 1.727 temiz, tam çekim yapılmadı.
- Dil filtresi düzeltildi: Azerbaycanca sanılan kısa/yazım hatalı Türkçe yorumlar artık tutuluyor (kural `plan/plan.md` Aşama 1'de).
- country parametresi (tr, de, nl, at, us) sonucu değiştirmiyor: beş mağaza da birebir aynı review_id'leri döndürdü. Yorum listesini `lang` belirliyor.

## Oturum günlüğü
(her oturum sonunda: tarih — ne yapıldı — sorunlar)
