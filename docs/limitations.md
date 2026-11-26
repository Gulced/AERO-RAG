# Sınırlılıklar

- Akademik prototiptir; gerçek uçuş kararlarında kullanılmamalıdır. Aviation Safety ile kasıtlı tehditlere yönelik Aviation Security farklıdır.
- İki İngilizce FAA belgesi tüm havacılık alanını kapsamaz; belgelerin güncelliği ve yerel mevzuata uygulanabilirliği ayrıca değerlendirilmelidir.
- PDF görselleri OCR olmadan eksik kalabilir. Sayfa başlığı temizliği, okuma sırası ve basılı sayfa etiketleri kusursuz değildir.
- İlk üç sonuç içinde dizin, kısaltma ve ilgisiz parçalar bulunabilir; çok dilli retrieval hataları beklenir. Similarity doğruluk veya güven değildir.
- Prompt içinde JSON ile sınırlandırılmış belgeler güvenilmeyen veri olarak işaretlenir, ancak bu tek başına prompt injection savunmasını garanti etmez.
- Modelin dil ve kaynak kullanımı hatalı olabilir; uydurulan kimlikleri tespit eden kontrol, iddia-kaynak anlamsal desteğini doğrulamaz. Kimlik biçimi `[S1]` veya `[S1, S2]` şeklindeki atıflar taranır; diğer biçimlerdeki uydurmalar kaçabilir.
- Giriş sınırı tahmini, sistem metni ve kaynakların karakter uzunluğunun yarısına sohbet için 128 token payı ekler; Llama tokenizer sayımı değildir ve kesin bir üst sınır sağlamaz. `num_predict` için ayrıca bütçe ayrılır. Ollama prompt_eval_count isteğin ardından elde edilir; olası kesilmeyi tek başına kanıtlamaz.
- Kaynak yoksa sabit yetersiz bilgi yanıtı döner. Kaynak bulunduğunda modelin kaynak dışı bilgi üretmeyeceği veya ilgili bütün iddialara atıf koyacağı garanti edilemez.
- Reranker, güvenlik modelleri, Muse ve Streamlit henüz entegre değildir.
- Yapılandırılmış çıkışta da sözdizimi bozuk, kesilmiş veya şemaya aykırı çıktı görüldü. Hatta şemaya uyan bir `text` alanı yalnızca soruyu tekrarlayabilir; `limitations` alanında da desteksiz iddia üretilebilir. Kimliklerin varlığı bu sorunları çözmez.
- Yapılandırılmış deneyde tekrar ölçümü basit beş sözcüklü dizi tekrarı taramasıdır; kısa ortak teknik ifadeleri de sayabilir, anlamsal tekrarları kaçırabilir. Dil gözlemleri otomatik işaretlerdir, insan değerlendirmesi değildir.
- B/C/D aynı eski retrieval parçalarıyla test edildi; getirim sonuçları bağımsız olarak yeniden iyileştirilmedi. A önceki çalışmadan gelir, bu yüzden zamanlama eş zamanlı bir ölçüm değildir.
- BGE modeli sistemdeki yüksek swap nedeniyle indirilmedi veya çalıştırılmadı. Reranker sıralaması, hız, gerçek bellek tüketimi ve reranked RAG cevapları henüz bilinmiyor. Mock sonuçları gerçek model başarısı değildir.
- İlk 10 adaydan sonra yapılan reranking ilgili belgeyi bulamazsa erişim başarısızlığını çözmez; başka dil, eksik OCR, dizin/görsel ve kesilmiş bağlam sonucu etkileyebilir. Modelin ham skoru olasılık değildir.
- `relevance_draft.json` etiketleri sayfa düzeyinde, provisional ve eksiktir; insan gözden geçirmesi yapılmadı. Mevcut taslakla metrik veya güvenilir recall üretilmedi.
- MiniLM'in mMARCO eğitim veri kümesinin yayınlanan dilleri arasında Türkçe listelenmez; Türkçe–İngilizce performansının yedi gelişim sorusundan öte kanıtı yoktur. Kullanılan adaylar önceki E5 denemesinden kayıtlıdır, bu tur yeni retrieval ölçülmedi.
- Llama karşılaştırması yüksek swap nedeniyle yalnızca beş çıktıdan sonra kesildi; gerçek reranked_rag CLI hattı LLM ile uçtan uca doğrulanmadı. E5 yeniden yükleyen üç entegrasyon testi bu bellek olayından sonra çalıştırılmadı.
