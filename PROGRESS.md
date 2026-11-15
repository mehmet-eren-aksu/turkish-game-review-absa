# İlerleme

## Şu an
Aşama 1 — veri toplama. App id'ler onaylandı, sayım çekimi yapıldı. Yorum sayısı az olan oyunlar için Eren'in kararı bekleniyor.

## Sıradaki adım
Aşama 1: Eren az yorumlu oyunlar (Match Factory, Pixel Flow, Magic Sort, Color Block Jam) için karar verir → tam çekim (tavan 30.000) → `data/clean/{game}.parquet`.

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
- Sayım çekimi (15 Kasım 2026, lang=tr, tavan 3.000; sayılar `data/aggregates/scrape_counts.json`): temiz yorum → Royal Match 2.075, Royal Kingdom 1.951, Toon Blast 1.656, 101 Okey Plus 2.175 (dördü de 3.000 tavanına takıldı, daha fazlası var). Match Factory 39, Pixel Flow 257, Magic Sort 408, Color Block Jam 707 (bunlarda mağazadaki Türkçe yorumların tamamı çekildi).
- country parametresi (tr, de, nl, at, us) sonucu değiştirmiyor: beş mağaza da birebir aynı review_id'leri döndürdü. Yorum listesini `lang` belirliyor.

## Oturum günlüğü
(her oturum sonunda: tarih — ne yapıldı — sorunlar)
