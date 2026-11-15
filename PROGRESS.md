# İlerleme

## Şu an
Aşama 8 — pano v1 hazır (`docs/index.html`). BERTurk tam eğitildi, tüm temiz yorumlar (59.852) modelle etiketlendi, Aşama 6 toplu sayıları üretildi, değerlendirme script'i yazıldı. Eksikler: Eren'in altın seti, Fable'ın altın set etiketleri, README. 04:30 için 1. yükseltme çalışması zamanlandı (`tools/night.sh`).

## Sıradaki adım
1. Eren altın seti etiketler: `tools/label_gold.html` → `data/samples/gold_pool.jsonl` → "Dışa aktar" → dosyalar `data/labels/` altına.
2. Öğretmen doğruluğu (Fable vs Eren) için Fable'ın 240 altın set yorumunu da etiketlemesi gerekiyor (`data/labels/fable_gold.jsonl`, Eren'in etiketlerini görmeden, eğitime girmeden). Eren onayladı (16 Kasım 2026); 04:30 gece çalışmasının ilk işi olarak eklendi. Fable için son gün 16 Kasım.
3. Altın set gelince tek komut: `.venv/bin/python src/evaluate.py` (Aşama 5 ve 7), sonra `.venv/bin/python src/aggregate.py` (pano karnesi güncellenir).
4. Gece çalışması (04:30) bittiyse sonucunu kontrol et: `logs/night.log`, `git log`. Yeni modelle `src/infer.py` ve `src/aggregate.py` yeniden çalıştırılmalı.
5. README (Aşama 8).

## Aşamalar
- [x] 0 Kurulum
- [x] 1 Veri toplama ve temizlik
- [x] 2 Kategori şeması (Fable) → Eren onayı
- [ ] 3 Örneklem + Fable etiketleri + Eren'in altın seti
- [x] 4 Eğitim (baseline + BERTurk)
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
- Fable etiketleri (15 Kasım 2026): 1.400 yorum, oyun başına 200, 14 parti, 66'sı `unsure`. Kategori toplamları: teknik 322 · oynanis_icerik 295 · reklam 282 · zorluk_adalet 240 · monetizasyon 193 · genel 132 · hesap_destek 89 · yaniltici_reklam 74 · etkinlik_sosyal 61 · can_enerji 50 · diger 20.
- Aşama 4 (15 Kasım 2026, sadece doğrulama seti, 1.120 eğitim / 280 doğrulama, 14 sınıf): baseline TF-IDF + lojistik regresyon micro-F1 0,65, macro-F1 0,49 (`data/aggregates/model_baseline.json`). BERTurk 1 epoch denemesi: MPS, epoch 55 sn, bellek yaklaşık 4,5 GB, çıkarım 58 yorum/sn, micro-F1 0,31 (tek epoch, eğitim yetersiz; `model_berturk_trial.json`). Tam BERTurk eğitimi yapılmadı.
- Oturumda çalışan Claude Code `logs/claude.lock` dosyasını tutar (pid); zamanlanmış `claude -p` çalışmaları bu kilit varken başlamaz. `/kapanis`'ta kilit silinir.
- BERTurk tam eğitimi (16 Kasım 2026): en fazla 10 epoch, doğrulama macro-F1 ile erken durdurma (en iyi epoch 7 / 9), 1.120 eğitim yorumu. Doğrulama seti (280 yorum, referans Fable, iyimser): BERTurk micro-F1 0,75 [0,71–0,79], macro-F1 0,64 [0,58–0,69]; baseline micro-F1 0,66 [0,62–0,70], macro-F1 0,52 [0,46–0,58]. Eşikler doğrulama setinde ayarlandı; doğrulamada 10'dan az örneği olan sınıflarda 0,5 bırakıldı.
- Doğrulama seti donduruldu: `data/labels/val_ids.json` (280 id). Sonradan etiketlenen her yorum eğitime girer.
- Aşama 6: `src/infer.py` 59.852 yorumu 4,5 dakikada etiketledi (`data/predictions/`, git dışı). `src/aggregate.py` toplu sayıları ve `docs/data/dashboard.js`'i üretir. Veri yalnızca Android.
- `claude -p` ile çalışan zamanlanmış oturumda kota ölçme aracı büyük olasılıkla yok (ölçüm aracı masaüstü uygulamasına ait). Ölçülen maliyet: bu uzun oturumda etiket partisi başına 5 saatlik kotanın yaklaşık %3'ü; 1. yükseltme yaklaşık 13 parti (1.226 yeni yorum).

## Oturum günlüğü
(her oturum sonunda: tarih — ne yapıldı — sorunlar)
- 15 Kasım 2026 — Kurulum; 8 oyunun çekimi ve temizliği (Match Factory çıktı, Toy Blast girdi); tekilleştirme ve dil filtresi düzeltmeleri; altın set (140 puzzle + 100 Okey) ve Fable havuzu (1.400); şema onayı; Fable 1. parti (100 / 1.400). Sorunlar: dört oyunda Türkçe yorum az (Pixel Flow 257, Magic Sort 415, Color Block Jam 712); 5 saatlik kota %85'e ulaştığı için etiketleme 1. partide durdu.
- 15 Kasım 2026 — Gece script'i iptal edildi; `tools/label_gold.html` yazıldı; Fable partileri 2–14 (1.400 / 1.400 bitti); Aşama 4 kodu, baseline tam çalışma ve BERTurk 1 epoch denemesi. Sorunlar: kota sayacı gecikmeli güncellendiği için parti başına harcama ancak ikişer parti halinde ölçülebildi (parti başına yaklaşık %3).
- 16 Kasım 2026 — BERTurk tam eğitim; tüm yorumların model etiketlemesi; Aşama 6 toplu sayıları; pano v1; değerlendirme script'i (doğrulama setiyle ve sahte altın dosyalarıyla denendi); 04:30 gece çalışması kuruldu. Sorunlar: 5 saatlik kota %92'ye çıktı, %88 sınırı aşıldı (sayaç gecikmeli, ara ölçüm alınmadı).

## Kota günlüğü
5 saatlik limit %88 olunca yeni parti başlatılmaz. Ölçüm: partiden hemen önce ve sonra.

| Tarih | İş | 5 sa önce | 5 sa sonra | Haftalık tüm | Haftalık Fable |
|---|---|---|---|---|---|
| 15 Kas, 23:30–23:44 arası | Parti 2 | %8 | %8 (sayaç gecikmeli güncelleniyor) | %46 | %2 |
| 15 Kas, 23:30–23:44 arası | Parti 3 | %8 | %15 (parti 2 ve 3 birlikte: +7) | %47 | %4 |
| 15 Kas, 23:30–23:44 arası | Parti 4 | %15 | %15 (sayaç henüz güncellenmedi) | %47 | %4 |
| 15 Kas, 23:30–23:44 arası | Parti 5 | %15 | %20 (parti 4 ve 5 birlikte: +5) | %48 | %6 |
| 15 Kas, 23:30–23:44 arası | Parti 6 | %20 | %20 (sayaç henüz güncellenmedi) | %48 | %6 |
| 15 Kas, 23:30–23:44 arası | Parti 7 | %20 | %26 (parti 6 ve 7 birlikte: +6) | %49 | %7 |
| 15 Kas, 23:30–23:44 arası | Parti 8 | %26 | %26 (sayaç henüz güncellenmedi) | %49 | %7 |
| 15 Kas, 23:30–23:44 arası | Parti 9 | %26 | %31 (parti 8 ve 9 birlikte: +5) | %49 | %9 |
| 15 Kas, 23:30–23:44 arası | Parti 10 | %31 | %31 (sayaç henüz güncellenmedi) | %49 | %9 |
| 15 Kas, 23:30–23:44 arası | Parti 11 | %31 | %37 (parti 10 ve 11 birlikte: +6) | %50 | %10 |
| 15 Kas, 23:30–23:44 arası | Parti 12 | %37 | %37 (sayaç henüz güncellenmedi) | %50 | %10 |
| 15 Kas, 23:30–23:44 arası | Parti 13 | %37 | %42 (parti 12 ve 13 birlikte: +5) | %51 | %11 |
| 15 Kas, 23:30–23:44 arası | Parti 14 (son) | %42 | %42 (sayaç henüz güncellenmedi) | %51 | %11 |
| 15 Kas, 23:30–23:44 arası | Aşama 4 (kod, baseline, BERTurk denemesi) | %42 | %50 | %52 | %14 |
| 16 Kas, 00:08 | BERTurk tam eğitim, Aşama 6, pano v1, değerlendirme script'i | %50 | %92 (sınır aşıldı) | %57 | %24 |
