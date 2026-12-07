# Türk puzzle oyunlarının Google Play yorumlarında konu bazlı duygu analizi (ABSA)

## Tek cümle
Fable 5.2'yi öğretmen olarak kullanıp Türkçe oyun yorumlarını etiketliyoruz; bu etiketlerle BERTurk'ü (öğrenci) eğitiyoruz; Eren'in elle etiketlediği altın setle ikisini ölçüyoruz; sonuçları GitHub Pages'te bir panoda yayınlıyoruz.

## Kullanıcı (Eren)
- Koç Üniversitesi, Endüstri + Bilgisayar Mühendisliği. Terminal deneyimi az: komutları SEN çalıştır, ondan komut yazmasını isteme. Bir şeyi kendisinin yapması gerekiyorsa adım adım, sade Türkçe anlat.
- Ücretli API yok. Etiketleme bu oturumun içinde, modelin kendisi okuyup yazarak yapılır. Anthropic/OpenAI API çağrısı yapan kod yazma.
- Eren'e cevaplar kısa ve Türkçe. Kod, dosya adları, commit mesajları İngilizce.

## Oyunlar
- Ana analiz (7 puzzle oyunu): Royal Match, Royal Kingdom (Dream Games) · Toon Blast, Toy Blast (Peak) · Pixel Flow (Loom Games) · Magic Sort (Grand Games) · Color Block Jam (Rollic)
- Genelleme testi: 101 Okey Plus (modelin eğitimde hiç görmediği tür)
- Seçim kriteri: Pocket Gamer'ın Ekim 2026 listesinde, 2026'da IAP gelirine göre en büyük 5 Türk stüdyosunun en çok kazanan puzzle oyunları.
- Paket adlarını (app id) TAHMİN ETME: google-play-scraper ile ara, Eren'e onaylat, `config/games.yaml`'a yaz.

## Etiket yapısı (onaylandı)
- Multi-label: her yoruma 1 veya daha fazla (kategori, yön) çifti verilir. Yön: `sikayet`, `ovgu`, `istek`.
- Model sadece ÜST kategori × yön öğrenir. Alt kategoriler yalnızca Fable'ın etiketlediği örneklemde analiz edilir.
- Taslak: `plan/taxonomy_draft.md`. Onaylı şema 2. aşamada `plan/taxonomy.md` olarak oluşur; o andan sonra tek kaynak odur.
- Etiket satırı formatı ve diğer ayrıntılar: `plan/plan.md`.

## Kurallar
1. Mahremiyet: `userName` hiç kaydedilmez. Ham yorum metinleri (`data/raw`, `data/clean`, `data/samples`) asla commit edilmez. Etiket dosyaları sadece `review_id` + etiket içerir, metin içermez. Commit edilen dosyalarda gerçek yorum alıntısı olmaz (gerekirse kısa, anonim açıklama yazılır).
2. Altın set temiz kalmalı: altın set yorumları Fable havuzundan çıkarılmış olmalı. `data/labels/gold_*.jsonl` dosyalarını Fable etiketlemesi sırasında OKUMA. Eren altın seti etiketlerken Fable etiketlerini görmemeli.
3. Tekrarlanabilirlik: rastgele işlemlerde seed=42. Paketler `requirements.txt`'te sabit sürümlü. Python `.venv` içinde çalışır.
4. Donanım: MacBook Air M3, 8 GB RAM. Eğitimde MPS kullan, max_len 128, küçük batch. Bellek yetmezse aynı işi yapan bir Colab notebook'u hazırla.
5. Kota: Pro plan. Gereksiz dosya okuma ve uzun açıklama yapma. Büyük veri dosyalarını tamamen okuma; `head`, `wc` veya küçük Python özetleri kullan. 5 saatlik limit %88'e ulaşınca yeni etiket partisi ya da büyük iş başlatma, `/kapanis` ile oturumu kapat. Her etiket partisinden önce ve sonra kotayı ölç ve `PROGRESS.md`'ye kaydet.
6. Her oturum sonunda `PROGRESS.md` güncellenir (`/kapanis` komutu). `PROGRESS.md` git dışıdır (yalnızca yerelde tutulur).
7. Veri dosyası silmeden önce Eren'e sor (`data/` altındaki her şey: ham, temiz, örneklem, etiket; birebir kopya olsa bile).
8. Tekilleştirme: `review_id`'ye göre her zaman tekilleştir. Aynı metinli ama farklı `review_id`'li yorumlar analiz verisinde kalır (`dup_text_group` ile işaretli); altın set, Fable havuzu ve eğitim verisinde her metin grubundan tek yorum olur ve aynı metin hem eğitimde hem testte bulunmaz.

## Klasörler
- `config/` games.yaml ve ayarlar
- `src/` scrape, clean, sample, weights, train_baseline, train_bert, evaluate, infer, aggregate
- `tools/label_gold.html` Eren'in altın set etiketleme aracı (Fable etiketlerini göstermez)
- `data/raw`, `data/clean`, `data/samples` → git dışı · `data/labels`, `data/aggregates` → commit edilir
- `models/` → git dışı
- `tests/` pytest testleri (CI: `.github/workflows/checks.yml`) · `assets/` README görseli
- `README.md` İngilizce, `README.tr.md` Türkçe: biri değişince öbürü de güncellenir.
- `plan/` plan.md, taxonomy_draft.md, taxonomy.md
- `docs/` SADECE pano (GitHub Pages buradan yayınlanır). Başka belge koyma.

## Nereye bakmalı
- Aşamaların ayrıntısı, sayılar, ağırlık formülü: `plan/plan.md`
- Şu an neredeyiz, sıradaki iş: `PROGRESS.md`
