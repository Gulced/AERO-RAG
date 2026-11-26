# Teknoloji kararları

| Karar ve gerekçe | Alternatifler ve sınırlılıklar |
|---|---|
| Ollama: modeli Apple Silicon üzerinde yerel servis ve Python API ile çalıştırmak, deneylerde aynı ayarları kullanmak. | Doğrudan llama.cpp veya uzak API seçenekleri değerlendirilebilir. Yerel çalışma doğruluk veya tam güvenlik garantisi değildir. |
| Llama 3.2 3B: 16 GB bilgisayarda denenebilen küçük model ve düşük donanım gereksinimi. | Daha büyük modellerle karşılaştırma ileride yapılabilir; Türkçe resmî desteklenen diller arasında listelenmez ve küçük modelin akıl yürütme/atıf yeteneği sınırlıdır. |
| ChromaDB: Python'da yerel kalıcılık, metin, metadata ve cosine vektör sorgusunu tek prototipte birleştirir. | Milvus ölçeklenebilir dağıtık vektör veritabanı seçenekleri sunar ve dağıtım seçeneklerine göre daha fazla operasyon gerektirebilir. FAISS verimli vektör arama kütüphanesidir; belge/metadata depolaması ve uygulama yönetimi ayrıca tasarlanır. Bunlar performans karşılaştırması değildir. |
| Multilingual E5 Small: Türkçe sorguyla İngilizce belgeler arasında çok dilli arama ve küçük 384 boyutlu vektör. | Başka çok dilli embedding modelleri değerlendirilebilir. `query:` ve `passage:` önekleri kullanılır; modelin 512 token sınırı ve alan kayması başarımı sınırlar. |
| 350 token, 50 örtüşme: 512 token model sınırının altında başlangıç ve sayfa içi bağlamı koruma. | Bunlar optimize edilmiş değerler değildir; küçük parça bağlamı kesebilir, örtüşme tekrar ve maliyeti artırır. Farklı boyutlar ve arama sonuçları deneyle karşılaştırılmalıdır. |
| İlk 10 sonuçtan ilk 3'ü: basit ve tekrarlanabilir başlangıç, sınırlı bağlam. | Yeniden sıralama veya hibrit arama ilgili parçayı yükseltebilir; henüz ölçülmedi ve kurulmadı. |

Reranker birinci aşamada bulunan adayları sorgu-parça ilişkisine göre tekrar sıralar. Altıncı aşamada reranker veya otomatik dizin filtresi uygulanmamıştır. Bütün seçenekler ve kısıtlar için [kaynaklara](references.md) bakın.

## Yapılandırılmış üretim deneyi — 26.11.2026

Ollama'nın `format` alanına Pydantic'ten üretilen JSON Schema verildi. Gerekçe, serbest metindeki kaynak kimliklerini ayrıştırma sorununu azaltmak ve her iddiada kaynak listesini zorunlu kılmaktır. Python ayrıca tipleri, zorunlu alanları, boş kaynakları ve `answered`/`insufficient_evidence` tutarlılığını denetler. Alternatif serbest metin korunur (`--structured` isteğe bağlıdır); şema geçerliliği anlam doğruluğu değildir. Gerçek deneyde JSON kesilmesi, geçerli fakat soruyu tekrar eden iddialar ve desteksiz sınırlılıklar görülmüştür. Bu nedenle yeni mod varsayılan yapılmamış ve üstünlük iddia edilmemiştir.

B eski prompta yalnız JSON talimatı ekleyerek şema etkisini, C ortak kısa prompt değişikliğini, D ise C'ye yalnız `repeat_penalty=1.15` eklenmesini dener. Tüm koşullar 512 çıktı tokenı, 4096 context, 0 sıcaklık, 42 seed ve 0.9 top-p kullanır. A önceki tarihsiz koşuldan değil, önceki çalışma kaydından alınmıştır; B/C tekrar cezası açıkça göndermez, etkin varsayılan bu deneyde ayrıca ölçülmemiştir. D ayarı API tarafından kabul edilmiştir; kontrolsüz olarak birden fazla parametre değiştirilmemiştir. 256 token seçeneği ayrıca karşılaştırılmamıştır. Daha fazla çıktı değil doğru, yararlı ve kaynakça desteklenen çıktı seçimin ölçütüdür; bu küçük deney hiçbir ayarı güvenilir kazanan ilan etmeye yetmez.

## BGE reranker tasarımı — model çalıştırılması beklemede

BAAI/bge-reranker-v2-m3, resmî model kartında çok dilli bir CrossEncoder olarak sunulduğu ve Türkçe soru–İngilizce belge eşleştirmesi için aday olduğu için seçildi. Resmî lisansı Apache-2.0; model sayfası yuvarlanmış 0,6 milyar parametre, dosya listesi 2,27 GB safetensors ağırlığı gösterir. Kesin parametre sayısı ve indirilen boyut yerelde ölçülmedi. `trust_remote_code=False`, başlangıç batch 2 ve güvenli MPS→CPU fallback tasarlandı. Alternatifler arasında BAAI/bge-reranker-v2-gemma ve çok dilli başka CrossEncoder'lar vardır; bu aşamada indirilmedi veya karşılaştırılmadı.

İlk 10 aday hız ile erişim kapsamı, ilk 3 bağlam modeli kısıtlı bağlam ve maliyet arasında başlangıç tercihidir; en iyi değer oldukları kanıtlanmadı. Bi-Encoder tek başına sorgu ile pasajı ayrı temsil eder; dizin sayfası gibi anlamsal olarak yakın ama cevap vermeyen adayları üst sıralara koyabilir. Reranker bu adayları yeniden sıralamayı deneyebilir; ancak ilgili parça ilk 10'da değilse onu bulamaz, çok dillilik ve alan kaymasından etkilenebilir. Zaman/bellek maliyeti ve gerçek başarı henüz ölçülmedi.

Gerçek model yüklemesinden önce sistem swap kullanımı Ollama boşaldıktan sonra 7835,56 MiB idi. Ciddi swap durumunda durma talimatı uyarınca model indirilmedi ve yüklenmedi. Tahmini güvenlik eşiği 4 GiB kullanılmış swap olarak uygulanmıştır; kullanılan swap alanı anlık swap hızıyla aynı değildir. MPS desteği görüldü fakat BGE MPS/CPU çalışması ve yükleme/bellek maliyeti ölçülmedi.

## MiniLM reranker denemesi — 26.11.2026

BGE başlangıçta çok dilli kapasitesi nedeniyle seçilmişti; donanım maliyeti hedefi ve iki kez durdurulan bellek ön kontrolü nedeniyle daha küçük `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` seçildi. BGE'nin çalışamayacağı kanıtlanmadı; hiç yüklenmedi. MiniLM varsayılanı `src/config.py` içinde, BGE adı gelecekte açık seçim olarak korunur. Model kartı Apache-2.0 ve çok dilli CrossEncoder kullanımını belirtir. Konfigürasyonu `XLMRobertaForSequenceClassification`, 12 katman ve 384 gizli boyut gösterir. Yerelde yüklenen model **117.641.089 parametre**, indirilen safetensors dosyası **470.592.698 bayt** olarak ölçüldü. mMARCO veri kümesinin yayınlanan dil listesinde Türkçe yoktur; Türkçe–İngilizce başarısı bu dar sorgularla ayrıca değerlendirilmeli, genelleştirilmemelidir.

Parametre sayısı, kullanılan veri tipiyle birlikte ağırlıkların taban boyutunu etkiler; gerçek tepe bellek ayrıca aktivasyonları, geçici tensörleri, kütüphaneleri, OS önbelleğini ve CPU/GPU bellek paylaşımını içerir. Daha büyük model daha yüksek kaynak maliyeti ve yavaşlama getirebilir; görev kalitesi ölçülmeden her zaman daha iyi tercih olduğu söylenemez.

Yedi sorgunun önceki E5 ilk 10 adayları geçici değil, önceki deney kaydından okundu; embedding ve reranker ayrı süreçlerdeydi. CPU ve MPS batch 1 ölçümleri yapıldı; bu CPU/GPU doğruluk veya genel hız kıyaslaması değil, bu makinedeki küçük örnektir. İlişki etiketleri insan tarafından doğrulanmadığından kesin metrik üretilmedi.

## Sıralı worker ve Oracle Context

Standart `AnswerEngine` retrieval nesnesini ve seçilirse reranker'ı süreç yaşamı boyunca tutar; bu tasarım sızıntı kanıtı değildir, fakat modellerin aynı anda yerleşik kalmasına yol açabilir. İsteğe bağlı sıralı yolda retrieval, CPU reranker ve Ollama istemcisi ayrı ve kısa ömürlü worker'lardır; aralarında JSON boruları kullanılır. Ollama sunucusu worker dışında olduğundan yalnız worker'ı kapatmak yeterli değildir: istekte `keep_alive=0` kullanılır ve başarısız durumda model boşaltma denenir. Sistem süreçleri ve ayarları değiştirilmez. Eşzamanlı model ağırlıklarını azaltma hedeflenir; net bellek tasarrufu bu deneyde önceki eşzamanlı yola karşı ölçülmedi.

Guard, model aşamalarından önce kontrol eder; her worker çalışırken periyodik izleyici iki ardışık yüksek swap veya düşük bellek örneğinde worker'ı sonlandırır. Tek kısa swap sıçraması sürekli basınç kabul edilmez. Eşikler projenin muhafazakâr kararlarıdır; bellek ölçümleri tahsisleri toplayarak birleştirilmez. IPC geçici dosyası kullanılmaz. Bu deneyde 0-sıcaklık, seed 42 ve önceki RAG promptları değiştirilmedi; Structured Output sıralı yola sonradan eklendi; eski yol korunur ve gerçek karşılaştırması bellek durdurması nedeniyle yapılmadı.

Oracle kaynakları AC 120-92D fiziksel 7 (dört bileşen) ve 17. (tehlike/risk tanımları) sayfalardan seçilmiş gerçek chunk'lardır; [oracle_sources.json](../evaluation/oracle_sources.json) içinde `provisional_unreviewed` olarak işaretlenmiştir. Atıf kimliği kontrolü yalnız modelin ürettiği kimlikleri değerlendirir; bağlama verilen kaynaklar model atfı sayılmaz.

## Llama 3.1 8B karşılaştırma tasarımı

Önceki 3.2 3B denemelerinde Türkçe anlatım ve kaynak atfı sorunları görüldüğü için 3.1 8B Q4_K_M alternatifinin aynı iki soruda incelenmesi planlandı. 8B seçimi daha yüksek kalite hipotezidir, garanti değildir. Karşılaştırma yalnızca parametre sayısını yalıtmaz: model sürümü, eğitim, mimari ayrıntıları ve quantization etkileri de olabilir. Bellek ve süre maliyeti kaliteyle birlikte değerlendirilmelidir. Önceki yedi soru gelişim verisidir ve bağımsız test değildir.

Llama 3.1 8B ve Llama 3.2 3B resmî destek dilleri arasında Türkçe listelenmediğinden Türkçe üretim kalitesi bu projenin özel riskidir. Oracle Context doğrudan ilgili provisional parçayla üretimi inceleyerek retrieval ve generation hatalarının olası kaynaklarını ayırmaya yardımcı olur; kaynak doğruluğunu veya anlamsal uyumu garanti etmez. BGE, başka model ve ücretli API kullanılmaz.

8B ilk denemede kısa selam üretebildi, ancak o aşamada sistem genelinde 2.342,81 MiB swap-out farkı ölçülünce kalite karşılaştırması durduruldu. Model dosyası 4,92 GB, Ollama'nın anlık raporladığı çalışma boyutu 5,28 GB idi; bu iki değeri ve sistem genel swap hareketini birbiriyle aynı ölçüm olarak yorumlamıyoruz. Sıralı structured yol aynı mevcut Pydantic şemalarını seçilen modelle kullanacak şekilde eklendi; gerçek iki model deneyi başlatılmadı. Kullanıcı kaynaklarını ve önceki kayıtları değiştirmeden devam ettirilebilir dosyalar hazırlandı.

Llama 3.1 8B Instruct Temmuz 2024 model ailesinin 8B metin modelidir; Llama 3.2 3B Instruct Eylül 2024'te duyurulan daha küçük metin modelidir. Meta model kartlarında 3.2 3B yaklaşık 3,21B ve 3.1 8B yaklaşık 8B parametredir; her iki ailenin de temel metin sürümleri uzun bağlamı destekler, bu deneyde iki model için Ollama `num_ctx=4096` sabitlendi. Yerel kayıtlar her iki kullanılan sürüm için Q4_K_M raporladı. Modelin duyurulan azami bağlamı bu deneyde belleğe ayrılan 4096 bağlamla karıştırılmamalıdır. Sürüm farkları nedeniyle kalite farkını tek başına parametre sayısına bağlamak mümkün değildir.

## Streamlit arayüzü ve seçim gerekçeleri (11. aşama)

Streamlit, mevcut Python backend'inin ek frontend paketi gerektirmeden etkileşimli araştırma arayüzü olarak kullanılmasını sağlar. Kullanıcı etkileşimlerinde betiğin yeniden çalışması ve oturuma ait `session_state`, bitmiş sonuçların saklanması için dikkate alındı; model nesneleri oturum durumunda tutulmaz. FastAPI gibi bir HTTP API ve ayrı web istemcisi daha bağımsız bir istemci mimarisi sunabilir; ek servis ve arayüz geliştirme maliyeti bu prototipin kapsamına alınmadı. Streamlit yalnızca localhost üzerinde sunulur.

Varsayılan Llama 3.2 3B ve Sequential Model Execution seçildi: retrieval ve reranker ayrı çalışan süreçlerde kullanılır; LLM isteğinde `keep_alive=0` ile belleğin uzun süre tutulması azaltılmaya çalışılır. Bellek ve swap denetimleri korunur; tek seferde bir ağır sorgu için yerel kilit kullanılır. 8B, önceki swap olayı nedeniyle arayüzde devre dışıdır. Structured Output deneysel seçenektir, doğruluk iddiası değildir.

## Prompt Guard seçimi

86M, 22M'nin çok dilli ön eğitimi bulunmaması nedeniyle Türkçe/İngilizce prototip için aday seçildi; Türkçe performansı doğrulanmış değildir. CPU üzerinde ayrı worker ve sıralı yürütme bellek çakışmasını azaltmayı hedefler; 22M daha küçük alternatif olarak araştırılabilir. Fail-closed korumalı mod model yokluğunda yanıtsız kalma pahasına sessiz korumasız devamı önler.

## Prompt Guard gerçek model seçimi

Çok dilli taban nedeniyle seçilen 86M backbone, embeddinglerle 278.810.882 parametredir; yerel CPU ve ayrı worker kullanılır. Meta onayıyla model indirildi, 22M indirilmedi. İkili logit sırası Meta resmî yardımcı koduna dayanır. Eşikler provisional ve Türkçe yanlış negatifler nedeniyle güvenlik garantisi yoktur.

## Llama Guard seçimi

Yerel Ollama 1B Q8_0 seçimi mevcut sıralı API ile ayrı tam hassasiyetli ağırlık indirmeden uyum sağlar. Ayrı guard kontrolü isteğe bağlıdır; Prompt Guard saldırı kontrolünün yerine geçmez. Türkçe resmi destek listesinde değildir ve küçük testte yanlış negatif gözlendi.
