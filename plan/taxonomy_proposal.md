# Kategori şeması — ÖNERİ (15 Kasım 2026'da karara bağlandı)

Bu dosya öneridir ve keşif örneklemi sayılarını saklar. Onaylı şema `plan/taxonomy.md`'dir; ikisi çelişirse o geçerlidir. Eren'in kararlarıyla değişenler: `genel_memnuniyet` → `genel` (sadece başka konu yoksa); ödeme işlemi sorunları `monetizasyon`dan `hesap_destek`e taşındı; ilerleme kaybı her zaman `hesap_destek`; internetsiz oynanamama `teknik` altında `cevrimdisi`.

## Nasıl hazırlandı
- Keşif örneklemi: Fable havuzunun içinden 399 yorum (7 puzzle oyunu × 57), yıldızlara ve zamana dengeli, seed=42.
- Fable 399 yorumun hepsini okudu ve taslak şemaya göre işaretledi. Sayılar bu işaretlemeden gelir; taslak işaretler `data/samples/discovery_draft_labels.jsonl` içinde (git dışı).
- "Görülme" = o kategoriyi içeren yorum sayısı (399 üzerinden). Bir yorum birden fazla kategori alabildiği için toplam 399'u geçer. Yorum başına ortalama 1,5 kategori.
- DİKKAT: Örneklem yıldızlara ve oyunlara eşit dağıtıldı, gerçek dağılımı yansıtmaz. Sayılar "bu kategori ayrı tutulacak kadar sık mı" sorusu içindir, oyunlar hakkında sonuç değildir.
- Aşağıdaki örnekler gerçek alıntı değil, anonim açıklamadır.

## Yön
- `sikayet`: bir şeyden memnuniyetsizlik ya da bozuk bir şeyin düzeltilmesini isteme ("düzeltin" dahil).
- `ovgu`: bir şeyi beğenme.
- `istek`: bozuk olmayan bir şeyin eklenmesini, artırılmasını ya da değişmesini isteme ("şu da olsa").
- Aynı yorumda aynı kategori için hem sorun anlatılıp hem istek varsa `sikayet` yazılır.

## Üst kategoriler (10 + `diger`)

| id | Görülme | şikâyet / övgü / istek |
|---|---|---|
| `teknik` | 95 | 93 / 0 / 2 |
| `oynanis_icerik` (görsel ve ses dahil) | 92 | 23 / 57 / 15 |
| `reklam` | 76 | 64 / 10 / 2 |
| `zorluk_adalet` | 72 | 71 / 0 / 1 |
| `monetizasyon` | 60 | 57 / 2 / 1 |
| `genel_memnuniyet` | 39 (tek başına) · 136 (başka kategoriyle birlikte sayılırsa) | 4 / 35 / 0 (tek başına) |
| `yaniltici_reklam` | 21 | 20 / 1 / 0 |
| `can_enerji` | 17 | 8 / 0 / 9 |
| `hesap_destek` | 17 | 15 / 1 / 1 |
| `etkinlik_sosyal` | 13 | 6 / 4 / 4 |
| `diger` | 5 | – |

### `teknik` — Teknik sorunlar
- Tanım: oyunun çalışmaması ya da yanlış çalışması; cihaz ve bağlantı gereksinimleri.
- Girer: açılmama, çökme, donma, kasma, ısınma/şarj, yüklenememe, güncelleme yapılamaması ya da sürekli güncelleme istemesi, güncelleme sonrası bozulma, hatalı bölüm (çözülemeyecek şekilde bozuk), hata yüzünden verilmeyen oyun içi ödül, internetsiz oynanamaması.
- Girmez: bölümün zor olması (`zorluk_adalet`); gerçek parayla alınan ürünün gelmemesi (`monetizasyon`); ilerlemenin tamamen kaybolması (`hesap_destek`); yeni bölüm çıkmaması (`oynanis_icerik`); reklamın kapanmaması (`reklam`).
- Kural: bir özellik bozuksa (sohbet, turnuva, güçlendirici) konu ne olursa olsun `teknik` yazılır.
- Örnek 1: Güncellemeden sonra oyunun yükleme ekranında kaldığını ve günlerdir açılmadığını söyleyen yorum.
- Örnek 2: Oyunun sürekli donduğunu, bu sırada sürenin aktığını ve bölümü bu yüzden kaybettiğini anlatan yorum.
- Alt kategori adayları: `acilmama_cokme`, `donma_kasma`, `guncelleme`, `bolum_hatasi`, `odul_hatasi`, `internet_zorunlu`, `cihaz_uyum`.

### `oynanis_icerik` — Oynanış, içerik, görsel ve ses
- Tanım: oyunun kendisinin nasıl bir deneyim olduğu ve içeriği.
- Girer: eğlenceli/zevkli/sürükleyici/rahatlatıcı/bağımlılık yapıyor, sıkıcı/tekrara düşüyor, yeni bölüm beklemek ya da bölümlerin bitmesi, güçlendiricilerin tasarımı, yeni özellik önerileri, başka oyunlarla kıyas, grafik, animasyon, arayüz, ses ve müzik.
- Girmez: sadece "güzel/harika/berbat/tavsiye ederim" diyen yorum (`genel_memnuniyet`); bölümün zorluğu (`zorluk_adalet`).
- Kural: "eğlenceli, zevkli, keyifli, sürükleyici, rahatlatıcı, sıkıcı, zekâ geliştiriyor, zaman geçiyor" gibi deneyimi anlatan sözler buraya; "güzel, iyi, süper, kötü" gibi genel sıfatlar `genel_memnuniyet`e.
- Örnek 1: Oyunun kafa dağıtmak için çok eğlenceli olduğunu ve stres yaratmadığını söyleyen yorum.
- Örnek 2: Hep aynı bölümlerin tekrarlandığını, yeni bölümlerin haftalardır gelmediğini söyleyen yorum.
- Alt kategori adayları: `eglenceli`, `sikici_tekrar`, `yeni_bolum`, `ozellik_istegi`, `guclendirici`, `gorsel_ses`.

### `reklam` — Oyun içi reklamlar
- Tanım: oyunun içinde gösterilen reklamlar.
- Girer: reklam çok/uzun, her bölümden sonra reklam, reklamın kapanmaması ya da mağazaya yönlendirmesi, reklam izleme ödülünün gelmemesi ya da az olması, reklam içeriğinin uygunsuzluğu, "reklam yok" övgüsü.
- Girmez: oyunun tanıtım reklamının oyunu farklı göstermesi (`yaniltici_reklam`); reklamsız paketin pahalı olması (`monetizasyon`, reklam şikâyeti de varsa ikisi birden).
- Örnek 1: Her bölümün sonunda uzun bir reklam çıktığı için oyunu sildiğini söyleyen yorum.
- Örnek 2: Oyunda hiç reklam olmamasını öven yorum.
- Alt kategori adayları: `cok_sik`, `kapanmiyor`, `reklam_odulu`, `reklam_yok`.

### `zorluk_adalet` — Zorluk ve adalet
- Tanım: bölümlerin zorluğu ve oyunun adil olup olmadığı hissi.
- Girer: bölüm geçilmiyor, günlerdir aynı bölümdeyim, hamle az, süre kısa, "oyun istemezse geçemiyorsun / bilerek kaybettiriyor" hissi, güçlendiricilerin işe yaramaması, "daha zor olsun" isteği.
- Girmez: zorluğun parayla aşılmaya zorlanması anlatılıyorsa `monetizasyon` da eklenir (ikisi birlikte çok sık görülüyor); çözülemeyecek şekilde bozuk bölüm (`teknik`).
- Örnek 1: Belli bir seviyeden sonra bölümlerin aşırı zorlaştığını ve aynı bölümde günlerce kaldığını söyleyen yorum.
- Örnek 2: Verilen sürenin hiçbir şekilde yetmediğini, rahatlamak yerine strese girdiğini anlatan yorum.
- Alt kategori adayları: `bolum_zor`, `hamle_az`, `sure_kisa`, `hileli_his`.

### `monetizasyon` — Para ve oyun içi ekonomi
- Tanım: gerçek para harcama baskısı, fiyatlar, ödeme sorunları ve oyun içi para/ödül dengesi.
- Girer: para ödemeden geçilmiyor, paketler pahalı, devam etmek için istenen altın çok, bölüm ödülleri az ya da azaltılmış, kumbara, izinsiz/yanlışlıkla satın alma, iade, ödeme yapıldı ürün gelmedi, satın alma yapılamıyor.
- Girmez: can bekleme süresi (`can_enerji`); hata yüzünden gelmeyen ücretsiz ödül (`teknik`).
- Örnek 1: Oyunun bir yerden sonra para yatırmaya zorladığını, ücretsiz oynamanın imkânsızlaştığını söyleyen yorum.
- Örnek 2: Bölüm sonunda verilen altının çok az, devam etmek için istenen altının çok fazla olduğunu söyleyen yorum.
- Alt kategori adayları: `paraya_zorlama`, `fiyat_pahali`, `odul_az`, `odeme_sorunu`.

### `genel_memnuniyet` — Konu belirtmeyen genel değerlendirme
- Tanım: hiçbir konuya değinmeden oyunu beğenme ya da beğenmeme.
- Girer: "çok güzel oyun", "tavsiye ederim", "berbat", "severek oynuyorum".
- Girmez: herhangi bir konu söyleniyorsa o konunun kategorisi yazılır.
- Örnek 1: Oyunun çok güzel olduğunu ve herkese tavsiye ettiğini söyleyen kısa yorum.
- Örnek 2: Oyunun çok kötü olduğunu, başka hiçbir şey belirtmeden söyleyen yorum.
- KARAR GEREKİYOR (aşağıda 5. madde): "oyun güzel ama reklam çok" gibi yorumlarda `genel_memnuniyet` de yazılsın mı?

### `yaniltici_reklam` — Yanıltıcı tanıtım reklamı
- Tanım: oyunun dışarıda gösterilen reklamının oyunu olduğundan farklı göstermesi.
- Girer: "reklamdaki gibi değil", reklamda gösterilen oynanışın/bölümün oyunda olmaması, reklam yüzünden kandırılmış hissetme.
- Girmez: oyunun içinde çıkan reklamlar (`reklam`).
- Örnek 1: Reklamda gösterilen kurtarma sahnelerinin oyunda hiç olmadığını, oyunun sıradan bir eşleştirme oyunu çıktığını söyleyen yorum.
- Örnek 2: Oyunun aslında güzel olduğunu ama reklamına kanıp indirilmemesi gerektiğini söyleyen yorum.
- Not: 21 görülmenin 20'si Royal Match ve Royal Kingdom'da. Eren'in gözlemi doğrulandı; bu iki oyunun en belirgin şikâyetlerinden biri.

### `can_enerji` — Can ve bekleme
- Tanım: can sayısı, canın dolma süresi ve sınırsız can ödülleri.
- Girer: can az, can geç doluyor, can bitince beklemek zorunda kalma, sınırsız can ödülünün kaldırılması ya da istenmesi.
- Girmez: can almak için istenen paranın fazlalığı (`monetizasyon`); takım arkadaşından can isteme özelliği (`etkinlik_sosyal`).
- Örnek 1: Canların çok yavaş dolduğunu, birkaç kez kaybedince uzun süre oynayamadığını söyleyen yorum.
- Örnek 2: Eskiden verilen sınırsız can ödülünün geri getirilmesini isteyen yorum.

### `hesap_destek` — Hesap, ilerleme kaybı ve destek (YENİ)
- Tanım: hesabın ya da tüm ilerlemenin kaybolması ve müşteri desteğiyle yaşananlar.
- Girer: telefon değişince ya da oyun silinince baştan başlama, ilerlemenin sıfırlanması, kayıt/yedekleme olmaması, ban, desteğe ulaşamama, şikâyetlere yanıt verilmemesi, sorunun çözülmesi için teşekkür.
- Girmez: tek bir ödülün ya da etkinlik ilerlemesinin gelmemesi (`teknik`).
- Örnek 1: Telefonunu yenileyince yüzlerce bölümlük ilerlemesinin gittiğini ve geri yükleyemediğini söyleyen yorum.
- Örnek 2: Destek ekibine yazdığını ama kimsenin yanıt vermediğini söyleyen yorum.

### `etkinlik_sosyal` — Etkinlik ve sosyal özellikler
- Tanım: takımlar, sohbet, turnuvalar, ligler ve arkadaş özellikleri.
- Girer: takım/sohbet övgüsü ya da şikâyeti, diğer oyuncuların davranışı, turnuva ödüllerinin paylaşımı, etkinliklere zorlanma, sosyal özellik istekleri.
- Girmez: bozuk çalışan sosyal özellik (`teknik`).
- Örnek 1: Takım arkadaşlarından kimin çevrimiçi olduğunu görebilmeyi isteyen yorum.
- Örnek 2: Sohbette başka oyuncuların hakaret ettiğini ve bir şey yapılamadığını söyleyen yorum.
- Not: Pixel Flow, Magic Sort ve Color Block Jam'de hiç görülmedi (bu oyunlarda bu özellikler yok ya da az).

### `diger` — Diğer
- Tanım: hiçbir kategoriye uymayan ya da oyun hakkında bir şey söylemeyen yorum.
- Örnek 1: Oyunu yeni indirdiğini ve deneyeceğini söyleyen yorum.
- Örnek 2: Oyunla ilgisi olmayan bir iyi dilek mesajı.

## Taslağa göre değişiklikler ve Eren'in karar vermesi gerekenler

1. `yaniltici_reklam` ayrı üst kategori oldu (21 görülme, `reklam`dan anlamca ve oyunca çok farklı). Fable'ın önerisi: ayrı kalsın.
2. `gorsel_ses` üst kategori olmaktan çıktı, `oynanis_icerik`in alt kategorisi oldu (sadece 8 görülme). Fable'ın önerisi: birleşik kalsın. Seçenek: ayrı tutmak (az örnek yüzünden model büyük olasılıkla öğrenemez).
3. `hesap_destek` yeni üst kategori (17 görülme). Taslakta ilerleme kaybı `teknik`in altındaydı; destek şikâyetlerinin ise yeri yoktu. Fable'ın önerisi: ayrı kalsın. Seçenek: `teknik`e katmak (10 → 9 kategori).
4. `can_enerji` (17 görülme) sınırda. Fable'ın önerisi: ayrı kalsın, çünkü isteklerin yarısı burada toplanıyor. Seçenek: `zorluk_adalet`e katmak.
5. `genel_memnuniyet` ne zaman yazılsın? (a) Sadece yorumda başka hiçbir konu yoksa (39 görülme). (b) "Oyun güzel ama…" diyen her yorumda da (136 görülme). Fable'ın önerisi: (a). Genel beğeni zaten yıldızdan okunuyor; (a) etiketleri sadeleştirir ve modelin işini kolaylaştırır.
6. İnternetsiz oynanamama şikâyeti `teknik`in altına kondu (yaklaşık 14 görülme, çoğu Pixel Flow, Magic Sort ve Color Block Jam'de). Seçenek: `oynanis_icerik`e taşımak.

## Etiketleme kuralları (onaydan sonra `/etiketle` bunları uygular)
- Etiket sadece yorum metnine göre verilir; yıldız kullanılmaz (ör. "üstte görünsün diye 5 yıldız" verip şikâyet eden yorumlar var).
- Sadece açıkça söylenen konular etiketlenir. Çoğu yorum 1–2 kategori alır.
- Bir yorumda aynı kategori için tek yön yazılır; hem sorun hem istek varsa `sikayet`.
- Alt kategori (`sub`) isteğe bağlıdır ve sadece analizde kullanılır; model sadece üst kategori × yön öğrenir.
- Eğitimde 15'ten az örneği olan kategori × yön çifti `diger`e katlanır (plan.md, Aşama 4). 1.400 yorumda `etkinlik_sosyal` ve `hesap_destek`in bazı yönleri bu sınırın altında kalabilir.
