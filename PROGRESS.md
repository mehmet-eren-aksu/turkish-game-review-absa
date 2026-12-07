# İlerleme

## Şu an
Aşama 8 — Eren'in altın seti geldi (`data/labels/gold_puzzle.jsonl` 140, `gold_okey.jsonl` 100) ve değerlendirildi (`data/aggregates/evaluation.json`); pano karnesi artık Eren'e göre skorları gösteriyor. README yazıldı (`README.md`). Fable havuzu 2.626 yorum, BERTurk 2.346 eğitim yorumuyla eğitildi, 59.852 temiz yorum modelle etiketli. Denetim seti (`data/labels/fable_audit.jsonl`, 533 yorum) eğitime KATILMAZ, bağımsız test olarak kalır. Bilinen sınır: model son dönemde çıkan konuları (sohbetin kapatılması) teknik sayıyor. Eksik: yayın (depo şu an herkese kapalı, GitHub Pages adresi 404).

## Sıradaki adım
1. Yayın (Eren'in kararı): depo herkese açık yapılır (ya da GitHub Pro ile özel depoda Pages açılır), Settings → Pages → Branch `main`, klasör `/docs`. Pano adresi README'de: https://mehmet-eren-aksu.github.io/turkish-game-review-absa/
2. Karar bekleyen: modelin son dönem hatasını düzeltmek için son dönemden yaklaşık 300 yeni yorum etiketleyip yeniden eğitmek (denetim seti test olarak kalır). Yapılırsa `evaluate.py`, `infer.py`, `audit.py`, `aggregate.py` yeniden çalışır.
3. Kalan öneriler: Pixel Flow ve Magic Sort'ta model yerine Fable etiketlerini göstermek; az örnekli sınıfları panoda birleştirmek; 3 seed ile eğitim. Genel kontrolün orta/küçük bulguları Oturum günlüğü'nün sonunda.

## Aşamalar
- [x] 0 Kurulum
- [x] 1 Veri toplama ve temizlik
- [x] 2 Kategori şeması (Fable) → Eren onayı
- [x] 3 Örneklem + Fable etiketleri + Eren'in altın seti
- [x] 4 Eğitim (baseline + BERTurk)
- [x] 5 Değerlendirme
- [x] 6 Analiz
- [x] 7 Okey genelleme testi
- [ ] 8 Pano + README (bitti) + yayın (bekleniyor)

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
- Fable altın set etiketleri (16 Kasım 2026, gece çalışması): 240 yorum (140 puzzle + 100 Okey), sadece metne bakılarak, Eren'in etiketleri okunmadan; 33'ü `unsure`. `src/label_batch.py ... --gold` ile yazıldı; dosya eğitime girmez, yalnızca `src/evaluate.py` okur.
- 1. yükseltme (16 Kasım 2026): `src/extend_pool.py` havuzu oyun başına 400'e çıkardı (sayılar `data/aggregates/pool_upgrade1_counts.json`): Royal Match, Royal Kingdom, Toon Blast, Toy Blast, Color Block Jam 400 · Magic Sort 389 · Pixel Flow 237 (bu ikisinde kullanılmamış yorum kalmadı). 1.226 yeni yorum, partiler 15–27, 158'i `unsure`. Eski havuzun kopyası: `data/samples/fable_pool_before_upgrade1.jsonl` (silmeden önce Eren'e sor). Kategori toplamları (2.626 yorum): teknik 570 · reklam 528 · oynanis_icerik 508 · zorluk_adalet 471 · monetizasyon 345 · genel 265 · yaniltici_reklam 156 · hesap_destek 148 · etkinlik_sosyal 121 · can_enerji 106 · diger 45.
- Eğitim seti büyüyünce sınıf sayısı 14'ten 21'e çıktı (eğitimde en az 15 örneği olan çiftler). Yeni sınıfların çoğunun doğrulama setinde 0–3 örneği var; bu yüzden 21 sınıflı macro-F1 eski 14 sınıflı macro-F1 ile karşılaştırılamaz. Karşılaştırma için "doğrulamada en az 10 örneği olan sınıfların macro-F1'i" de raporlanıyor.
- Yeni BERTurk (16 Kasım 2026, 2.346 eğitim / 280 doğrulama, 21 sınıf, en iyi epoch 9 / 10, referans Fable, iyimser): micro-F1 0,81 [0,77–0,84], macro-F1 0,59 [0,52–0,67]; baseline micro-F1 0,72 [0,68–0,76], macro-F1 0,53 [0,44–0,59] (`evaluation_val.json`).
- Öğrenme eğrisi (`src/learning_curve.py` → `data/aggregates/learning_curve.json`, panoda Model karnesi altında; aynı doğrulama seti, aynı 21 sınıf, 0,5 eşiği; micro-F1 / en az 10 örnekli sınıfların macro-F1'i): 350 → 0,56 / 0,49 · 700 → 0,67 / 0,64 · 1.120 → 0,73 / 0,69 · 2.346 → 0,80 / 0,77. Eğri hâlâ yükseliyor; daha fazla etiket büyük olasılıkla yine kazandırır. Uyarılar: küçük noktalar 10 epoch'ta daha az adım attı ve hâlâ iyileşiyordu (350'de en iyi epoch 10 / 10), yani küçük noktalar biraz düşük ölçülmüş olabilir; her nokta tek seed (42) ile tek kez eğitildi; 280 yorumda ±0,04 civarı fark gürültü sayılır.
- Gece çalışmasında (`claude -p`) kota ölçme aracı yoktu: parti öncesi/sonrası ölçüm alınamadı, %88 kuralı ölçülerek uygulanamadı. Çalışma kesintisiz tamamlandı.
- 2. yükseltme, Fable'ın tutarlılığı (16 Kasım 2026): 200 yorum (oyunlara dengeli, seed=42) yalıtılmış ayrı bir `claude -p` süreciyle yeniden etiketlendi (`data/labels/fable_relabel.jsonl`). İki tur arası: kategori+yön tam eşleşme %87, birleşik Cohen's kappa 0,93; en düşük kappa `genel/sikayet` 0,72, `diger/ovgu` ve `oynanis_icerik/istek` 0,75, `etkinlik_sosyal/sikayet` 0,77. Ayrıntı: `data/aggregates/fable_consistency.json`, kod: `src/consistency.py`.

- Altın set sonuçları (7 Aralık 2026, `src/evaluate.py` → `data/aggregates/evaluation.json`; referans Eren; 95% bootstrap aralığı). Puzzle (140 yorum): Fable–Eren micro-F1 0,729 [0,670–0,786], macro-F1 0,629 [0,516–0,696] · BERTurk–Eren 0,660 [0,607–0,714] / 0,514 [0,415–0,577] · baseline–Eren 0,590 [0,528–0,648] / 0,397 [0,321–0,487] · BERTurk–Fable 0,786 / 0,639. Distillation kaybı (Fable–Eren eksi BERTurk–Eren): micro 0,069 [0,023–0,114], macro 0,115 [0,033–0,183]. Eren'in 186 etiketinin 6'sı model sınıfları dışında (`diger` sayıldı). Okey (100 yorum, eğitimde görülmeyen tür): Fable–Eren 0,783 / 0,664 · BERTurk–Eren 0,614 [0,542–0,688] / 0,360 [0,296–0,497] · baseline–Eren 0,561 / 0,295; distillation kaybı micro 0,169, macro 0,303; puzzle'a göre düşüş micro 0,045 [−0,052; 0,141], macro 0,154 [−0,021; 0,239] (aralıklar sıfırı içeriyor), ortak 13 etikette macro düşüşü 0,124. Denetim seti (533 güncel yorum, referans Fable): BERTurk micro-F1 0,779 [0,750–0,805].

## Oturum günlüğü
(her oturum sonunda: tarih — ne yapıldı — sorunlar)
- 15 Kasım 2026 — Kurulum; 8 oyunun çekimi ve temizliği (Match Factory çıktı, Toy Blast girdi); tekilleştirme ve dil filtresi düzeltmeleri; altın set (140 puzzle + 100 Okey) ve Fable havuzu (1.400); şema onayı; Fable 1. parti (100 / 1.400). Sorunlar: dört oyunda Türkçe yorum az (Pixel Flow 257, Magic Sort 415, Color Block Jam 712); 5 saatlik kota %85'e ulaştığı için etiketleme 1. partide durdu.
- 15 Kasım 2026 — Gece script'i iptal edildi; `tools/label_gold.html` yazıldı; Fable partileri 2–14 (1.400 / 1.400 bitti); Aşama 4 kodu, baseline tam çalışma ve BERTurk 1 epoch denemesi. Sorunlar: kota sayacı gecikmeli güncellendiği için parti başına harcama ancak ikişer parti halinde ölçülebildi (parti başına yaklaşık %3).
- 16 Kasım 2026 — BERTurk tam eğitim; tüm yorumların model etiketlemesi; Aşama 6 toplu sayıları; pano v1; değerlendirme script'i (doğrulama setiyle ve sahte altın dosyalarıyla denendi); 04:30 gece çalışması kuruldu. Sorunlar: 5 saatlik kota %92'ye çıktı, %88 sınırı aşıldı (sayaç gecikmeli, ara ölçüm alınmadı).
- 16 Kasım 2026 (gece çalışması, 04:30) — Fable altın set etiketleri (240); 1. yükseltme: havuz 2.626'ya çıktı, partiler 15–27 etiketlendi; BERTurk yeniden eğitildi, öğrenme eğrisi çıkarıldı; tüm yorumlar yeniden etiketlendi, toplu sayılar ve pano yenilendi. Sorunlar: kota ölçülemedi (araç yok); sınıf sayısı 14 → 21 olduğu için eski macro-F1 ile doğrudan karşılaştırma yapılamıyor.
- 16 Kasım 2026 (akşam) — `src/evaluate.py` ve `src/aggregate.py` gözden geçirildi ve düzeltildi: altın dosya doğrulaması (şema dışı etiket, tekrar, yanlış dosya, eksik kapsam, eğitim sızıntısı), sınıf dışı çiftlerin sayımı ve katlamasız Fable–Eren skoru, emin olunmayan satırlar için ek skor, distillation kaybı = F1(Fable–Eren) − F1(BERTurk–Eren), Okey düşüşü için güven aralığı ve ortak etiketli macro-F1, stüdyo güven aralığı Wilson tabanlı. Proje dışındaki sahte altın dosyalarıyla denendi; gerçek altın dosyaları okunmadı.

- 16 Kasım 2026 (akşam) — Yayın öncesi genel kontrol (kod + veri; `evaluate.py`, `aggregate.py` ve Eren'in altın dosyaları hariç).
  - Temiz çıkanlar: altın set / doğrulama / eğitim / Fable havuzu arasında `review_id` ve metin (`dup_text_group`) çakışması yok; train, infer, aggregate ve pano aynı 21 sınıfı kullanıyor; eşikler yalnızca doğrulama setinden; temiz veride en az 4 kelime ve tekil `review_id`; git geçmişindeki 180 dosya sürümünün hiçbirinde yorum metni (6 kelimelik eşleşme) ya da `userName` yok.
  - Kritik, düzeltildi: panonun Dream–Peak bölümü yalnızca ham n gösteriyordu (Toy Blast 11.731, Toon Blast 10.058) ama varsayılan ağırlıkta etkin örneklem 189 ve 317 (son 180 günde 41 ve 117 yorum). Artık etkin örneklem de yazıyor ve 300'ün altında uyarı çıkıyor (`docs/index.html`).
  - Orta, Eren karar verecek: (1) stüdyo farkı iki oyuna dayanıyor ve oyunlar arası fark stüdyolar arası fark kadar büyük (teknik şikâyet: Royal Match %22, Royal Kingdom %7, Toon Blast %30, Toy Blast %24); güven aralığı yalnızca örnekleme hatasını içeriyor. (2) Paylar model hatası için düzeltilmedi; doğrulamada tahmin / gerçek sayım oranı zorluk 1,24 · oynanış övgü 1,19 · teknik 1,17 · monetizasyon 1,15 · oynanış şikâyet 0,53 · diğer 0,57. (3) Altın ve doğrulama setleri yıldızlara dengeli, doğal dağılımı temsil etmiyor; eşikler de bu sette ayarlandı. (4) 21 sınıfın 11'inin doğrulamada 10'dan az örneği var (4'ünde F1 0), panoda yine de payları gösteriliyor. (5) 4 kelime kuralı Peak'te ham yorumların yaklaşık %58'ini, Dream'de %37'sini eliyor; karşılaştırma aynı kesiti görmüyor.
  - Küçük: panodaki stüdyo güven aralığı formülü `aggregate.py`'deki Wilson tabanlı sürümle aynı değil (yalnızca payı 0'a yakın 2 sınıfta, en çok 0,4 puan fark); eğitim ve doğrulama arasında sadece noktalaması farklı 1 yorum çifti var; Pixel Flow ve Magic Sort'un bütün yorumları eğitim / doğrulama / altın sette, panodaki payları modelin eğitimde gördüğü yorumlardan geliyor; erken durdurma ölçütü az örnekli sınıflar yüzünden gürültülü (en iyi epoch 9 / 10); "oyuncular" ifadesi aslında "Android'de Türkçe yorum yazanlar".

- 16 Kasım 2026 (gece) — Doğal dağılım denetimi (`src/audit_sample.py`, `src/audit.py`, `src/label_batch.py ... --audit`): Dream ve Peak'in dört oyununun son 365 gününden yıldıza bakmadan rastgele 533 yorum (Royal Match, Royal Kingdom, Toon Blast 150'şer, Toy Blast 83 = uygun olanların hepsi; altın ve Fable havuzundaki metinler hariç) Fable ile etiketlendi (`data/labels/fable_audit.jsonl`, 6 parti, 47'si `unsure`; eğitime girmez). Sonuç `data/aggregates/audit_natural.json`, panoda 2. bölümün altında.
  - Model bu örneklemde (referans Fable): micro-F1 0,78 [0,75–0,81], en az 20 örnekli sınıfların macro-F1'i 0,76.
  - Model fazla sayıyor: teknik şikâyet 1,57 kat [1,36–1,85], hesap/destek 1,30 kat, zorluk 1,19 kat. Eksik saydığı: etkinlik/sosyal şikâyet (F1 0,37).
  - Sebep: Peak oyunlarında son aylarda çıkan "sohbet bölgenizde kapalı" şikâyetleri eğitim verisinde neredeyse yok (havuz 9–12 yıla yayılmış; son dönemden 2 örnek). Model bunları teknik ya da hesap/destek sayıyor; 51 yanlış teknik etiketinin 18'i bu yorumlar. Eski havuz etiketlerinde aynı tür yorumlar da etkinlik/sosyal idi, yani öğretmen tutarlı, hata öğrencide.
  - Dream − Peak farkı, aynı yorumlarda Fable'a göre / modele göre (puan): yanıltıcı reklam +13,7 / +13,7 · etkinlik/sosyal −11,4 / −1,1 · zorluk −7,1 / −6,4 · reklam övgüsü +6,1 / +6,1 · teknik −1,8 [−8,0; +4,3] / −9,2. Yani panodaki "Peak'te teknik şikâyet daha çok" sonucu büyük ölçüde model hatası; gerçek fark sohbet/etkinlik şikâyetinde.
  - Sınır: referans insan değil Fable; havuzdaki metinler çıkarıldığı için Royal Kingdom'da son dönem yorumlarının %12'si örneklem dışı; "bölgede sohbet kapalı" yorumları için şema kararı verildi: `etkinlik_sosyal`/`sikayet` (Eren, 16 Kasım 2026; `plan/taxonomy.md`).
- 16 Kasım 2026 (gece) — Pano: Dream–Peak grafiğinde dört oyunun kendi noktaları; her satırda farkın %95 aralığı (sıfırı içeren satırlar soluk); denetim sonuçları ve modelin yanıldığı konular için uyarı; başlık "oyuncuları" yerine "oyunlarının yorumları"; yöntem notlarına kapsam uyarıları. Panodaki stüdyo aralığı formülü `aggregate.py` ile eşitlendi; `node tools/check_dashboard.js` iki tarafın 819 değerini karşılaştırır (`aggregate.py`'den sonra çalıştır).

- 16 Kasım 2026 (akşam–gece, özet) — Yayın öncesi genel kontrol; pano düzeltmeleri (etkin örneklem, oyun noktaları, fark aralığı); 533 yorumluk doğal dağılım denetimi ve panoya eklenmesi; `tools/check_dashboard.js`; şemaya sohbet kapatma kuralı (`etkinlik_sosyal`/`sikayet`); README notlarına model sınırı; push. Sorunlar: model son dönem sohbet şikâyetlerini teknik sayıyor (düzeltilmedi, karar bekliyor); kota sayacı gecikmeli.

- 7 Aralık 2026 — Eren'in altın seti (140 + 100) `data/labels/` altına alındı; `evaluate.py` ve `aggregate.py` hatasız çalıştı, pano karnesi Eren'e göre güncellendi; `tools/label_gold.html`'de NaN içeren satırların okunamaması düzeltildi (Eren). Sorun yok.
- 7 Aralık 2026 — README yazıldı (özet, 3 ana sayı, veri, yöntem, sonuçlar, Okey hata analizi, Dream–Peak denetim tablosu, sınırlılıklar, yeniden üretme). Sorun: GitHub Pages adresi 404, depo herkese kapalı.

- 7 Aralık 2026 (akşam) — Eren'in kararları uygulandı: (1) altın set mutlak doğru sayılmaz, skorlar "insanla uyum" diye yazıldı (pano, README); (3) varsayılan yarılanma 180 → 365 gün (`src/aggregate.py`, pano; gerekçe README Yöntem 6); (4) Dream–Peak'in stüdyo değil ikişer oyun karşılaştırması olduğu ve Toy Blast'ın Match Factory yerine geldiği açıkça yazıldı; (5) 101 Okey Plus ana seçiciden çıktı, panoda 6. bölüm ve README'de "Ek" olarak ayrı gösteriliyor. Bekleyen: (2) 4 kelime kuralının kaldırılması, kısa yorumların nasıl doğrulanacağı kararına bağlı. Commit edilmedi.

- 7 Aralık 2026 (gece) — Karar (Eren): 4 kelime kuralı kalır, kısa yorumlar etiketlenmez; README'de "geriye bakınca hatalı tercih" diye yazıldı. Övgü analizi: Eren ile Fable'ın övgü farkının çoğu genel/oynanış sınırından değil (ortak övgülü 43 yorumun 9'u), şikâyet içinde geçerken söylenen övgüden geliyor (Eren'in övgü yazıp Fable'ın yazmadığı 26 yorumun 23'ü). README'deki eski açıklama düzeltildi, pano ve README'ye "övgü payları muhafazakâr" notu eklendi. Birleştirilmiş övgü sınıfında uyum: Fable–Eren 0,75, BERTurk–Eren 0,69. Commit edilmedi.

- 7 Aralık 2026 (gece, 2) — Karar (Eren): genel övgü ile oynanış övgüsü raporlarda tek satır ("Genel ve oynanış · övgü", `aggregate.MERGED`). Model hâlâ ikisini ayrı tahmin eder; genel skorlar (21 model sınıfı) değişmedi. Birleşik satırın F1'i: puzzle BERTurk–Eren 0,69, Fable–Eren 0,75; Okey BERTurk–Eren 0,77; denetimde model/Fable sayım oranı 0,99. evaluate, audit, aggregate yeniden çalıştırıldı; pano kontrolü 780 değer tuttu. Commit edilmedi.

- 7 Aralık 2026 (gece, 3) — README düzenlemeleri (Eren): "Üç sayı" tablosu yerine "Kısaca" (Dream–Peak satırı çıktı), "Hangi sorulara cevap aradık", sürüm sorusu çıktı, F1/bootstrap açıklaması, denetimin nedeni ve sonuçları, yıldız dengesinin nedeni; alt kategorilerden bahsedilmiyor. Sohbet kapatma: kural sosyal kalır, ama sınırın tartışmalı olduğu ve teknik sayılırsa Dream–Peak farklarının (teknik −8,7, sosyal −4,6) README ve panoda yazıldı. Commit edilmedi.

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
| 16 Kas, 04:30 gece çalışması | Altın set (3 parti) + partiler 15–27 + eğitim | ölçülemedi | ölçülemedi (zamanlanmış oturumda ölçüm aracı yok) | – | – |
| 16 Kas, 22:15 | Yayın öncesi genel kontrol + pano düzeltmesi | %25 | %38 | %21 | %36 |
| 16 Kas, 22:25–22:35 | Denetim partisi 1 | %46 | %51 | %22 | %39 |
| 16 Kas | Denetim partisi 2 | %51 | %51 (sayaç gecikmeli) | %22 | %39 |
| 16 Kas | Denetim partisi 3 | %51 | %56 | %23 | %40 |
| 16 Kas | Denetim partisi 4 | %56 | %56 (sayaç gecikmeli) | %23 | %40 |
| 16 Kas | Denetim partisi 5 | %56 | %62 | %24 | %42 |
| 16 Kas | Denetim partisi 6 (33 yorum) + karşılaştırma | %62 | %67 | %24 | %43 |
| 16 Kas | Pano: denetim, fark aralığı, test, metinler | %67 | %76 | %26 | %46 |
| 16 Kas, 22:50 | Şema kuralı, README notu, kapanış, push | %76 | %85 | %27 | %48 |
| 7 Ara, 20:30 | Altın set değerlendirmesi + toplu sayılar + kapanış | %17 | %17 (sayaç gecikmeli) | %3 | – |
