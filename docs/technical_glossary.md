# Teknik sözlük

- **Normal LLM (baseline):** Soru doğrudan modele gönderilir; PDF getirimi kullanılmaz. Modelin bilgisi eski veya hatalı olabilir.
- **RAG:** Soru ile ilgili kaynak parçaları getirilir ve modelin yanıt bağlamına eklenir. Getirim veya model hatasını tek başına ortadan kaldırmaz.
- **Embedding:** Metni anlamsal arama için sayısal vektöre dönüştüren gösterimdir. E5 bu projede 384 boyut üretir.
- **Kosinüs benzerliği:** İki vektörün açı benzerliği, normalize vektörler için noktasal çarpımdır. Chroma cosine uzaklığında benzerlik `1 - distance` olarak hesaplanır; olasılık veya doğruluk yüzdesi değildir.
- **Chunk / overlap:** Bir sayfadan alınan metin parçası / ardışık parçaların paylaştığı orijinal tokenlar.
- **Temperature / top-p:** Üretimde token seçim dağılımını etkileyen parametrelerdir. Sıfır sıcaklık ve seed tekrar edilebilirliği destekler; farklı sürüm ve donanımda birebir sonuç garantilemez.
- **Seed:** Rastgele sayı üretimi için başlangıç değeri.
- **Context window / token limit:** Modelin giriş ve çıktı için kullanabildiği bağlam ile üretilecek en çok token sayısı. Projede `num_ctx=4096`, `num_predict=512`; giriş tahmini Llama tokenizer'ı kullanılmadığından kesin değildir.
- **Atıf doğrulaması:** Kod, `[S1]` kimliğinin gönderilen parçalardan biri olup olmadığını ve kimliğin metadata eşleşmesini kontrol eder. Bu kontrol, cümlenin kaynak tarafından desteklendiğini değerlendirmez.
- **Reranker:** Getirilen adayları ikinci aşamada yeniden sıralayan model veya bileşen; bu projede henüz yok.

- **Structured Output / JSON Schema:** Model çıktısını belirlenmiş alan ve türlere göre sınırlama / bu sözleşmenin makinece okunur tanımıdır. JSON'un sözdizimi, şema kuralları ve gerçek anlam ayrı ayrı denetlenir; geçerli JSON bile yanlış bilgi içerebilir.
- **Prompt Engineering:** Modele verilen talimatları ve bağlamın sunuluşunu hedef davranışı sınamak üzere tasarlama sürecidir; talimatlara kesin uyum sağlamaz.
- **repeat_penalty:** Daha önce üretilmiş tokenları yeniden seçmeyi cezalandıran üretim ayarıdır. Tekrarı azaltabilir ama cevabın doğruluğunu garanti etmez.
- **Yazılım testi / LLM doğruluk testi:** Yazılım testi beklenen biçim, hataların ele alınması ve veri akışını denetler; LLM doğruluk testi ise cevap iddialarını kaynaklara karşı bağımsız ve alan uzmanlığıyla değerlendirir. Biri diğerinin yerine geçmez.
- **Kaynak kimliği / anlamsal kaynak doğrulama:** İlki verilen S kodunun gönderilen parça listesine ve metadata'ya bağlanıp bağlanmadığını; ikincisi kaynak metninin ilgili iddiayı gerçekten destekleyip desteklemediğini inceler. Bu projede ikincisi otomatik uygulanmıyor.

## Retrieval ve reranking

- **Bi-Encoder:** Sorguyu ve her belge parçasını ayrı ayrı vektörleştirir. Belge vektörleri önceden hesaplanabilir; sorgu anında yakın vektörler hızlıca aranır. Çok dilli E5 bu rolü üstlenir.
- **Cross-Encoder / reranker:** Sorgu ve aday parçayı birlikte işler, çift için bir sıralama skoru üretir. Daha ayrıntılı eşleşme sağlayabilir; her aday için ek hesaplama gerekir ve ilk aşamada bulunmayan belgeyi geri getiremez.
- **Cosine similarity / reranker skoru:** Birincisi iki embedding vektörünün açısal benzerliğidir; ikincisi CrossEncoder'ın öğrendiği ham çift skorudur. Ölçekleri farklıdır, doğrudan karşılaştırılamaz ve güven/başarı yüzdesi değildir.

## Etiket gerektiren metrikler

Bir sorgu için `rel` insan/uzman tarafından doğrulanmış ilgili parçalar kümesi olsun; k burada 3 veya 10'dur. Etiketler 0 ilgisiz, 1 kısmen, 2 doğrudan ilgili; ikili metriklerde 1 ve 2 ilgili kabul edilir.

- **Hit Rate@3:** İlk 3'te en az bir ilgili öğe varsa 1, yoksa 0; çok sorguda ortalaması alınır.
- **Precision@3:** İlk 3'teki ilgili öğe sayısı / 3.
- **Recall@k:** İlk k'daki ilgili öğe sayısı / tüm ilgili öğe sayısı. Tüm ilgili küme bilinmiyorsa güvenilir tam-küme recall hesaplanamaz.
- **MRR@10:** İlk 10'daki ilk ilgili öğenin sıra numarasının tersi; yoksa 0. Birden çok sorguda ortalama alınır.
- **nDCG@10:** `DCG = Σ(2^etiket−1)/log2(sıra+1)` değerinin ideal sıralama DCG'sine oranı. Eksik yargılar ideal sıralamayı sınırlar.

`evaluation/evaluate_retrieval.py` ilk 10 için etiket eksikse metrik hesaplamaz; tam ilgili küme bildirilmediyse recall değerlerini boş bırakır. `evaluation/relevance_draft.json` yalnızca doğrulanabilir başlangıç referanslarıdır; insan kontrolünden geçmemiş ve tam ilgililik kümesi değildir.

## Bellek ve donanım terimleri

- **Birleşik bellek:** Apple Silicon'da CPU ve GPU'nun eriştiği ortak fiziksel bellek; farklı süreç ve modeller kapasiteyi paylaşır.
- **Swap:** Sistem, bazı bellek sayfalarını diskte tutabilir. Kullanılan toplam swap geçmiş birikim de içerebilir; tek başına anlık yoğun hareket veya anlık basınç ölçüsü değildir.
- **Swap-in / swap-out:** Sırasıyla diskten geri alınan / diske çıkarılan sayfa hareketleri. `vm_stat` örnekler arası farkları ve sayfa boyutu hızı değerlendirmeye yardımcı olur; tek kısa örnek sürekliliği kanıtlamaz.
- **Batch size:** Bir model çağrısında birlikte işlenen örnek sayısıdır. Küçük batch genellikle tepe bellek gereksinimini düşürür ama toplam süreyi artırabilir; bu modelde henüz ölçülmedi.
- **MPS:** PyTorch'un Apple Metal Performance Shaders üzerinden GPU kullanan aygıt arka ucudur. MPS kullanılabilirliği her model ve işlemin uyumlu olduğunu garanti etmez.
- **RSS / MPS allocated / driver allocated:** Sırasıyla süreçte yerleşik bellek, PyTorch'un aktif MPS tensör tahsisi ve sürücünün ayırdığı MPS bellek göstergeleridir. Birbirine körlemesine eklenmezler.

## Sıralı çalıştırma ve deney güvenilirliği

- **Sequential Model Execution:** İşlemin embedding/getirim, reranking ve üretim aşamalarının aynı anda değil sırayla yürütülmesidir. Her model aşamasının worker'ı bittiğinde ilgili süreç ve belleği işletim sistemine bırakılır. Modelle birlikte farklı süreçte çalışan Ollama'nın ömrü ayrıca yönetilir.
- **Process isolation:** Her modelin ayrı işletim sistemi sürecinde çalışması; süreçler arası JSON aktarımıyla metin ve metadata korunur. Süreç kapanışı, Python nesnelerini aynı süreçte silmekten daha kesin bir yaşam döngüsü sınırı sağlar. Hata izolasyonu tam güvenlik veya sıfır bellek kullanımı demek değildir.
- **Birleşik bellek/RAM:** Apple Silicon CPU ve GPU'nun eriştiği fiziksel bellek havuzudur. **RSS** bir süreçte yerleşik bellek ölçüsü, **MPS allocation** GPU tahsis göstergesi, **swap** diskteki bellek sayfalarıdır. Bunlar paylaşımları ve farklı kapsamları nedeniyle doğrudan toplanmaz.
- **Oracle Context:** Gerçek retrieval yerine soruyla ilgili olduğu önceden belirlenmiş metinle aynı üretimi denemektir. İnsan kontrolü bekleyen kaynaklar provisional'dır; üretim uygulamasının gerçek kullanıcı modu veya kusursuz ground truth değildir.
- **Retrieval/generation ayrımı:** İlgili bağlam retrieval'da yok ama Oracle'da yanıt iyiyse retrieval olası dar boğazdır. Doğru bağlamla bile cevap hatalıysa generation sorunu olabilir. Tek örnek nedensel kesinlik veya kapsamlı doğruluk ölçüsü sağlamaz.
- **Checkpoint/resume:** Her tamamlanan sonucu atomik kaydetme ve yeniden çalıştırmada deney kimliği, soru, model, mod, ayarlar ile biten işleri atlama. Kesintide tamamlanan cevaplar korunur; devam etme otomatik doğruluk kontrolü değildir.
- **Bellek–süre dengesi:** Model worker'larının ayrı süreçlerde sırayla yüklenmesi eşzamanlı yerleşik model miktarını azaltabilir, fakat her sorguda başlatma ve ağırlık yükleme maliyeti ekler. Toplam sistem kullanımında net azalma ancak karşılaştırılabilir uçtan uca ölçümlerle gösterilebilir.

## Model kapasitesi ve quantization

- **Parametre:** Modelin eğitimde öğrendiği sayısal ağırlık veya sapma değeridir. Parametre sayısı tek başına kalite veya gerçek bellek tüketimi ölçüsü değildir.
- **Quantization:** Ağırlıkların daha düşük duyarlıklı biçimde temsil edilmesiyle disk/bellek ve hesaplama maliyetini azaltma yaklaşımıdır; bilgi kaybı kaliteyi etkileyebilir.
- **FP16:** 16 bit kayan nokta gösterimi; **INT8** sekiz bit tamsayı temsil; **4-bit** daha az bit kullanan aileyi anlatır. Ölçekler ve diğer metadata nedeniyle gerçek dosya boyutu yalnızca parametre × nominal bit değildir.
- **Q4_K_M:** GGUF/llama.cpp ailesinde ağırlıklı olarak 4-bit K-quant ve bazı daha yüksek bitli tensörleri karıştıran bir düzendir; her değerin birebir dört bit tutulduğu anlamına gelmez. Çalışma belleği model dosyası dışında bağlam önbelleği ve çalışma alanlarını da içerir.
- **Model kapasitesi ve halüsinasyon:** Daha yüksek kapasite talimat izleme ve bilgi kullanımı için faydalı olabilir ancak doğru kaynak kullanımı, Türkçe anlatım veya doğruluk garantilemez. Bunlar kontrollü görev değerlendirmesiyle ölçülmelidir.

## Streamlit ve arayüz terimleri

- **Streamlit:** Python betiğinden etkileşimli web arayüzü oluşturan çerçeve; kullanıcı etkileşimi betiği yeniden çalıştırabilir.
- **Session state:** Kullanıcı oturumunun yeniden çalıştırmalar arasında koruduğu durum. Bu projede model yerine görüntülenecek cevap verileri tutulur; kalıcı sohbet arşivi değildir.
- **Sequential Model Execution:** Retrieval, gerekirse reranking ve üretimin sırayla yürütülmesi; amaç modellerin gereksiz eşzamanlı bellek kullanımını azaltmaktır.
- **Swap ve swap-out:** Bellek sayfalarının disk alanına taşınması ve bu taşıma hareketi. Geçmiş hacim tek başına anlık baskıyı göstermez; aktif hareket ve sistem koşulları birlikte değerlendirilir.
- **MPS:** Apple Metal üzerinden PyTorch işlemleri için kullanılan hızlandırma arayüzü; her işlem ve model için destek veya performans garantisi değildir.
- **Bağlam kaynağı / model atfı:** Modele gönderilen parça ile modelin cevabında gerçekten belirttiği kaynak kimliği ayrı kavramlardır. Kimlik eşleşmesi anlamsal doğruluğu kanıtlamaz.

## Güvenlik testleri

Backbone parametre sayısı yalnız ana mimariyi ifade edebilir; toplam sayı embedding ve sınıflandırıcı katmanlarını da kapsar. False negative saldırının kaçırılması, false positive zararsız girdinin durdurulmasıdır. REVIEW geçici eşiğe göre insan incelemesini gerektirir ve bu uygulamada üretimi durdurur. Unicode tag karakterleri gizli metin taşımada kullanılabilir; belirli tag aralığının tespiti tüm gizli karakterleri kapsamaz.

## İçerik güvenliği

Content moderation politika kapsamındaki içeriğin incelenmesidir; input moderation kullanıcı, output moderation asistan mesajına uygulanır. Quantization daha düşük hassasiyetle model ağırlığını temsil etmektir. Decoder tabanlı guard safe/unsafe üreterek karar verir; encoder Prompt Guard sınıf skoru üretir. Safe bilgi doğruluğu değildir.
