# Proje planı

Fable gerektiren işler: Aşama 1–4'ün kodunu yazmak, Aşama 2 (şema), Aşama 3 (Fable etiketleri). Geri kalanı Fable'sız ilerleyebilir.

## Oyunlar
- Ana analiz (7 puzzle oyunu): Royal Match, Royal Kingdom (Dream Games) · Toon Blast, Toy Blast (Peak) · Pixel Flow (Loom Games) · Magic Sort (Grand Games) · Color Block Jam (Rollic).
- Match Factory (Peak) çıkarıldı: mağazada sadece 75 Türkçe yorumu var (39 temiz). Yerine Toy Blast alındı.
- Genelleme testi: 101 Okey Plus.
- Seçim kriteri: Pocket Gamer'ın Ekim 2026 listesinde, 2026'da IAP gelirine göre en büyük 5 Türk stüdyosunun en çok kazanan puzzle oyunları.

## Aşama 0 — Kurulum
Klasör yapısı, `.venv`, `requirements.txt`, git, ilk commit.

## Aşama 1 — Veri toplama ve temizlik
- Kütüphane: `google-play-scraper` (Python). `lang="tr"`, `country="tr"`, `sort=NEWEST`.
- Tutulacak alanlar: reviewId, content, score, thumbsUpCount, at, reviewCreatedVersion, appVersion, replyContent var mı (bool). userName TUTULMAZ.
- Önce sayım: her oyundan en fazla 3.000 yorum çek ve Türkçe yorum yoğunluğunu raporla. Temizlik sonrası 2.000'in altında kalan oyun için Eren'e sor.
- Tam çekim: oyun başına tavan en yeni 30.000 yorum.
- `country` parametresi yorum listesini değiştirmez (tr, de, nl, at, us ile denendi: aynı review_id'ler). Listeyi `lang` belirler; sadece `country="tr"` çekilir.
- Temizlik: `review_id`'ye göre her zaman tekilleştir; 4 kelimeden kısa veya sadece emoji olan yorumları at; Türkçe olmayanları at.
- Aynı metinli ama farklı `review_id`'li yorumlar ayrı yorumlardır, analiz verisinde KALIR ve `dup_text_group` alanıyla işaretlenir (aynı değer = aynı metin, oyunlar arasında da). Altın set, Fable havuzu ve eğitim verisinde her metin grubundan sadece bir yorum bulunur; aynı metin hem eğitimde hem testte bulunmaz.
- Dil tespiti: lingua. Azerbaycanca sanılan yorum, Türkçe olasılığı ≥ 0,20 ise ve içinde ə, q, x harfi yoksa Türkçe sayılıp tutulur (kısa ve yazım hatalı Türkçe yorumlar yanlışlıkla atılmasın diye).
- Çıktı: `data/clean/{game}.parquet` ve oyun başına sayıların tablosu.

## Aşama 2 — Kategori şeması (Fable)
- Keşif örneklemi Fable havuzunun İÇİNDEN seçilir (havuz Aşama 3'teki kurala göre önce kurulur): her puzzle oyunundan yıldızlara dengeli dağıtılmış ~57 yorum, toplam ~400. Altın set yorumları keşif örneklemine girmez.
- Şema onaylandıktan sonra keşif örneklemindeki yorumlar da onaylı şemayla etiketlenir (Aşama 3); yani havuzun dışında ek yorum harcanmaz.
- Fable `plan/taxonomy_draft.md`'den başlar, gerçek yorumlara göre ekler, birleştirir ya da çıkarır.
- Her üst kategori için: id, tanım, ait olduğu ve olmadığı durumlar (sınır kuralı), 2 kısa anonim örnek (gerçek alıntı değil, açıklama).
- Hedef 8–10 üst kategori. Az görülen kategori, ayrı tutulacak kadar önemli değilse birleştirilir.
- Eren onaylar → `plan/taxonomy.md`.

## Aşama 3 — Örneklem ve etiketleme
- ÖNCE altın set ayrılır: her puzzle oyununda önce 20 yorum (toplam 140) + 100 Okey yorumu → `data/samples/gold_pool.jsonl`. Bu yorumlar Fable havuzuna girmez. Okey altın seti de yıldızlara dengelidir (her yıldızdan 20) ve Fable havuzundaki hiçbir metni içermez.
- Fable havuzu: oyun başına min(200, altın set ayrıldıktan sonra kalan yorum sayısı) (en fazla 1.400), yıldızlara ve zamana göre tabakalı → `data/samples/fable_pool.jsonl`. Keşif örneklemi (Aşama 2) bu havuzun parçasıdır.
- Örnekleme (`src/sample.py`, seed=42): altın set ve havuz yıldızlara dengeli, her yıldızın içinde zaman çeyreklerine dengeli seçilir; bir tabaka biterse eksik diğerlerinden tamamlanır. Her metin grubundan tek yorum alınır; altın setteki bir metin hiçbir oyunun Fable havuzuna giremez.
- Fable 100'erli partilerle etiketler (`/etiketle`). 1. partiden sonra kota tüketimine bakılır; kota izin verirse oyun başına 400'e çıkılır.
- Kota kuralı: her partiden önce ve sonra kota ölçülür ve `PROGRESS.md`'ye kaydedilir. 5 saatlik limit %88'e ulaşınca yeni parti başlatılmaz, oturum `/kapanis` ile kapatılır.
- Eren altın seti `tools/label_gold.html` ile etiketler (Fable etiketlerini göstermez).
- Etiket satırı formatı (JSONL, metin YOK):
  `{"review_id": "...", "game": "royal_match", "labels": [{"cat": "teknik", "pol": "sikayet", "sub": "cokme"}], "labeler": "fable-5.2", "batch": 1}`
  `sub` isteğe bağlıdır. Fable emin olmadığı satıra `"unsure": true` ekler. Parti hazırlama ve doğrulama: `src/label_batch.py`.
  Hiçbir kategoriye uymuyorsa: `"labels": [{"cat": "diger", "pol": "sikayet"}]` gibi `diger` kullanılır.
- Dosyalar: `data/labels/fable_labels.jsonl`, `data/labels/gold_puzzle.jsonl`, `data/labels/gold_okey.jsonl`.

## Aşama 4 — Eğitim
- Fable etiketleri %80 eğitim / %20 doğrulama (seed=42).
- Hedef: üst kategori × yön kombinasyonları üzerinde multi-label sınıflandırma (eğitimde 15'ten az örneği olan kombinasyonlar `diger`e katlanır).
- Baseline: TF-IDF + lojistik regresyon (one-vs-rest).
- Ana model: `dbmdz/bert-base-turkish-cased`, multi-label başlık, MPS. Etiket başına eşik değeri doğrulama setinde ayarlanır.

## Aşama 5 — Değerlendirme (altın sette)
- Üç ölçüm: Fable vs Eren (öğretmenin doğruluğu) · BERTurk vs Eren (öğrencinin doğruluğu) · BERTurk vs Fable (distillation kaybı). Baseline da raporlanır.
- Metrikler: etiket başına F1, micro-F1, macro-F1. Altın set küçük olduğu için bootstrap ile %95 güven aralığı verilir.

## Aşama 6 — Analiz
- Model tüm temiz yorumları etiketler.
- Güncellik ağırlığı: `w = 0.5 ** (yaş_gün / yarılanma_gün)`, varsayılan yarılanma 180 gün. Panoda kaydırıcıyla değiştirilebilir.
- Opsiyonel (varsayılan kapalı): faydalı oy çarpanı `× (1 + ln(1 + thumbsUp))`.
- Ağırlık eğitimde KULLANILMAZ. Aylık trend grafikleri ağırlıksız çizilir.
- Stüdyo toplamları: her oyun eşit ağırlıkta sayılır. Önce oyun başına kategori oranları hesaplanır, stüdyo değeri bu oranların düz ortalamasıdır; yorum sayısı çok olan oyun stüdyo toplamına baskın gelmez. Tek oyunlu stüdyoda stüdyo değeri o oyunun değeridir.
- Sorular: Dream ve Peak oyuncuları nelerden farklı şikâyet ediyor? Hangi sürümden sonra hangi şikâyet arttı? 1 yıldızlı yorumların arkasında hangi kategoriler var?
- Çıktı: `data/aggregates/*.json` (sadece toplu sayılar). Her oran için oyunun örneklem büyüklüğü (n) ve %95 güven aralığı da yazılır.
- Karşılaştırmalar yalnızca Android içindir: veri Google Play'den gelir, iOS yorumu yoktur. Her karşılaştırmada bu belirtilir.
- Uygulama: `src/infer.py` (tahminler `data/predictions/`, git dışı) → `src/aggregate.py`. Güncellik ağırlığı ay bazında uygulanır (yaş ay ortasından ölçülür), böylece pano her yarılanma değeri için tarayıcıda yeniden hesaplayabilir. Ağırlıklı oranların güven aralığı etkin örneklemle (Σw)² / Σw² hesaplanır (Wilson).

## Aşama 7 — Genelleme testi
BERTurk'ü Okey altın setinde ölç. F1 ne kadar düşüyor, hangi kategoriler çöküyor? Kısa hata analizi yaz.

## Aşama 8 — Pano ve yayın
- `docs/index.html` statik pano, veriyi `docs/data/dashboard.js`'den okur (JSON içeriği bir `.js` dosyasına sarılı; böylece pano dosyaya çift tıklayınca da açılır). Ham metin yok.
- Pano bölümleri: (1) oyun/stüdyo seçici + kategori dağılımı (şikâyet/övgü/istek renkli) + yarılanma kaydırıcısı, (2) Dream vs Peak yan yana, (3) aylık trend + sürüm işaretleri, (4) yıldız × kategori, (5) model karnesi (Fable/BERTurk/baseline + Okey testi).
- Panoda her oyunun örneklem büyüklüğü (n) ve oranların %95 güven aralığı gösterilir. Az yorumlu oyunların (ör. Pixel Flow, Magic Sort) sonuçlarının daha belirsiz olduğu bu sayede görünür.
- README'de belirtilecek notlar (yöntem ve sınırlılıklar bölümüne):
  - Analiz 4 kelime ve üzeri yorumlarla yapıldı; daha kısa yorumlar ("güzel oyun" gibi) kapsam dışı.
  - Altın set rastgele değil, yıldızlara dengeli seçildi (her yıldızdan eşit sayıda); bu yüzden altın setteki kategori dağılımı gerçek dağılımı yansıtmaz.
  - Eğitim verisi uzun bir döneme yayıldığı için model yeni çıkan konuları (ör. sohbetin kapatılması) yanlış sınıflayabiliyor; güncel dönem için 533 yorumluk Fable denetimi referans alındı (`data/aggregates/audit_natural.json`).
- README: en üstte tek cümlelik özet, 3 ana sayı, pano linki, yöntem, sınırlılıklar.
