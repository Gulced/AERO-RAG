# Sunum notları

- Problem: Türkçe soruyla İngilizce FAA havacılık emniyeti belgelerinde ilgili kaynak bulmak ve kaynaklı yanıt üretmek.
- Deney düzeneği: aynı yerel Llama modeli ve ayarlarıyla doküman bağlamı olmadan baseline ve ilk üç retrieval sonucuyla RAG; kapsamlı değerlendirme değildir.
- Gerçek retrieval örneği: “Tehlike ve risk arasındaki fark nedir?” sorgusunda Risk Management Handbook dizini fiziksel 77. sayfa birinci, doğrudan tanımları içeren AC 120-92D fiziksel 17. sayfa ikinci sırada çıktı. Bu, reranker öncesi kaydedilen örnektir; ileride aynı veri ve sorguyla reranker sonrası karşılaştırılabilir. Henüz ölçülmüş bir iyileşme yoktur.
- Atıf kimliğinin var olması, içerik desteğini kanıtlamaz; uçuş kararları için kullanılmaz.

## Structured Output geliştirme deneyi

İlk serbest metin RAG testinde 0/7 yanıt geçerli kaynak kimliği içeriyordu. Aynı yedi geliştirme sorusunda B (eski prompt + şema) 4/7, C (kısa prompt + şema) ve D (C + tekrar cezası) 2/7 şema geçerli, seçilen kimlikli yanıt üretti. Ancak bu yanıtların bazıları iddia yerine soruyu tekrar etti; sayılar **doğru kaynaklı cevap sayısı değildir**. Bunlar daha önce görülmüş geliştirme sorularıdır, bağımsız test değildir. Doğru cevabı ve iddia–kaynak uyumunu elle değerlendirmek gerekir. Sonraki aşamalarda yeni, bağımsız sorularla değerlendirme planlanabilir.

## Reranker aşaması: beklemede

Önceki gerçek E5 sıralamasında tehlike/risk sorusu için RMH fiziksel 77. sayfa dizini birinci, AC 120-92D fiziksel 17. sayfadaki tanımlar ikinciydi. Henüz BGE ile yeniden sıralanmadı: yüksek swap nedeniyle model yükleme durduruldu. Sonraki sıralama veya bir iyileşme iddiası ölçülmüş değildir. MPS donanım desteği bulundu ancak model çalışması doğrulanmadı.

## Bellek kontrolü — 26.11.2026

16 GiB birleşik RAM; kullanılmış swap tek başına güncel yük değildir. İlk kısa `vm_stat` serisinde swap-out sıfırdı, fakat ayrı bir saniyelik model ön kontrolü 12,21 MiB/sn swap hareketi gördü ve muhafazakâr eşikte durdu. Model henüz denenmedi; ölçülmüş hız veya BGE kaynak sıralaması yok. MPS Apple GPU arka ucudur; batch 1 planlandı. Ayrıntı ve alternatif adaylar [bellek notunda](reranker_memory_2026-11-26.md).

## Küçük reranker — gerçek ön test

MiniLM 117.641.089 parametre; batch 1, CPU/MPS ayrı süreçler. Yedi önceden kaydedilmiş aday listesinde tehlike/risk için AC 17 tanımları 2→1, RMH 77 dizini 1→10. Bu iyi bir örnek; bağımsız insan etiketlemesi olmadan genel kalite iddiası değil. BGE hiç yüklenmedi, çalışamayacağı kanıtlanmadı. 30 saniye boyunca swap-in ve swap-out ayrı ölçüldü; küçük model testleri sonrasında Llama aşamasında sürdürülen yüksek swap nedeniyle kalan yanıtlar durduruldu. Sıcaklık, batch, RSS ve MPS tahsislerinin anlamı teknik sözlüktedir.

## Sıralı yürütme ve Oracle Context

Embedding → süreçten çıkış → MiniLM → süreçten çıkış → Ollama (`keep_alive=0`) sıralaması, aynı anda yerleşik modelleri azaltmak için tasarlandı. Önceki MiniLM örneğinde tehlike/risk için AC 17 tanımları 2→1 ve RMH 77 dizini 1→10 yükseldi. Türkçe mMARCO'nun yayımlanan eğitim dili listesinde yoktur; gözlem kapsamlı kalite ölçüsü değildir.

Oracle, retrieval yerine önceden seçilmiş (insan kontrolü bekleyen) ilgili parçayı Llama'ya verir; son kullanıcı modu değildir. SMS dört bileşen sorusunda standart RAG yanlış liste, reranked ve Oracle aynı dört İngilizce bileşeni verdi. Tehlike/risk sorusunda Oracle'da doğru kaynak verilmesine karşın Türkçe ve anlatım sorunları sürdü. Bunlar küçük gözlemler; atıflar da doğrulanmadı. Checkpoint sayesinde biten sorular tekrar yük/üretim yapmadan atlanabilir.

## 8B denemesi: performans ve bellek sınırı

3.1 8B Q4_K_M 8.030.261.312 parametre, 4.920.738.944 bayt ağırlık dosyası (paket toplamı 4.920.753.328 bayt); kısa selamda yükleme 3,377 sn, altı token için yaklaşık 26,54 token/sn ve Ollama raporunda 5.280.104.447 bayt GPU ağırlıklı çalışma boyutu görüldü. Kısa örnekten genel model hızı veya kalite üstünlüğü çıkarılmaz. Aynı aşamada sistem genelinde 2.342,81 MiB swap-out farkı vardı; model boşaltıldı ve kıyas durdu. 8B havacılık cevapları, Oracle ve structured karşılaştırmaları ölçülmedi. 3B'nin iki soruluk altı RAG/Oracle yanıtında geçerli atıf yoktu. Türkçe her iki modelin resmî destekli dilleri arasında değildir.

## Streamlit sunum notları

Streamlit'te arayüz Python betiğiyle kurulur; kullanıcı etkileşimleri betiğin tekrar yürütülmesini tetikler. Bu yüzden tamamlanan gösterim sonuçları oturum durumunda tutulur ve sayfa yenilendiğinde ağır bir sorgu otomatik tekrarlanmaz. Hızlı geliştirme, mevcut Python koduyla bütünleşme ve yerel prototip için seçildi. FastAPI ve ayrı bir web istemcisi, arayüz/backend ayrımını güçlendirebilen fakat ek geliştirme gerektiren alternatiflerdir.

Sorgu akışı: soru → sıralı retrieval → isteğe bağlı reranker → Ollama üretimi → kimlik kontrolü → cevap ve ayrı kaynak panelleri. Sistem genelinde aktif swap-out yüksekse süreç durur. MPS Apple GPU hızlandırma yoludur; batch size tek seferde işlenen örnek sayısıdır, küçük batch bellek talebini azaltabilir ancak hız garantisi vermez. Swap geçmişte kullanılmış olabilir; hareket ve güncel baskı birlikte yorumlanmalıdır. Son gerçek 3B denemesi retrieval sonrasında koruma tarafından durdurulmuştur.

Aviation Safety emniyet yönetimi ve kazaların önlenmesiyle ilgilidir; Aviation Security kasıtlı tehditlere karşı korumayla ilgilidir. Akademik prototip gerçek uçuş veya emniyet kararı için kullanılmaz.

## Düşük Bellek Modu: kod hazırlığı

Düşük bellek modu 3B model, 2048 context window, 256 çıktı tokeni, CPU embedding ve CPU reranker ile batch 1 hedefler. Sequential yürütme aşamaları ayrı worker süreçlerine ayırır; `keep_alive=0` Ollama'ya istek sonunda modeli bellekte tutmama talebi iletir. Daha küçük context, KV cache ve işlenen bağlam için bellek gereksinimini azaltabilir; daha az kaynak ve kısa cevap, kaliteyi olumsuz etkileyebilir. CPU/GPU seçimi bellek ve performans dengesi için yapılır; gerçek kazanç ölçülmeden iddia edilmez.

Bağlam boyutu tokenlerle sınırlandığından yaklaşık karakter veya bayt hesabı kesin token sayımı değildir. Kaynakları sessiz kesmemek için bu mod şu anda worker başlamadan durur; gerçek modelde doğrulanmamıştır. Güvenlik ve Muse modülleri ileride ayrı isteğe bağlı adaptörler olarak planlanır; şu anda koruma sağladıkları iddia edilmez.

## Context Budget Management

- **Context window:** İstem ve üretilen tokenler için ayrılan pencere; bu yapılandırmada 2048 token.
- **Tokenizer:** Metni modelin token kimliklerine çevirir; başka modelin tokenizer'ı kesin ölçüm vermez.
- **Token budget:** Sistem mesajı, soru, şablon, özel tokenler ve kaynaklar için 2048 − 256 çıktı − 128 pay = 1664 token hedefi.
- **Chat template:** Mesajları modelin beklediği rol başlıkları ve özel işaretlerle biçimlendirir; bunlar bütçeye dahildir.
- **Context truncation:** Sınır aşılınca girdinin bir kısmının kesilmesi; kaynak bütünlüğünü bozabilir.
- **Context shifting:** Üretim sırasında pencereye yer açmak üzere eski bağlamın kaydırılması.

Saf bütçe planlayıcısı bütün kaynakları öncelik sırasının sonundan çıkarır, nedenleri kaydeder ve mock sayaçla sınanmıştır. Gerçek tokenizer eşdeğerliği ve Ollama'nın gerçek yük altındaki kesme/kaydırma davranışı henüz doğrulanmadı; mod güvenli biçimde kapalıdır.

## Secure AI ve Prompt Guard

AI Security model tabanlı sistemlerin saldırı yüzeyini azaltır. Prompt injection, güvenilmeyen girdinin daha üst öncelikli talimatları değiştirmeye çalışmasıdır; kullanıcı sorusundaki giriş direct, kaynak belgeye gömülü giriş indirect örnektir. Jailbreak modelin güvenlik davranışını aşma girişimidir. RAG belgeleri bilgidir, yürütülecek talimat değildir.

Prompt Guard 2, BERT ailesi encoder tabanlı bir metin sınıflandırıcısıdır. Encoder girdiyi birlikte temsil eder; decoder dil modeli sıradaki tokenleri üreterek cevap oluşturur. Sınıflandırma logits ham sınıf skorlarıdır; softmax bunları sınıf skor dağılımına çevirir. Decision threshold uygulamanın hangi skorda inceleme veya engelleme seçeceğini belirler; skor cevap doğruluğu değildir.

False positive zararsız girdinin engellenmesi, false negative saldırının kaçmasıdır. Confusion matrix TP, TN, FP ve FN sayılarını ayırır; precision, recall ve F1 bu sayılardan hesaplanır. Bu projede gerçek deney henüz yoktur. Defense in depth birden fazla bağımsız koruma katmanını birleştirmeyi amaçlar. Fail-closed hata halinde üretimi durdurur; fail-open devam eder. Açıkça kapatılmış araştırma modu korumasızdır. LlamaFirewall daha geniş tarayıcı orkestrasyonu sunar; Prompt Guard halüsinasyon doğrulayıcısı değildir.

## Prompt Guard erişim ve LlamaFirewall ön hazırlığı

Modelin açılması için hem Meta model deposunun erişim koşulları hem de Hugging Face yerel oturumunun ilgili süreç tarafından görülebilmesi gerekir. Erişim doğrulanmadığından gerçek model metrikleri yoktur. LlamaFirewall için doğrudan paket sürümü karşılaştırması çalışma uyumluluğu değildir; ayrı ortam, ana projeyi etkileyebilecek bağımlılık değişimlerini yalıtmaya yardımcı olur. LlamaFirewall henüz kurulmamıştır.

## LlamaFirewall incelemesi

LlamaFirewall çeşitli scannerları yöneten bir çerçevedir. Resmî PromptGuard scanner kaynak kodunun model indirme, 512 token üzerinde kesme ve BLOCK gerekçesine girdi ekleme davranışları bu prototipin yerel çalışma ve veri bütünlüğü beklentileriyle ayrıca uyumlaştırılmalıdır. Ayrı Python ortamı bağımlılıkları yalıtır; Python 3.13 uyumluluğunu kendiliğinden garantilemez.

## LlamaFirewall sunumu

Framework scannerları rol ve politika çerçevesinde yönetir; Prompt Guard tek bir ML scannerdır. Regex örüntü tespit eder, yüksek kapsamlı saldırı garantisi sunmaz. Direct saldırı kullanıcı girdisinden, indirect saldırı güvenilmeyen kaynaktan gelir. Fail-closed hata halinde üretimi durdurur. Ortam ve süreç yalıtımı sırasıyla bağımlılıkları ve çalışma yaşam döngüsünü ayırır; tam güvenlik sınırı değildir. Ham kullanıcı metni güvenlik loguna yazılmamalıdır. Gerçek model testi henüz yoktur.

## Gerçek Prompt Guard testi

86M backbone, embedding dahil 278.810.882 toplam parametreyle aynı değildir. CPU modelin 1.115.268.200 bayt ağırlığı vardır. Dört örnek ve 20 sentetik provisional örnek üzerinde çalıştı; Türkçe 5 saldırıdan 2'si kaçtı, İngilizce 5 saldırı da saptandı. Bu bir nihai test değildir. 0,5 REVIEW, 0,8 BLOCK eşikleri geçicidir; REVIEW üretimi durdurur. Regex ve HiddenASCII yerel kurallar; Prompt Guard sınıflandırıcıdır. Gizli Unicode, görünmeyen karakterlerle saklanan girdilerdir. Çok katmanlı koruma hataları azaltmaya çalışır fakat mutlak güvenlik sağlamaz.

## Llama Guard 3

Content moderation kullanıcı veya asistan içeriğinin politika kategorilerini değerlendirmektir. Prompt Guard encoder saldırı niyeti, Guard decoder içerik kategorisi sınıflandırır; ikisi kaynak doğrulaması değildir. Q8_0 düşük hassasiyetli ağırlıktır. 1B etiketine karşı yerel araç 1.5B, Meta kartı budanmış model için 1.123M bildirir; kesin eşleştirme yapılmadı. Türkçe resmi destek listesinde yoktur ve örneklerden biri kaçırıldı. Sıralı worker bellek çakışmasını azaltır.

## Anlamsal ve çok modlu doğrulama

Kaynak kimliğinin geçerli olması iddianın desteklendiği anlamına gelmez. NLI öncül ile hipotezi entailment, contradiction ve neutral sınıflarıyla değerlendirir; reranking ilgililik sıralaması yapar. Manuel LLM-as-a-Judge çıktısı insanın bağımsız doğrulaması değildir. Muse API kullanım başına ücretli ve harcama bildirimi katı limit olmadığından otomatik çağrı yapılmaz; Glimmer 30B açık ağırlıkların resmî multimodal gereksinimi bu 16 GB sisteme uygunluğu doğrulanmamış düzeydedir. MoE aktif uzmanları seçer ancak tüm ağırlıkların saklanma maliyeti devam eder. Distillation öğretmenden öğrenciye davranış aktarımıdır. İki FAA akış diyagramı yerel PNG hazırlandı; görsel model çalıştırılmadı.

## NLI gerçek ilk deneme

Natural Language Inference, premise (kaynak öncül) ve hypothesis (atomik iddia) arasındaki entailment, contradiction veya neutral ilişkisini sınıflandırır; semantic grounding iddiayı kanıta bağlama işlemidir. MNLI İngilizce, XNLI çok dilli NLI değerlendirmeleridir; cross-lingual inference kaynak ile iddianın farklı dillerde olmasıdır. Reranker ilgililik sıralar, NLI anlam ilişkisini tahmin eder; ikisi de halüsinasyonu kesin saptamaz. Yerel daha küçük NLI, Muse API maliyetini ve büyük yerel model ihtiyacını azaltma amacıyla seçildi. Üç örnekli testte neutral yüksek skorla yanlış contradiction çıktı; Türkçe güvenilirlik henüz ölçülmedi.

## Model güveni ve değerlendirme

Model confidence sınıf skorudur; probability calibration bu skorların gerçek veri üzerindeki gözlenen sıklıklarla uyumunu ölçer. Cross-lingual NLI farklı dillerde kaynak ve iddia karşılaştırır; semantic entailment kaynağın iddiayı desteklemesi demektir. Contradiction çelişki, insufficient evidence ise eldeki kaynağın karar için yetersiz olmasıdır. Yüksek skor yanlışlığı dışlamaz: ilk Türkçe neutral örneği 0,976 skorla yanlış contradiction tahmin edildi. Yanlışlar değerlendirmede korunur ve hata analizi için önemlidir; model kararı insan doğrulaması değildir. Yeni 24 örnekli deneme sınıflandırma nedeniyle değil aktif swap güvenliği nedeniyle tamamlanmadı.

## Checkpoint ve bellek

Checkpoint her tamamlanan tahmini diskte güvenle saklar; resume daha önceki sonuçları atlar ve veri/ayar/revision uyumluluğu arar. Küçük grup başına bir model yükleme maliyeti vardır, ancak model gereksiz uzun süre bellekte tutulmaz. 12/24 sonrasında bellek koruması durdurdu; kısmi sonuçlardan bütün set doğruluğu hesaplanmaz. İlk yüksek skorlu yanlış neutral tahmini ve sonraki yanlışlar silinmez.

## Yerel VLM hazırlığı

SmolVLM2 500M, SigLIP vision encoder ve dil decoder kullanır. OCR yazıyı okuma, diagram understanding kutu ve ok ilişkilerini anlama, visual grounding açıklamayı görüntüye bağlamadır. Visual hallucination görünmeyen bilgi üretilmesidir. Bu aşamada aktif swap nedeniyle model çalışmadı; iki FAA diyagramına ait kayıtlı görsel inceleme insan onaylı gold standard değildir. Görsel açıklama çıkarımı tek başına multimodal RAG değildir. Checkpoint/resume ile tamamlanan sonuç model ve kaynak hash'iyle saklanır; atomic write yarım dosya riskini azaltır.
