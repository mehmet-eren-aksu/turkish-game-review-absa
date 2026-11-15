# KURULUM PAKETİ — Claude Code için

> Bu dosya kurulum paketidir. Claude Code: aşağıdaki "Dosya:" başlıklarının her birini belirtilen yola,
> dörtlü tilde (~~~~) blokları arasındaki içerikle BİREBİR oluştur. Sonra en alttaki "Kurulum adımları"nı uygula.

---

### Dosya: `CLAUDE.md`

~~~~markdown
# Türk puzzle oyunlarının Google Play yorumlarında konu bazlı duygu analizi (ABSA)

## Tek cümle
Fable 5.2'yi öğretmen olarak kullanıp Türkçe oyun yorumlarını etiketliyoruz; bu etiketlerle BERTurk'ü (öğrenci) eğitiyoruz; Eren'in elle etiketlediği altın setle ikisini ölçüyoruz; sonuçları GitHub Pages'te bir panoda yayınlıyoruz.

## Kullanıcı (Eren)
- Koç Üniversitesi, Endüstri + Bilgisayar Mühendisliği. Terminal deneyimi az: komutları SEN çalıştır, ondan komut yazmasını isteme. Bir şeyi kendisinin yapması gerekiyorsa adım adım, sade Türkçe anlat.
- Ücretli API yok. Etiketleme bu oturumun içinde, modelin kendisi okuyup yazarak yapılır. Anthropic/OpenAI API çağrısı yapan kod yazma.
- Eren'e cevaplar kısa ve Türkçe. Kod, dosya adları, commit mesajları İngilizce.

## Oyunlar
- Ana analiz (puzzle): Royal Match, Royal Kingdom (Dream Games) · Toon Blast, Match Factory (Peak) · Pixel Flow (Loom Games) · Magic Sort (Grand Games)
- Genelleme testi: 101 Okey Plus (modelin eğitimde hiç görmediği tür)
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
5. Kota: Pro plan. Gereksiz dosya okuma ve uzun açıklama yapma. Büyük veri dosyalarını tamamen okuma; `head`, `wc` veya küçük Python özetleri kullan.
6. Her oturum sonunda `PROGRESS.md` güncellenir (`/kapanis` komutu).

## Klasörler
- `config/` games.yaml ve ayarlar
- `src/` scrape, clean, sample, weights, train_baseline, train_bert, evaluate, infer, aggregate
- `tools/label_gold.py` Eren'in altın set etiketleme aracı (Fable etiketlerini göstermez)
- `data/raw`, `data/clean`, `data/samples` → git dışı · `data/labels`, `data/aggregates` → commit edilir
- `models/` → git dışı
- `plan/` plan.md, taxonomy_draft.md, taxonomy.md
- `docs/` SADECE pano (GitHub Pages buradan yayınlanır). Başka belge koyma.

## Nereye bakmalı
- Aşamaların ayrıntısı, sayılar, ağırlık formülü: `plan/plan.md`
- Şu an neredeyiz, sıradaki iş: `PROGRESS.md`
~~~~

---

### Dosya: `plan/plan.md`

~~~~markdown
# Proje planı

Fable gerektiren işler: Aşama 1–4'ün kodunu yazmak, Aşama 2 (şema), Aşama 3 (Fable etiketleri). Geri kalanı Fable'sız ilerleyebilir.

## Aşama 0 — Kurulum
Klasör yapısı, `.venv`, `requirements.txt`, git, ilk commit.

## Aşama 1 — Veri toplama ve temizlik
- Kütüphane: `google-play-scraper` (Python). `lang="tr"`, `country="tr"`, `sort=NEWEST`.
- Tutulacak alanlar: reviewId, content, score, thumbsUpCount, at, reviewCreatedVersion, appVersion, replyContent var mı (bool). userName TUTULMAZ.
- Önce sayım: her oyundan en fazla 3.000 yorum çek ve Türkçe yorum yoğunluğunu raporla. Temizlik sonrası 2.000'in altında kalan oyun için Eren'e sor.
- Tam çekim: oyun başına tavan en yeni 30.000 yorum.
- Temizlik: aynı metinli tekrarları at; 4 kelimeden kısa veya sadece emoji olan yorumları at; Türkçe olmayanları at.
- Çıktı: `data/clean/{game}.parquet` ve oyun başına sayıların tablosu.

## Aşama 2 — Kategori şeması (Fable)
- Her puzzle oyunundan yıldızlara dengeli dağıtılmış ~67 yorum, toplam ~400 yorumluk keşif örneklemi.
- Fable `plan/taxonomy_draft.md`'den başlar, gerçek yorumlara göre ekler, birleştirir ya da çıkarır.
- Her üst kategori için: id, tanım, ait olduğu ve olmadığı durumlar (sınır kuralı), 2 kısa anonim örnek (gerçek alıntı değil, açıklama).
- Hedef 8–10 üst kategori. Az görülen kategori, ayrı tutulacak kadar önemli değilse birleştirilir.
- Eren onaylar → `plan/taxonomy.md`.

## Aşama 3 — Örneklem ve etiketleme
- ÖNCE altın set ayrılır: oyun başına 25 puzzle yorumu (toplam 150) + 100 Okey yorumu → `data/samples/gold_pool.jsonl`. Bu yorumlar Fable havuzuna girmez.
- Fable havuzu: oyun başına 250 yorum (toplam 1.500), yıldızlara ve zamana göre tabakalı → `data/samples/fable_pool.jsonl`.
- Fable 100'erli partilerle etiketler (`/etiketle`). 1. partiden sonra kota tüketimine bakılır; kota izin verirse oyun başına 300'e çıkılır.
- Eren altın seti `tools/label_gold.py` ile etiketler (Fable etiketlerini göstermez).
- Etiket satırı formatı (JSONL, metin YOK):
  `{"review_id": "...", "game": "royal_match", "labels": [{"cat": "teknik", "pol": "sikayet", "sub": "cokme"}], "labeler": "fable-5.2", "batch": 1}`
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
- Sorular: Dream ve Peak oyuncuları nelerden farklı şikâyet ediyor? Hangi sürümden sonra hangi şikâyet arttı? 1 yıldızlı yorumların arkasında hangi kategoriler var?
- Çıktı: `data/aggregates/*.json` (sadece toplu sayılar).

## Aşama 7 — Genelleme testi
BERTurk'ü Okey altın setinde ölç. F1 ne kadar düşüyor, hangi kategoriler çöküyor? Kısa hata analizi yaz.

## Aşama 8 — Pano ve yayın
- `docs/index.html` statik pano, veriyi `docs/data/*.json`'dan okur. Ham metin yok.
- Pano bölümleri: (1) oyun/stüdyo seçici + kategori dağılımı (şikâyet/övgü/istek renkli) + yarılanma kaydırıcısı, (2) Dream vs Peak yan yana, (3) aylık trend + sürüm işaretleri, (4) yıldız × kategori, (5) model karnesi (Fable/BERTurk/baseline + Okey testi).
- README: en üstte tek cümlelik özet, 3 ana sayı, pano linki, yöntem, sınırlılıklar.
~~~~

---

### Dosya: `plan/taxonomy_draft.md`

~~~~markdown
# Kategori şeması — TASLAK (Aşama 2'de Fable gerçek yorumlarla günceller)

Yön (her etikette): `sikayet` · `ovgu` · `istek`

| id | Üst kategori | Alt kategori örnekleri |
|---|---|---|
| `monetizasyon` | Monetizasyon | pahalı paketler, para ödemeden geçilmiyor, ödeme yapıldı ürün gelmedi |
| `zorluk_adalet` | Zorluk ve adalet | imkânsız bölüm, hamle az, "bilerek kaybettiriyor" hissi |
| `can_enerji` | Can/enerji ve bekleme | can bitince bekleme, ilerleme yavaşlaması |
| `reklam` | Reklam | reklam fazla, reklam ödülü gelmiyor |
| `teknik` | Teknik | çökme/donma, ısınma/şarj, ilerleme kaybı, güncelleme sonrası bozulma |
| `oynanis_icerik` | Oynanış ve içerik | eğlenceli/bağımlılık, tekrara düşme, yeni bölüm isteği |
| `etkinlik_sosyal` | Etkinlik ve sosyal | takımlar, turnuvalar, etkinlikler |
| `gorsel_ses` | Görsel ve ses | grafik, animasyon, müzik |
| `genel_memnuniyet` | Genel memnuniyet | konu belirtmeyen "harika oyun" tarzı |
| `diger` | Diğer | hiçbir kategoriye uymayan |
~~~~

---

### Dosya: `PROGRESS.md`

~~~~markdown
# İlerleme

## Şu an
Aşama 0 — kurulum.

## Sıradaki adım
Aşama 1: app id'leri bul ve Eren'e onaylat → sayım çekimi (oyun başına en fazla 3.000).

## Aşamalar
- [ ] 0 Kurulum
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

## Oturum günlüğü
(her oturum sonunda: tarih — ne yapıldı — sorunlar)
~~~~

---

### Dosya: `.claude/commands/durum.md`

~~~~markdown
`PROGRESS.md` dosyasını oku. Eren'e 3–5 satırda, sade Türkçe ile şunları söyle: şu an hangi aşamadayız, en son ne bitti, sıradaki adım ne ve bu adım Fable gerektiriyor mu. Başka dosya okuma.
~~~~

---

### Dosya: `.claude/commands/kapanis.md`

~~~~markdown
Oturumu kapat:
1. `PROGRESS.md`'yi güncelle: "Şu an", "Sıradaki adım" ve aşama işaretlerini düzelt; "Oturum günlüğü"ne bugünün tarihiyle tek satır ekle (ne yapıldı, varsa sorunlar).
2. `git status` ile değişikliklere bak. Ham veri (`data/raw`, `data/clean`, `data/samples`) veya yorum metni içeren bir dosya commit'e girmiyor mu, kontrol et.
3. Anlamlı bir İngilizce mesajla commit at. Remote tanımlıysa Eren'e sorup push et.
4. Eren'e 2 satırda neyin kaydedildiğini ve bir sonraki oturumda ilk ne yapılacağını söyle.
~~~~

---

### Dosya: `.claude/commands/etiketle.md`

~~~~markdown
Bir sonraki Fable etiket partisini yap.

1. `plan/taxonomy.md`'yi oku (yoksa DUR ve Eren'e Aşama 2'nin bitmediğini söyle).
2. `data/samples/fable_pool.jsonl` içinden `data/labels/fable_labels.jsonl`'da henüz olmayan ilk 100 yorumu al.
3. `data/labels/gold_*.jsonl` dosyalarını ve `data/samples/gold_pool.jsonl`'u OKUMA.
4. Her yorumu şemaya göre etiketle: 1 veya daha fazla {cat, pol, sub}. Emin olmadığın yorumların id'lerini not et.
5. Etiketleri `plan/plan.md`'deki formatta (metin YOK) bir geçici dosyaya yaz. Bir doğrulama scriptiyle kontrol et: 100 id'nin hepsi var mı, cat/pol değerleri şemada var mı, tekrar eden id var mı. Sorun yoksa `fable_labels.jsonl`'a ekle.
6. Kotayı korumak için açıklama yazma. Eren'e sadece şunu raporla: parti no, toplam etiketli sayı, bu partinin kategori dağılımı (kısa tablo), emin olunmayan id sayısı.
~~~~

---

### Dosya: `.claude/settings.json`

~~~~json
{
  "permissions": {
    "allow": [
      "Read",
      "Edit",
      "Write",
      "Bash(python:*)",
      "Bash(python3:*)",
      "Bash(.venv/bin/python:*)",
      "Bash(.venv/bin/pip:*)",
      "Bash(pip:*)",
      "Bash(ls:*)",
      "Bash(head:*)",
      "Bash(tail:*)",
      "Bash(wc:*)",
      "Bash(mkdir:*)",
      "Bash(git status:*)",
      "Bash(git diff:*)",
      "Bash(git log:*)",
      "Bash(git add:*)",
      "Bash(git commit:*)"
    ],
    "deny": [
      "Bash(rm -rf:*)",
      "Bash(git push --force:*)",
      "Read(./.env)"
    ]
  }
}
~~~~

---

### Dosya: `.gitignore`

~~~~text
.venv/
__pycache__/
*.pyc
.DS_Store
.env

# ham ve metin içeren veri
data/raw/
data/clean/
data/samples/

# modeller
models/
*.pt
*.bin
*.safetensors
~~~~

---

## Kurulum adımları (Claude Code uygular)

1. Yukarıdaki tüm dosyaları belirtilen yollara birebir oluştur.
2. Boş klasörleri oluştur: `config/`, `src/`, `tools/`, `data/raw/`, `data/clean/`, `data/samples/`, `data/labels/`, `data/aggregates/`, `models/`, `docs/`.
3. `python3 -m venv .venv` ile sanal ortam kur. `requirements.txt`'i şimdilik `google-play-scraper`, `pandas`, `pyarrow` ile başlat (sabit sürümlerle) ve kur.
4. `git init`, ilk commit: "Project setup".
5. Bu dosyayı (`KURULUM.md`) sil ve silmeyi commit'le.
6. Eren'e `/durum` çıktısını ver.
