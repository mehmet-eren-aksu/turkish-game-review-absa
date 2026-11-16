# Kategori şeması — ONAYLI (Eren, 15 Kasım 2026)

Etiketlemede tek kaynak bu dosyadır. Keşif örneklemi sayıları ve gerekçeler: `plan/taxonomy_proposal.md`.
Aşağıdaki örnekler gerçek alıntı değil, anonim açıklamadır.

## Özet tablo
Bu tabloyu `src/label_batch.py` okur; id eklerken ya da değiştirirken biçimi bozma.

| id | Yönler | Alt kategoriler (isteğe bağlı) |
|---|---|---|
| `teknik` | sikayet, ovgu, istek | `acilmama_cokme`, `donma_kasma`, `guncelleme`, `bolum_hatasi`, `odul_hatasi`, `cevrimdisi`, `cihaz_uyum` |
| `oynanis_icerik` | sikayet, ovgu, istek | `eglenceli`, `sikici_tekrar`, `yeni_bolum`, `ozellik_istegi`, `guclendirici`, `gorsel_ses` |
| `reklam` | sikayet, ovgu, istek | `cok_sik`, `kapanmiyor`, `reklam_odulu`, `reklam_yok`, `reklam_icerigi` |
| `yaniltici_reklam` | sikayet, ovgu, istek | |
| `zorluk_adalet` | sikayet, ovgu, istek | `bolum_zor`, `hamle_az`, `sure_kisa`, `hileli_his` |
| `monetizasyon` | sikayet, ovgu, istek | `paraya_zorlama`, `fiyat_pahali`, `odul_az` |
| `hesap_destek` | sikayet, ovgu, istek | `odeme_sorunu`, `ilerleme_kaybi`, `ban`, `destek` |
| `can_enerji` | sikayet, ovgu, istek | `can_az`, `bekleme`, `sinirsiz_can` |
| `etkinlik_sosyal` | sikayet, ovgu, istek | `takim_sohbet`, `turnuva_etkinlik`, `oyuncu_davranisi` |
| `genel` | sikayet, ovgu | |
| `diger` | sikayet, ovgu, istek | |

## Yön
- `sikayet`: bir şeyden memnuniyetsizlik ya da bozuk bir şeyin düzeltilmesini isteme ("düzeltin" dahil).
- `ovgu`: bir şeyi beğenme.
- `istek`: bozuk olmayan bir şeyin eklenmesini, artırılmasını ya da değişmesini isteme ("şu da olsa").
- Aynı yorumda aynı kategori için hem sorun anlatılıp hem istek varsa `sikayet` yazılır.

## Genel kurallar
- Etiket sadece yorum metnine göre verilir; yıldız kullanılmaz.
- Sadece açıkça söylenen konular etiketlenir. Çoğu yorum 1–2 kategori alır.
- Bir yorumda aynı kategori en fazla bir kez, tek yönle yazılır.
- `genel` ve `diger` tek başına yazılır; yorumda başka bir kategori varsa bunlar yazılmaz.
- Alt kategori (`sub`) isteğe bağlıdır ve sadece analizde kullanılır; model sadece üst kategori × yön öğrenir. Uygun alt kategori yoksa `sub` yazılmaz.

## Üst kategoriler

### `teknik` — Teknik sorunlar
- Tanım: oyunun çalışmaması ya da yanlış çalışması; cihaz ve bağlantı gereksinimleri.
- Girer: açılmama, çökme, donma, kasma, ısınma/şarj, yüklenememe, güncelleme yapılamaması ya da sürekli güncelleme istemesi, güncelleme sonrası bozulma, hatalı bölüm (çözülemeyecek şekilde bozuk), hata yüzünden verilmeyen oyun içi ödül, internetsiz oynanamaması (`cevrimdisi`).
- Girmez: bölümün zor olması (`zorluk_adalet`); ödeme ve satın alma işlemi sorunları (`hesap_destek`); ilerleme kaybı (`hesap_destek`); yeni bölüm çıkmaması (`oynanis_icerik`); reklamın kapanmaması (`reklam`).
- Kural: bir özellik bozuksa (sohbet, turnuva, güçlendirici) konu ne olursa olsun `teknik` yazılır.
- Örnek 1: Güncellemeden sonra oyunun yükleme ekranında kaldığını ve günlerdir açılmadığını söyleyen yorum.
- Örnek 2: Oyunun sürekli donduğunu, bu sırada sürenin aktığını ve bölümü bu yüzden kaybettiğini anlatan yorum.

### `oynanis_icerik` — Oynanış, içerik, görsel ve ses
- Tanım: oyunun kendisinin nasıl bir deneyim olduğu ve içeriği.
- Girer: eğlenceli/zevkli/sürükleyici/rahatlatıcı/bağımlılık yapıyor, sıkıcı/tekrara düşüyor, yeni bölüm beklemek ya da bölümlerin bitmesi, güçlendiricilerin tasarımı, yeni özellik önerileri, başka oyunlarla kıyas, grafik, animasyon, arayüz, ses ve müzik (`gorsel_ses`).
- Girmez: sadece "güzel/harika/berbat/tavsiye ederim" diyen yorum (`genel`); bölümün zorluğu (`zorluk_adalet`).
- Kural: "eğlenceli, zevkli, keyifli, sürükleyici, rahatlatıcı, sıkıcı, zekâ geliştiriyor, zaman geçiyor" gibi deneyimi anlatan sözler buraya; "güzel, iyi, süper, kötü" gibi genel sıfatlar `genel`e.
- Örnek 1: Oyunun kafa dağıtmak için çok eğlenceli olduğunu ve stres yaratmadığını söyleyen yorum.
- Örnek 2: Hep aynı bölümlerin tekrarlandığını, yeni bölümlerin haftalardır gelmediğini söyleyen yorum.

### `reklam` — Oyun içi reklamlar
- Tanım: oyunun içinde gösterilen reklamlar.
- Girer: reklam çok/uzun, her bölümden sonra reklam, reklamın kapanmaması ya da mağazaya yönlendirmesi, reklam izleme ödülünün gelmemesi ya da az olması, reklam içeriğinin uygunsuzluğu, "reklam yok" övgüsü.
- Girmez: oyunun tanıtım reklamlarının gerçek oyunla uyuşmaması (`yaniltici_reklam`); reklamsız paketin pahalı olması (`monetizasyon`; reklam şikâyeti de varsa ikisi birden).
- Örnek 1: Her bölümün sonunda uzun bir reklam çıktığı için oyunu sildiğini söyleyen yorum.
- Örnek 2: Oyunda hiç reklam olmamasını öven yorum.

### `yaniltici_reklam` — Yanıltıcı tanıtım reklamı
- Tanım: oyunun tanıtım reklamlarının gerçek oyunla uyuşmaması.
- Girer: "reklamdaki gibi değil", reklamda gösterilen oynanışın/bölümün oyunda olmaması, reklam yüzünden kandırılmış hissetme.
- Girmez: oyunun içinde çıkan reklamlar (`reklam`).
- Örnek 1: Reklamda gösterilen kurtarma sahnelerinin oyunda hiç olmadığını, oyunun sıradan bir eşleştirme oyunu çıktığını söyleyen yorum.
- Örnek 2: Oyunun aslında güzel olduğunu ama reklamına kanıp indirilmemesi gerektiğini söyleyen yorum.

### `zorluk_adalet` — Zorluk ve adalet
- Tanım: bölümlerin zorluğu ve oyunun adil olup olmadığı hissi.
- Girer: bölüm geçilmiyor, günlerdir aynı bölümdeyim, hamle az, süre kısa, "oyun istemezse geçemiyorsun / bilerek kaybettiriyor" hissi, güçlendiricilerin işe yaramaması, "daha zor olsun" isteği.
- Girmez: çözülemeyecek şekilde bozuk bölüm (`teknik`).
- Kural: zorluğun parayla aşılmaya zorlandığı anlatılıyorsa `monetizasyon` da eklenir.
- Örnek 1: Belli bir seviyeden sonra bölümlerin aşırı zorlaştığını ve aynı bölümde günlerce kaldığını söyleyen yorum.
- Örnek 2: Verilen sürenin hiçbir şekilde yetmediğini, rahatlamak yerine strese girdiğini anlatan yorum.

### `monetizasyon` — Fiyatlandırma ve para tasarımı
- Tanım: fiyatlandırma ve oyunun para üzerine kurulu tasarımının nasıl algılandığı.
- Girer: para ödemeden geçilmiyor, paketler pahalı, devam etmek için istenen altın çok, bölüm ödülleri az ya da azaltılmış, kumbara, "cimrilik".
- Girmez: ödeme ve satın alma işleminin kendisindeki sorunlar: ödeme yapıldı ürün gelmedi, izinsiz/yanlışlıkla çekim, iade, satın alma yapılamıyor (`hesap_destek`); can bekleme süresi (`can_enerji`); hata yüzünden gelmeyen ücretsiz ödül (`teknik`).
- Örnek 1: Oyunun bir yerden sonra para yatırmaya zorladığını, ücretsiz oynamanın imkânsızlaştığını söyleyen yorum.
- Örnek 2: Bölüm sonunda verilen altının çok az, devam etmek için istenen altının çok fazla olduğunu söyleyen yorum.

### `hesap_destek` — İşlem, hesap ve destek sorunları
- Tanım: ödeme işlemi, hesap ve ilerleme sorunları ile müşteri desteğiyle yaşananlar.
- Girer: ödeme yapıldı ürün gelmedi, ödeme hatası, izinsiz çekim, iade (`odeme_sorunu`); telefon değişince ya da oyun silinince baştan başlama, ilerlemenin, yıldızların ya da toplananların sıfırlanması, kayıt/yedekleme olmaması (`ilerleme_kaybi`); ban (`ban`); desteğe ulaşamama, şikâyetlere yanıt verilmemesi, sorunun çözülmesi için teşekkür (`destek`).
- Girmez: fiyatın yüksekliği ya da para harcamaya zorlanma (`monetizasyon`); hata yüzünden tek bir ödülün gelmemesi (`teknik`).
- Kural: ilerleme kaybı her zaman `hesap_destek`tir.
- Örnek 1: Telefonunu yenileyince yüzlerce bölümlük ilerlemesinin gittiğini ve geri yükleyemediğini söyleyen yorum.
- Örnek 2: Parasının çekildiğini ama aldığı paketin hesabına gelmediğini, iade talebinin de reddedildiğini söyleyen yorum.

### `can_enerji` — Can ve bekleme
- Tanım: can sayısı, canın dolma süresi ve sınırsız can ödülleri.
- Girer: can az, can geç doluyor, can bitince beklemek zorunda kalma, sınırsız can ödülünün kaldırılması ya da istenmesi.
- Girmez: can almak için istenen paranın fazlalığı (`monetizasyon`); takım arkadaşından can isteme özelliği (`etkinlik_sosyal`).
- Örnek 1: Canların çok yavaş dolduğunu, birkaç kez kaybedince uzun süre oynayamadığını söyleyen yorum.
- Örnek 2: Eskiden verilen sınırsız can ödülünün geri getirilmesini isteyen yorum.

### `etkinlik_sosyal` — Etkinlik ve sosyal özellikler
- Tanım: takımlar, sohbet, turnuvalar, ligler ve arkadaş özellikleri.
- Girer: takım/sohbet övgüsü ya da şikâyeti, diğer oyuncuların davranışı, turnuva ödüllerinin paylaşımı, etkinliklere zorlanma, sosyal özellik istekleri.
- Girmez: bozuk çalışan sosyal özellik (`teknik`); sohbet banı (`hesap_destek`).
- Kural: sohbetin ya da mesajlaşmanın bilerek kapatılması veya bölgeye göre kısıtlanması bozukluk sayılmaz; `etkinlik_sosyal`/`sikayet` yazılır (Eren, 16 Kasım 2026).
- Örnek 1: Takım arkadaşlarından kimin çevrimiçi olduğunu görebilmeyi isteyen yorum.
- Örnek 2: Sohbette başka oyuncuların hakaret ettiğini ve bir şey yapılamadığını söyleyen yorum.

### `genel` — Konu belirtmeyen genel değerlendirme
- Tanım: hiçbir konuya değinmeden oyunu beğenme (`ovgu`) ya da beğenmeme (`sikayet`).
- Girer: "çok güzel oyun", "tavsiye ederim", "berbat", "severek oynuyorum".
- Kural: sadece yorumda başka hiçbir konu yoksa yazılır. "Oyun güzel ama reklam çok" → sadece `reklam`/`sikayet`.
- Örnek 1: Oyunun çok güzel olduğunu ve herkese tavsiye ettiğini söyleyen kısa yorum.
- Örnek 2: Oyunun çok kötü olduğunu, başka hiçbir şey belirtmeden söyleyen yorum.

### `diger` — Diğer
- Tanım: hiçbir kategoriye uymayan ya da oyun hakkında bir değerlendirme içermeyen yorum.
- Örnek 1: Oyunu yeni indirdiğini ve deneyeceğini söyleyen yorum.
- Örnek 2: Oyunla ilgisi olmayan bir iyi dilek mesajı.
