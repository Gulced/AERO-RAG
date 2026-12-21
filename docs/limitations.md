# Sınırlılıklar

## Güncel durum (2026-12-22)

- Canlı asistan küçük yerel modeller kullanır; Türkçe ifade ve terim hataları sürer.
- İlgililik etiketleri ve test soruları yapay zekâ yardımcısıyla hazırlandı, insan doğrulaması yoktur.
- "Kanıt yeterli" modelin kendi kararıdır. Kaynak kimliği kısıtı anlamsal doğruluk sağlamaz; NLI kontrolü isteğe bağlı bir tahmindir.
- Ekonomik güvenlik modu prompt injection yakalamaz; Tam Korumalı mod da kusursuz değildir.
- Tarayıcı ve müzik uygulamaları açıkken 8B model diske taşınabilir ve cevap dakikalar sürebilir.
- SmolVLM2 görsel analizi `torchvision` kurulu olmadığı için tamamlanmadı; Muse çalıştırılmadı.

Aşağıdaki maddeler önceki aşamaların kayıtlarıdır; bir bölümü artık geçerli değildir.

## Önceki aşamaların kayıtları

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
- Sıralı moddaki tekil worker RSS tepe değerleri, önceki eşzamanlı mimarinin toplam RSS'iyle doğrudan karşılaştırılmadı; nicel net bellek tasarrufu iddia edilmez. Yeniden yükleme süreyi artırır.
- Oracle kaynakları PDF metninden seçilmiş fakat henüz insan kontrolünden geçmemiş provisional kaynaklardır; Oracle üretimi anlamsal kaynak doğrulaması sağlamaz. Sıralı structured modun gerçek modelle testi bellek durdurması nedeniyle yapılmadı.
- Llama 3.1 8B yalnız kısa selam ile test edildi. Büyük sistem swap-out farkı nedeniyle iki model arasında havacılık kalitesi, Oracle veya structured karşılaştırması yapılmadı; 8B'nin sistematik olarak daha iyi veya kötü olduğu söylenemez. Sıralı Structured Output yalnız mock testlerle sınandı.
- Bellek izleyicisi kısa 8B isteği sırasında görülen yüksek swap-out'u istek bitmeden durduramadı. Sonradan aşama sonu 1 GiB sistem swap-out farkı uyarısı eklendi; sayaçlar sistem genelidir ve bir sürecin tek başına neden olduğunu ispatlamaz. Her spike'ı önleyeceği garanti değildir.
- Model seçimi ve sıralı Structured Output için 36 hafif otomatik test geçti; 8B testindeki yüksek swap sonrası E5 modelini yükleyen üç entegrasyon testi bu turda tekrar çalıştırılmadı. Bu üç test önceki aşamada 27/27 tam test kapsamında geçmişti.

## Streamlit ve çalıştırma sınırları

- Son gerçek 3B arayüz denemesi aktif sistem swap-out korumasında üretimden önce durdu; güncel uçtan uca cevap testi tamamlanmış değildir.
- Atıf kimliği kontrolü, cümlenin kaynakla gerçekten desteklendiğini veya doğru olduğunu doğrulamaz. Atıfsız cevap doğrulanmış gösterilmez; bağlam ayrı listelenir.
- Geçmiş deneyler sınırlı sayıdadır, insan tarafından doğrulanmış kapsamlı bir altın standart ve doğruluk yüzdesi yoktur. Başarısız ve yarıda kalan ölçümler sonuç sayılmaz.
- Oturum sonuçları kalıcı sohbet arşivi değildir. Yükleme bileşeni belgeleri indekse eklemez. Kimlik doğrulama veya çok kullanıcılı dağıtım tasarlanmamıştır; sunucu localhost içindir.
- Görsel PDF içerikleri OCR veya multimodal analizden geçmez. Prompt Guard 2, LlamaFirewall, Llama Guard 3 1B ve Muse bileşenleri planlıdır; kurulu veya aktif kabul edilmez.

## Düşük bellek modu sınırı

Düşük bellek seçeneği henüz inference yapmaz. Kesin Llama token sayımı ve sunucunun kesme davranışı doğrulanmadığından, tahmini bayt kontrolü geçilse bile worker başlamadan işlem durdurulur. Bu bilinçli bir eksikliktir; kaynak bütünlüğü doğrulanmadan özellik tamamlanmış sayılmamalıdır. Performans veya bellek tasarrufu ölçülmedi.

## Prompt Guard sınırlamaları

Model erişimi ve gerçek inference doğrulanmadı; Türkçe resmî değerlendirme dilleri arasında değil. Eşikler kalibre edilmemiştir. Parça sınırları ve uyarlanabilir saldırılar tespit kaybına neden olabilir. Sınıflandırma skoru güvenlik garantisi, kaynak doğrulaması veya cevap doğruluğu değildir. Geliştirme kümesi sentetik ve provisional etiketlidir.

## LlamaFirewall

Regex ve gizli ASCII taraması sınırlı örüntüleri kapsar; Türkçe ve İngilizce prompt injection tespiti garanti edilmez. Model erişimi ve gerçek Prompt Guard testi yapılmadı. Süreç izolasyonu tam güvenlik sandboxı değildir.

## Gerçek güvenlik testi sınırları

Küçük, provisional geliştirme setinde Türkçe iki yanlış negatif vardır; İngilizce ölçüm bağımsız test değildir. Gerçek modelin dört örnek çıktısı LlamaFirewall custom scanner ile aktarıldı fakat tam canlı RAG akışı sınanmadı. 0,5/0,8 eşikleri kalibre edilmiş değildir. Regex ve Unicode taramaları tüm saldırıları yakalamaz.

## Llama Guard

Türkçe desteklenmiş dil olarak listelenmez ve küçük provisional kümede zararlı Türkçe cevap kaçırıldı. Safe doğruluk anlamına gelmez. Uzun bağlamda truncate/shift davranışı gerçek taşma deneyiyle doğrulanmadı; uzun veya belirsiz girdide durulur.

## Anlamsal ve görsel doğrulama

Kaynak kimliği doğrulaması anlamsal destek doğrulaması değildir. Dış modelin manuel girilen kararı bağımsız insan değerlendirmesi veya doğruluk garantisi değildir. FAA görselleri yerel çıkarıldı; OCR veya görsel model analizi yoktur.

## NLI sınırlamaları

Neutral örnekte yüksek güvenli yanlış contradiction gözlendi. Geçici skor eşiği kalibre edilmedi, sonucu bilimsel doğruluk olarak sunmaz. Türkçe/İngilizce dengeli gelişim kümesi ve eski RAG cevapları modelle değerlendirilmedi. Kaynaklar arasında zıt sınıflandırmalar insan incelemesine yönlendirilir.
