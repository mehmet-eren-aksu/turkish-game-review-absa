Bir sonraki Fable etiket partisini yap.

1. `plan/taxonomy.md`'yi oku (yoksa DUR ve Eren'e Aşama 2'nin bitmediğini söyle).
2. `data/samples/fable_pool.jsonl` içinden `data/labels/fable_labels.jsonl`'da henüz olmayan ilk 100 yorumu al.
3. `data/labels/gold_*.jsonl` dosyalarını ve `data/samples/gold_pool.jsonl`'u OKUMA.
4. Her yorumu şemaya göre etiketle: 1 veya daha fazla {cat, pol, sub}. Emin olmadığın yorumların id'lerini not et.
5. Etiketleri `plan/plan.md`'deki formatta (metin YOK) bir geçici dosyaya yaz. Bir doğrulama scriptiyle kontrol et: 100 id'nin hepsi var mı, cat/pol değerleri şemada var mı, tekrar eden id var mı. Sorun yoksa `fable_labels.jsonl`'a ekle.
6. Kotayı korumak için açıklama yazma. Eren'e sadece şunu raporla: parti no, toplam etiketli sayı, bu partinin kategori dağılımı (kısa tablo), emin olunmayan id sayısı.
