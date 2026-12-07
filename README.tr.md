# Türk puzzle oyunlarının Google Play yorumlarında konu bazlı duygu analizi

[![checks](https://github.com/mehmet-eren-aksu/turkish-game-review-absa/actions/workflows/checks.yml/badge.svg)](https://github.com/mehmet-eren-aksu/turkish-game-review-absa/actions/workflows/checks.yml)

[English](README.md) · **Türkçe**

Büyük bir dil modelini (Claude Fable 5.2) öğretmen olarak kullanıp Türkçe oyun yorumlarını etiketledik, bu etiketlerle BERTurk'ü eğittik, iki modeli elle etiketlenmiş bir altın setle karşılaştırdık ve 7 puzzle oyununun 39.364 yorumunun sonuçlarını bir panoda topladık.

## Kısaca
- 5 stüdyonun 7 puzzle oyunundan **39.364** Türkçe yorum modelle etiketlendi. Ek olarak 101 Okey Plus'ın 20.488 yorumu, modelin hiç görmediği bir türde denendi.
- Elle etiketlenmiş altın setle uyum (micro-F1): öğrenci BERTurk **0,66**, öğretmen Fable **0,73**. Öğrenci öğretmenin 0,07 [0,02–0,11] gerisinde.

**Pano:** https://mehmet-eren-aksu.github.io/turkish-game-review-absa/
Yerelde açmak için `docs/index.html` dosyasına çift tıklamak yeterli.

![Pano: Royal Match yorumlarında konuların payı](assets/dashboard.png)

## Hangi sorulara cevap aradık
- Dream Games ve Peak oyunlarının yorumları hangi konularda ayrışıyor?
- 1 yıldızlı yorumların arkasında hangi konular var?
- Büyük bir dil modelinden damıtılan küçük bir model, bu işi insana ne kadar yakın yapabiliyor; hiç görmediği bir oyun türünde ne kadar düşüyor?

## Veri

Google Play, `lang=tr`, en yeni yorumdan geriye doğru, 15 Kasım 2026'da çekildi. Yalnızca Android.

| Oyun | Stüdyo | Temiz yorum | En eski | En yeni |
|---|---|---:|---|---|
| Royal Match | Dream Games | 12.741 | 2020-07 | 2026-11 |
| Royal Kingdom | Dream Games | 3.450 | 2023-04 | 2026-11 |
| Toon Blast | Peak | 10.058 | 2017-03 | 2026-11 |
| Toy Blast | Peak | 11.731 | 2014-10 | 2026-11 |
| Pixel Flow | Loom Games | 257 | 2025-10 | 2026-11 |
| Magic Sort | Grand Games | 415 | 2024-06 | 2026-11 |
| Color Block Jam | Rollic | 712 | 2024-12 | 2026-11 |

Ek (genelleme testi, ana analize girmez):

| Oyun | Stüdyo | Temiz yorum | En eski | En yeni |
|---|---|---:|---|---|
| 101 Okey Plus | Zynga | 20.488 | 2023-11 | 2026-11 |

**Oyun seçimi:** Pocket Gamer'ın Ekim 2026 listesinde, 2026 uygulama içi satın alma gelirine göre en büyük 5 Türk stüdyosunun en çok kazanan puzzle oyunları. Match Factory (Peak) mağazada yalnızca 75 Türkçe yorumu olduğu için çıkarıldı; yerine Toy Blast alındı.

**Temizlik:**
- `review_id`'ye göre tekilleştirildi.
- 4 kelimeden kısa ya da yalnızca emoji olan yorumlar atıldı.
- Türkçe olmayanlar `lingua` ile ayıklandı.
- Aynı metinli ama farklı kişilere ait yorumlar analizde kaldı. Örneklemlerde ve eğitimde her metinden yalnızca bir yorum var; aynı metin hem eğitimde hem testte bulunmuyor.

## Etiketler

Her yoruma bir ya da daha fazla **(konu, yön)** çifti verilir. Yönler: şikâyet, övgü, istek.

Konular: teknik · oynanış ve içerik · reklam · yanıltıcı reklam · zorluk ve adalet · monetizasyon · hesap ve destek · can ve bekleme · etkinlik ve sosyal · genel · diğer.

Tanımlar ve sınır kuralları: [`plan/taxonomy.md`](plan/taxonomy.md). Model, eğitimde en az 15 örneği olan 20 çifti ve bir "diğer" sınıfını, toplam 21 sınıfı öğrenir. Raporlarda (pano ve aşağıdaki tablolar) "genel övgü" ile "oynanış övgüsü" tek bir **"genel ve oynanış övgüsü"** satırında birleştirilir: bir övgünün oyunun bütününe mi oynanışına mı olduğu insan etiketleyici için de net değil. Model ikisini yine ayrı tahmin eder; birleşik satır ikisinden birini içeren yorumları sayar. Bu yüzden raporlarda 20 konu satırı var.

## Yöntem

1. **Örneklem** (`src/sample.py`, `src/extend_pool.py`, seed 42)
   - Önce altın set ayrıldı: her puzzle oyunundan 20 yorum ve 100 Okey yorumu.
   - Sonra Fable havuzu kuruldu: oyun başına en fazla 400 yorum, toplam 2.626.
   - İkisi de yıldızlara ve her yıldızın içinde zamana göre dengeli. Rastgele seçilseydi yorumların %60'ı 5 yıldızlı olurdu ve orta yıldızlarda yoğunlaşan konular (zorluk, monetizasyon, istekler) eğitimde ve testte çok az örnekle kalırdı; dengeli seçim her konudan yeterli örnek görmek içindi. Bedeli, gerçek dağılımdaki hatanın ayrıca ölçülmesi gerekmesi oldu (7. madde). Pixel Flow ve Magic Sort'ta yeterli yorum olmadığı için havuz kalan yorumların hepsini aldı.
2. **Öğretmen etiketleri** (`src/label_batch.py`)
   - Fable 5.2 havuzu 100'erli partilerle, yalnızca metne bakarak etiketledi; yıldızı görmedi.
   - Etiketleme bir Claude Code oturumunun içinde yapıldı, ücretli API kullanılmadı.
   - 200 yorum ayrı bir oturumda yeniden etiketlendi: iki tur arasında tam eşleşme %87, Cohen's kappa 0,93 (`src/consistency.py`).
3. **Altın set** (`tools/label_gold.html`)
   - 240 yorumu proje sahibi elle etiketledi: 140 puzzle ve 100 Okey.
   - Etiketleme aracı Fable'ın etiketlerini ve yıldızları göstermez.
   - Altın set yorumları eğitimde ve Fable havuzunda yoktur.
   - Altın set tek bir kişinin etiketidir ve hatasız değildir. Bu yüzden skorlar mutlak doğruluk değil, bu kişinin etiketleriyle **uyum** olarak okunmalı; Fable ile insanın ayrıştığı yerlerde hangisinin haklı olduğu bilinmez.
4. **Eğitim** (`src/train_baseline.py`, `src/train_bert.py`)
   - Baseline: TF-IDF ve lojistik regresyon.
   - Ana model: `dbmdz/bert-base-turkish-cased`, çok etiketli başlık, en fazla 128 token, MacBook Air M3 (MPS).
   - 2.346 eğitim ve 280 doğrulama yorumu. Erken durdurma ve etiket başına eşikler yalnızca doğrulama setinde ayarlandı.
5. **Değerlendirme** (`src/evaluate.py`)
   - **F1:** bir konu için modelin verdiği etiketlerle referans etiketlerin ne kadar örtüştüğü. Hem "modelin verdiği etiketlerin ne kadarı doğru" (kesinlik) hem "referanstaki etiketlerin ne kadarını buldu" (duyarlılık) hesaba katılır. 1 tam uyum, 0 hiç uyum yok demektir.
   - **Micro-F1:** bütün yorumlardaki bütün (yorum, konu) kararları tek havuzda sayılır. Sık konular (ör. reklam şikâyeti) skoru belirler; "genel isabet" gibi okunur.
   - **Macro-F1:** her konunun F1'i ayrı hesaplanır, sonra düz ortalaması alınır. Seyrek konular da sık konular kadar ağırlık taşır; bu yüzden macro-F1 modelin seyrek konulardaki zayıflığını gösterir ve hep daha düşüktür. Referansta da tahminde de hiç geçmeyen konular ortalamaya girmez.
   - **%95 aralık (bootstrap):** 140 yorum yerine koyarak 1.000 kez yeniden çekildi ve skor her seferinde yeniden hesaplandı. Ortadaki %95'lik dilim, başka 140 yorumla skorun büyük olasılıkla nereye düşeceğini gösterir.
6. **Analiz** (`src/infer.py`, `src/aggregate.py`)
   - Model bütün temiz yorumları etiketledi.
   - Paylar güncellik ağırlığıyla hesaplandı: `w = 0,5 ^ (yaş / 365 gün)`. Panoda yarılanma süresi değiştirilebilir.
   - Yarılanma bir ödünleşimdir. Daha kısa yarılanmada Peak oyunları birkaç yüz güncel yoruma dayanır (180 günde Toy Blast'ın etkin örneklemi 189). Daha uzunda Peak'in eski yılları baskın olur: 365 günde Toy Blast'taki yorumların ağırlıklı ortalama yaşı 3,2 yıl, Royal Match'te 1,3 yıl.
   - Stüdyo değeri, oyunlarının paylarının düz ortalamasıdır; yorumu çok olan oyun stüdyoya baskın gelmez.
   - Güven aralıkları ağırlıklı etkin örneklemle (Σw)² / Σw² hesaplanır (Wilson).
7. **Doğal dağılım denetimi** (`src/audit_sample.py`, `src/audit.py`)
   - **Neden:** altın set ve doğrulama seti yıldızlara dengeli seçildi (her yıldızdan eşit sayıda). Gerçekte ise puzzle yorumlarının %60'ı 5 yıldız, %24'ü 1 yıldız; 2–4 yıldız toplam %16. Modelin eşikleri dengeli sette ayarlandı, panodaki paylar ise gerçek dağılımdan hesaplanıyor. Modelin gerçek dağılımda hangi konuları fazla ya da az saydığını ve Dream–Peak farklarına model hatası karışıp karışmadığını ayrıca görmek gerekiyordu.
   - **Nasıl:** Dream ve Peak'in dört oyununun son 365 gününden yıldıza bakmadan rastgele 533 yorum çekildi ve Fable ile etiketlendi. Model aynı yorumlarda Fable'la karşılaştırıldı. Referans insan değil Fable'dır (insana en yakın etiketleyici, 0,73). Bu set eğitime katılmadı, bağımsız test olarak duruyor.
   - **Ne öğrendik:**
     - Model gerçek dağılımda Fable'la iyi uyumlu: micro-F1 0,78 [0,75–0,81].
     - Ama yorum başına daha çok etiket veriyor (1,65'e karşı 1,49). Teknik şikâyeti 1,57 kat, hesap ve destek şikâyetini 1,30 kat, zorluk şikâyetini 1,19 kat fazla sayıyor; panoda bu konuların payları şişkin. Genel ve oynanış övgüsünü ise doğru sayıyor (0,99 kat).
     - Dream–Peak karşılaştırmasında model yanıltıcı reklam farkını doğru ölçüyor (+13,7 / +13,7), ama etkinlik ve sosyal şikâyetinde ve teknik şikâyette Fable'dan farklı sonuç veriyor. Sebebi son aylarda çıkan sohbet kapatma şikâyetleri: şemamız bunları etkinlik ve sosyal sayıyor, model teknik sayıyor (aşağıda, "Teknik ve sohbet kapatma"). Bu yüzden aşağıdaki stüdyo karşılaştırması modelin değil, bu denetimin sayılarına dayanır.

## Sonuçlar

### Model karnesi (referans: elle etiketlenmiş 140 puzzle yorumu)

Referans tek bir kişinin etiketidir; skorlar o kişiyle uyumu gösterir.

| | Micro-F1 | Macro-F1 |
|---|---|---|
| Fable 5.2 (öğretmen) | 0,729 [0,670–0,786] | 0,629 [0,516–0,696] |
| BERTurk (öğrenci) | 0,660 [0,607–0,714] | 0,514 [0,415–0,577] |
| TF-IDF + lojistik regresyon | 0,590 [0,528–0,648] | 0,397 [0,321–0,487] |
| Damıtma kaybı (öğretmen − öğrenci) | 0,069 [0,023–0,114] | 0,115 [0,033–0,183] |

- Sıralama: Fable > BERTurk > baseline.
- **Öğrenme eğrisi:** doğrulama setinde micro-F1, 350 eğitim yorumunda 0,56; 700'de 0,67; 1.120'de 0,73; 2.346'da 0,80. Eğri hâlâ yükseliyor, yani daha fazla etiket büyük olasılıkla yine kazandırır.
- **Konu bazında güçlü ve zayıf yanlar:** BERTurk reklam şikâyetinde (F1 0,98) ve teknik şikâyette (0,83) güçlü. En zayıf yaygın sınıf "oynanış övgüsü" (0,48). Bu sınıfta insan etiketleyici 47 yorum işaretledi, Fable 29, BERTurk 24. Farkın kaynağı çoğunlukla "genel övgü" ile "oynanış övgüsü" sınırı değil: ikisinin de övgü gördüğü 43 yorumun yalnızca 9'unda bu ikisi farklı seçildi. Asıl fark şikâyet yorumlarındaki geçerken söylenen övgüde ("oyun eğlenceli ama ..."): insan etiketleyicinin övgü yazıp Fable'ın yazmadığı 26 yorumun 23'ünde yorum aynı zamanda bir şikâyet içeriyor. Şema bu durumu açıkça tanımlamıyordu; Fable yalnızca şikâyeti, insan ikisini birden etiketledi. İki övgü sınıfı birleştirilince uyum biraz yükseliyor (BERTurk 0,69, Fable 0,75), ama şikâyet içindeki övgü farkı olduğu gibi kalıyor.

### Dream Games ve Peak (son bir yıl, 533 yorumluk denetim)

Bu karşılaştırma stüdyoların tamamını değil, her stüdyonun en çok kazanan puzzle oyunları arasından seçilen **ikişer oyununu** kapsar: Dream Games'ten Royal Match ve Royal Kingdom, Peak'ten Toon Blast ve Toy Blast. Peak'in listedeki Match Factory oyununun Türkçe yorumu çok az olduğu için yerine Toy Blast alındı.

Fark, Dream Games oyunlarının payından Peak oyunlarının payının çıkarılmasıdır (yüzde puan); oyunlar eşit ağırlıkta. Referans Fable'ın aynı yorumlardaki etiketleri; yanında modelin aynı yorumlarda bulduğu fark.

| Konu | Fark (Fable) | %95 aralık | Fark (model) |
|---|---:|---|---:|
| Yanıltıcı reklam şikâyeti | +13,7 | +9,4 … +17,9 | +13,7 |
| Etkinlik ve sosyal şikâyeti | −11,4 | −16,2 … −6,7 | −1,1 |
| Zorluk ve adalet şikâyeti | −7,1 | −13,5 … −0,7 | −6,4 |
| Reklam övgüsü | +6,1 | +2,2 … +9,9 | +6,1 |
| Hesap ve destek şikâyeti | −4,2 | −9,9 … +1,4 | −7,1 |
| Teknik şikâyet | −1,8 | −8,0 … +4,3 | −9,2 |

- **Yanıltıcı reklam:** Dream Games yorumlarında belirgin biçimde daha çok, özellikle Royal Kingdom'da. Model bunu doğru ölçüyor.
- **Etkinlik ve sosyal:** Peak yorumlarında daha çok. Bu şikâyetlerin üçte ikisi (32'de 21) son aylarda sohbetin bazı bölgelerde kapatılmasıyla ilgili.
- **Teknik ve sohbet kapatma:** model sohbet kapatma şikâyetlerini teknik sorun sayıyor, şemamız ([`plan/taxonomy.md`](plan/taxonomy.md)) etkinlik ve sosyal sayıyor. Sınır tartışmalı. Şemanın gerekçesi: sohbet bozulmadı, bilerek ve bölgeye göre kapatıldı, oyun da bunu bir uyarıyla söylüyor. Öte yandan oyuncuların bir kısmı kapatıldığını bilmeden "yazamıyorum, sorun mu var?" diye yazıyor; onların gözünde bu bir arıza. Anahtar kelimeyle bulunan 19 sohbet kapatma yorumu (17'si Toon Blast, 2'si Toy Blast) teknik sayılırsa farklar şöyle değişir:

  | Konu (Dream − Peak, puan) | Sosyal sayılırsa (şema) | Teknik sayılırsa | Model |
  |---|---:|---:|---:|
  | Teknik şikâyet | −1,8 | −8,7 | −9,2 |
  | Etkinlik ve sosyal şikâyeti | −11,4 | −4,6 | −1,1 |

  Hangi kural seçilirse seçilsin bulgu aynı: Peak oyuncuları, çoğu Toon Blast'ta, son aylarda sohbetin kapatılmasından şikâyet ediyor. Değişen yalnızca bu şikâyetin hangi konuya yazıldığı. Kural, sonuçlar görüldükten sonra modelin lehine değiştirilmedi.
- **Reklam övgüsü:** "reklam yok" övgüsü Dream Games yorumlarında daha sık.
- 20 konu birlikte karşılaştırıldığı için bir tanesinin yalnızca şans eseri ayrışmış görünmesi mümkündür.

Ayrıntı: `data/aggregates/audit_natural.json`, panoda 2. bölümün altı.

## Ek: Model hiç görmediği bir türde (101 Okey Plus)

Model yalnızca puzzle yorumlarıyla eğitildi. 101 Okey Plus bir taş oyunu; bu bölüm modelin yeni türdeki yorumları nasıl etiketlediğini gösterir. Referans yine tek bir kişinin elle etiketlediği 100 Okey yorumu. Panoda 6. bölüm.

| | Puzzle micro-F1 | Okey micro-F1 | Okey macro-F1 |
|---|---|---|---|
| Fable 5.2 (öğretmen) | 0,729 | 0,783 [0,713–0,855] | 0,664 [0,523–0,803] |
| BERTurk (öğrenci) | 0,660 | 0,614 [0,542–0,688] | 0,360 [0,296–0,497] |
| TF-IDF + lojistik regresyon | 0,590 | 0,561 [0,482–0,638] | 0,295 [0,249–0,386] |
| Damıtma kaybı | 0,069 | 0,169 [0,108–0,238] | 0,303 [0,146–0,401] |

- Fable Okey'de düşmüyor; BERTurk'ün damıtma kaybı ise 0,07'den 0,17'ye çıkıyor.
- BERTurk'ün puzzle'a göre düşüşü micro-F1'de 0,045 [−0,052; 0,141], aynı 13 etikette macro-F1'de 0,124. Micro-F1 aralığı sıfırı içeriyor: 100 yorumla düşüş kesinleşmiyor.
- En çok düşen: genel övgü (0,75 → 0,46; genel ve oynanış övgüsü birlikte sayılınca düşüş yok: 0,69 → 0,77), hesap ve destek (0,67 → 0,42), teknik (0,83 → 0,65). Reklam ve monetizasyon şikâyetleri yeni türe iyi taşındı (0,89 ve 0,76).
- **Model Okey yorumlarında en çok** reklam şikâyeti (%32), monetizasyon şikâyeti (%29), teknik şikâyet (%22) ve zorluk şikâyeti (%20) buldu. Bunlar modelin Okey'de en iyi tanıdığı konular (F1 0,57–0,89); daha seyrek konuların payları güvenilir değil.

## Sınırlılıklar
- **Yalnızca Android:** iOS yorumları yok. Sonuçlar oyuncuların tamamını değil, Google Play'de Türkçe yorum yazanları anlatır.
- **4 kelime kuralı:** analiz 4 kelime ve üzeri yorumlarla yapıldı; "güzel oyun" gibi kısa yorumlar kapsam dışı. Bu kural Peak oyunlarında ham yorumların yaklaşık %58'ini, Dream Games oyunlarında %37'sini eliyor. Geriye bakınca bu kural hatalı bir tercihti; ama kısa yorumlar ne eğitimde ne altın sette ne de denetimde yer aldığı için, kaldırmak yeni bir doğrulama gerektirirdi ve kural korundu.
- **Övgü payları muhafazakârdır:** model Fable'ı izlediği için şikâyet içinde geçerken söylenen övgüleri ("eğlenceli ama ...") çoğunlukla saymaz; panodaki övgü payları bu yüzden düşük kalır. "Genel övgü" ile "oynanış övgüsü" arasındaki sınır insan için bile net olmadığından ikisi raporlarda tek satırdır.
- **İnsan etiketi:** altın set tek bir kişinin etiketidir; ikinci bir etiketleyici ya da aynı kişinin tekrar etiketlemesi yapılmadı, bu yüzden insan tarafındaki hata payı ölçülmedi.
- **Dengeli seçim:** altın set rastgele değil, yıldızlara dengeli seçildi (her yıldızdan eşit sayıda). Bu yüzden altın setteki konu dağılımı gerçek dağılımı yansıtmaz. Modelin eşikleri ve erken durdurması da yıldızlara dengeli doğrulama setinde ayarlandı.
- **Yeni konular:** eğitim verisi uzun bir döneme yayıldığı için model yeni çıkan konuları (ör. sohbetin kapatılması) yanlış sınıflayabiliyor. Güncel dönem için 533 yorumluk Fable denetimi referans alındı (`data/aggregates/audit_natural.json`). Denetim insan değil Fable'a göre ölçer.
- **Model hatası:** paylar modelin tahminidir ve model hatası için düzeltilmedi. Güven aralıkları yalnızca örnekleme belirsizliğini içerir. Son bir yıllık denetimde model teknik şikâyeti 1,57 kat, hesap ve destek şikâyetini 1,30 kat, zorluk şikâyetini 1,19 kat fazla sayıyor.
- **Az yorumlu oyunlar:** Peak oyunlarının son 180 günde çok az yorumu var (Toy Blast 41, Toon Blast 117). 365 günlük yarılanmayla bu oyunların etkin örneklemi yaklaşık 1.000; ama bu kez payların arkasında ağırlıklı olarak 2–3 yıllık yorumlar var. Pixel Flow (257) ve Magic Sort (415) yorumlarının neredeyse hepsi eğitim ya da test setlerinde; bu oyunların panodaki payları belirsiz.
- **Az örnekli sınıflar:** 21 sınıfın 11'inin doğrulama setinde 10'dan az örneği var. Bu sınıfların skorları ve payları güvenilir değil.
- **Stüdyo karşılaştırması** ikişer oyuna dayanır ve oyunlar arasındaki fark çoğu zaman stüdyolar arasındaki fark kadar büyüktür. Stüdyolar hakkında genel bir yargı değildir.
- **Tek eğitim:** her model tek seed (42) ile bir kez eğitildi.

## Lisans
Kod MIT lisanslıdır ([`LICENSE`](LICENSE)). Depodaki etiketler ve toplu sayılar da aynı lisansla paylaşılır; yorum metinleri depoda yoktur ve yorumların hakları yazarlarına aittir.

## Mahremiyet
- Kullanıcı adları hiç kaydedilmedi.
- Ham yorum metinleri (`data/raw`, `data/clean`, `data/samples`), tahminler ve modeller depoya konmadı.
- Depodaki etiket dosyaları yalnızca `review_id` ve etiket içerir; panoda ve bu belgede yorum alıntısı yoktur.

## Yeniden üretmek

Python 3, `.venv` ve sabit sürümlü paketler (`requirements.txt`):

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Sıra (her adımın çıktısı bir sonrakinin girdisi):

```bash
.venv/bin/python src/scrape.py --max 30000        # data/raw (git dışı)
.venv/bin/python src/clean.py                     # data/clean
.venv/bin/python src/sample.py                    # altın set ve Fable havuzu
.venv/bin/python src/extend_pool.py 400           # havuzu oyun başına 400'e çıkarır
.venv/bin/python src/label_batch.py next          # 100'lük parti; etiketler Claude Code oturumunda yazılır
.venv/bin/python src/train_baseline.py
.venv/bin/python src/train_bert.py                # models/berturk (git dışı)
.venv/bin/python src/evaluate.py                  # altın set: data/aggregates/evaluation.json
.venv/bin/python src/infer.py                     # data/predictions (git dışı)
.venv/bin/python src/audit_sample.py && .venv/bin/python src/audit.py
.venv/bin/python src/aggregate.py                 # data/aggregates ve docs/data/dashboard.js
node tools/check_dashboard.js                     # pano ile aggregate.py aynı sayıları veriyor mu
```

Testler (`tests/`): istatistik fonksiyonları (Wilson aralığı, güncellik ağırlığı, F1, birleşik övgü sınıfı) ve depodaki etiket dosyalarında metin ya da kullanıcı adı olmadığı. GitHub'a her gönderimde testler ve pano kontrolü otomatik çalışır (`.github/workflows/checks.yml`).

```bash
.venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest -q
```

Mağazadaki yorumlar zamanla değiştiği için yeniden çekilen veri aynı olmayacaktır. Depodaki etiketler ve toplu sayılar bu çalışmanın verisine aittir.

## Nasıl geliştirildi
Araştırma soruları, etiketleme kuralları ve yukarıdaki bütün kararlar (oyun seçimi, şema, altın set etiketleri, neyin tutulup neyin raporlanacağı) proje sahibine aittir. Kodun büyük kısmı Claude Code ile birlikte yazıldı; uyduğu çalışma kuralları [`CLAUDE.md`](CLAUDE.md)'de, oturum günlüğü [`PROGRESS.md`](PROGRESS.md)'de.

## Klasörler
- `src/`: veri, eğitim, değerlendirme ve analiz kodu
- `plan/`: plan ve kategori şeması
- `config/games.yaml`: oyunlar ve ayarlar
- `data/labels/`: Fable ve insan etiketleri (metinsiz)
- `data/aggregates/`: toplu sayılar ve model skorları
- `docs/`: pano (GitHub Pages)
- `tools/`: altın set etiketleme aracı, pano testi
- `tests/`: birim ve mahremiyet testleri
- `assets/`: README görseli
