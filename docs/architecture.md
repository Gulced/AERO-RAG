# Mimari

## Canlı asistan (güncel)

`src/assistant.py`: güvenlik kapısı → Adaptive RAG (`adaptive.py`: kısa tanım sorusu anlam araması + reranker, diğerleri Hybrid RAG; kaynak yetmezse bir kez yeniden arama) → `query.py` (İngilizce sorgu ve soru türü) → `search.py` (v2 indeksinde iki dilli vektör araması + İngilizce sorguyla BM25 adayları, RRF ile birleştirilen en iyi 30 aday, MiniLM rerank, en iyi parçanın devamı) → `answer.py` (İngilizce yapılandırılmış taslak ve doğrulama) → `translate.py` → arayüz. E5 ve reranker CPU'da bir kez yüklenir; LLM Ollama'da 15 dakika tutulur. Güncel olay ve konu dışı sorularda arama yapılmaz. `claim_check.py` isteğe bağlı NLI kontrolüdür.

Aşağıdaki bölümler, Deney görünümünde korunan önceki boru hatlarını anlatır.

## Önceki boru hatları

`data/sources.json` → PyMuPDF sayfaları → E5 tokenizer ile sayfa içi parçalar → `passage: ` önekiyle normalize E5 embedding → cosine uzaklıklı `aero_rag_v1` ChromaDB koleksiyonu. Sorgu `query: ` önekiyle aynı modelden geçer; arama uzaklığı `1 - distance` olarak kosinüs benzerliğine dönüştürülür. Skorlar güven veya doğruluk ölçüsü değildir.

- `config.py`: proje köküne göre yollar, model ve ayarlar.
- `pdf_loader.py`: sayfa başına metin, muhafazakâr tekrarlı kenar temizliği, 1 tabanlı fiziksel sayfa, belirlenebilen basılı numara ve görsel işareti. Görsel işareti raster veya vektör çizimlerini kapsayabilir; OCR değildir.
- `chunker.py`: 350 token hedefi, orijinal sayfa tokenlarında 50 token örtüşme; her parça için `passage:` ve özel tokenlar dahil model sınırı ayrıca doğrulanır. Uzun girdi tokenizer uyarısı tam sayfanın yalnızca token konumlarının çıkarılması sırasında oluşabilir; modele uzun sayfa verilmez.
- `embeddings.py`: yerel önbellekten E5, `trust_remote_code=False`, 16'lı gruplar, normalize 384 boyut, sonlu değer ve norm kontrolü; MPS hatasında CPU'ya geçiş.
- `vector_store.py`: explicit embedding, cosine mesafe, deterministik kimlikle upsert.
- `ingest.py`: kaynak hash doğrulaması, kimlik/parametre manifesti, uyuşmazlık veya yabancı kayıt durumunda silmeden durma. Kesilen işlemler aynı kaynaklar ile tekrar çalıştırılabilir. Eş zamanlı yazma desteklenmez.
- `retriever.py`: modelin tekrar kullanılabildiği Türkçe sorgu araması ve gelecekte takılabilecek sıralayıcı arayüzü.

Basılı sayfa numaraları yalnızca sayfa kenarında açıkça ve tekil olarak tespit edildiğinde kaydedilir; bu yöntem tüm düzenlerde kesin sonuç vermez. Fiziksel sayfa her zaman ayrı saklanır. Tekrarlı kenar temizliği ve metin okuma sırası kusursuz değildir; tablolar, dizin sayfaları ve görseller erişimi etkileyebilir. Parça kimliği belge kimliği, fiziksel sayfa, sıra ve metin içeriğinden türetilir. Manifest model adı, işlem sürümü, ayarlar ve kaynak SHA-256 değerlerini kaydeder; modelin Hugging Face revizyon hash'ini sabitlemez.

## Üretim katmanı

`rag.py`, baseline için retrieval açmadan doğrudan `llm.py` adaptörünü çağırır; RAG için `retriever.py` üzerinden 10 aday getirir, ilk üçünü `prompts.py` ile güvenilmeyen JSON verisi olarak Ollama'ya gönderir. `citations.py` çıktıdaki `[S…]` kimliklerini seçilmiş parçaların metadata kayıtlarıyla eşleştirir; anlamsal doğrulama yapmaz. `schemas.py` ölçümleri ve kaynakları, `cli.py` terminal kullanımını sağlar. `AnswerEngine` adaptör ve retrieval bağımlılıklarını dışarıdan alabilir; gelecekteki yeniden sıralama veya doğrulama katmanları için modülerdir. Kesin Llama token sayımı bulunmadığından bağlam kontrolü yalnızca yaklaşık bir ön kontroldür; [sınırlılıklara](limitations.md) bakın.

## İsteğe bağlı reranking (gerçek model testi bekliyor)

`RankedRetriever`, mevcut retriever'dan ilk 10 adayı bir kez alır; `BGEReranker` aynı adayların soru–parça çiftlerini skorlar ve kararlı şekilde sıralar. Adı tarihsel olmakla birlikte varsayılan modeli config üzerinden seçilen MiniLM'dir; BGE ayrıca seçilebilir. İlk üç kaynak mevcut RAG promptuna gider. Orijinal sıra, yeni sıra, cosine benzerliği ve ham reranker skoru saklanır. `compare` eski iki modu korur; `--include-reranker` üçüncüyü ekler. Structured seçeneği iki RAG modunda da aynıdır. Bellek koruması geçmiş swap miktarı yerine macOS kullanılabilirlik göstergesi ve swap giriş/çıkış hareketini birlikte değerlendirir; üç ardışık birer saniyelik aralıktan en az ikisinde gösterge %20 altındaysa veya toplam hareket 4 MiB/sn eşiğine erişirse durur. Bu eşikler muhafazakâr proje kararlarıdır, işletim sisteminin kesin kırmızı basınç sınırı değildir. Deneydeki ebeveyn izleyici ayrı süreçteki yüklemeyi de durdurabilir; kaynaklar okunamazsa güvenlik için durulur.

BGE ağırlıkları indirilmedi ve BGE çalıştırılmadı. Daha küçük MiniLM CPU ve MPS üzerinde, önceki deneyde kaydedilmiş adaylarla test edildi; gerçek LLM karşılaştırması yüksek swap nedeniyle beş yanıtta durdu. Önceki `results/retrieval_comparison.csv` BGE durumunu korur; yeni MiniLM sonuçları ayrı dosyalardadır.

## Sıralı çalışma

`--sequential` ile `SequentialEngine`, retrieval, isteğe bağlı reranking ve generation için sırayla `src.sequential_worker` süreçleri açar; her biri JSON stdin/stdout üzerinden işlem sonunda kapanır. Gözlem kayıtları sistem baskısı/swap sayaçları, worker tepe RSS ve uygun worker'da MPS ölçülerini ayrı tutar. Ollama sunucusu için `keep_alive=0` kullanılır. Eşikler aşılırsa worker sonlandırılır ve deneme hata olarak checkpoint'e yazılır. Kullanıcı verileri silinmez. Bu seçenek JSON Schema modunu da destekler; gerçek şema deneyi bellek durdurması nedeniyle yapılmamıştır.

Model seçimi `--model` ile Ollama adaptörüne aktarılır. Sıralı structured yol mevcut Pydantic şemasını ve promptunu kullanır; şema/kimlik kontrolü mock ile test edildi, gerçek model karşılaştırması bellek durdurması nedeniyle yapılmadı. Bir aşama süresince sistem swap-out sayacında en az 1 GiB artış olursa tamamlanan cevap korunur; sonraki deney veya model aşaması durur. Bu eşik anlık süreç başına kullanım değil sistem geneli ihtiyat kontrolüdür.

## Streamlit sunum katmanı

`app.py` beş bölümlü gezinmeyi sağlar; `ui/` görüntüleme, asistan, deney ve durum bileşenlerini ayırır. Asistan `src.sequential.SequentialEngine` üzerinden mevcut retrieval/reranker/Ollama iş akışını çağırır. Aşama bildirimleri gerçek backend olaylarından gelir. Sonuçlar session state içinde yalnız görüntüleme verisi olarak saklanır; model önbelleklemesi yapılmaz. Bir yerel dosya kilidi eşzamanlı ağır sorguları engeller. Retrieval mevcut Chroma koleksiyonunu açar; ekleme yapmaz. Chroma istemcisinin kendi çalışma dosyaları olabileceğinden bu, işletim sistemi seviyesinde değişmezlik garantisi değildir.

LLM kaynak kimlikleri doğrulanan atıflar ve modele gönderilen bağlam kaynakları ayrı sunulur. Fiziksel ve basılı sayfalar ayrı alanlardır. Sıralama skorları olasılık veya doğruluk yüzdesi değildir. Structured Output isteğe bağlıdır ve doğruluk garantisi yoktur.

## Düşük Bellek Modu ve isteğe bağlı entegrasyon noktaları

Arayüz seçeneği `SequentialEngine(low_memory=True)` üzerinden 3B, 2048 bağlam ve 256 çıktı tokeni parametrelerini seçer. Retrieval worker için CPU ve batch 1 aktarılır; reranker zaten CPU ve batch 1 kullanır. Üretim worker `keep_alive=0` kullanır; mevcut süreçler arası sorgu kilidi ve modelden önce/çalışma sırasında bellek koruması korunur. Normal yapılandırma değişmez.

Kesin Llama token sayımı ve sunucunun bağlamı sessizce kırpmadığını güvenilir şekilde denetleme bu ortamda doğrulanmadı. UTF-8 bayt sayısı artı güvenlik payı yalnızca ihtiyatlı bir ön tahmindir, kesin sınır kanıtı değildir. Bu nedenle düşük bellek modu model taşıyan worker başlatılmadan açık hata ile durur. Kaynak seçimi veya metin kesme uygulanmaz. İşlevsel üretim, bu koşul güvenilir biçimde çözülüp test edildikten sonra açılmalıdır.

### Sonraki modüller: tasarım önerisi, aktif değil

- Prompt Guard 2: kullanıcı sorusundan sonra, retrieval öncesi giriş değerlendirme adaptörü.
- LlamaFirewall: kullanıcı girdisi, güvenilmeyen kaynak metni ve üretim sınırlarını denetleyen isteğe bağlı orkestrasyon katmanı; gerçek yetenekleri entegrasyon öncesi doğrulanmalı.
- Llama Guard 3 1B: üretim öncesi veya sonrası ayrı güvenlik değerlendirme worker'ı.
- Muse Verification: cevap ve kaynak kimliği kontrolünden sonra, iddia–kaynak ilişkisini değerlendiren ayrı adaptör.
- Muse Multimodal Analysis: PDF çıkarma/indeksleme hattında görsel içeriğe yönelik ayrı, isteğe bağlı ön işleme adaptörü.

Bu entegrasyonlar kurulu değildir. Sınırlar: açık etkinleştirme, ayrı sonuç ve hata alanları, bellek denetimli sıralı worker, zaman aşımı ve devre dışı/erişilemez durumunda temel RAG akışına dönme hedeflenir. Devre dışı veya başarısız güvenlik kontrolü güvenli/doğrulanmış sonucu olarak gösterilmemelidir. Bu bir tasarımdır; koruma güvencesi değildir.

## Bağlam bütçesi çalışması

`src/context_budget.py`, 2048 toplam token, 256 çıktı ve 128 güvenlik payını ayırarak verilen tam şablon/token sayacı ile düşük öncelikli kaynakları bütün olarak dışlar. Dışlanan kaynak ve neden `BudgetPlan.excluded` içindedir; atıf doğrulaması yalnız seçilen kaynakları almalıdır. `prepare_low_memory_context` backend için hazırlanmış köprüdür, ancak üretim akışına bağlanmamış ve gerçek Llama tokenizere karşı doğrulanmamıştır. Düşük bellek modunun model öncesi güvenli durması sürmektedir.

`src/ollama_context_api.py`, doğrulanmış yetenek verilmediğinde hiçbir istek göndermeyen ve `truncate=false`, `shift=false`, `keep_alive=0` göndermek için tasarlanmış HTTP adaptörüdür. Sunucu davranışı gerçek modelle doğrulanmadığından adaptör uygulamanın üretim yolunda kullanılmaz. 0.40.18 sunucu ve CLI, Python ollama 0.6.3 ölçüldü. Sürüm etiketli Ollama kodu alanları ve sunucu yollarını tanımlar; istemcinin `chat` imzasında bu alanlar yoktur. Alanların HTTP 200 ile kabul edilmesi tek başına uygulandığının kanıtı değildir.

Yerel `ollama show llama3.2:3b --modelfile` ile Go chat şablonu görüldü. Meta Llama 3.2 tokenizer dosyaları yerel Hugging Face önbelleğinde bulunmadı; resmî model deposu erişim/lisans koşulu ister. Tokenizer/şablon uyumu ve özel tokenlerin Ollama ile eşdeğerliği doğrulanmalıdır; E5 tokenizer kullanılmamalıdır.

## Prompt Guard prototipi

`SequentialEngine(security_enabled=True)`, retrieval öncesinde soruyu ve üretim öncesinde seçili kaynakları ayrı `security` worker aracılığıyla kontrol eder. Yalnız ALLOW devam edebilir. Bellek koruması ve yerel model kontrolü vardır; mevcut model ağırlıkları yoksa UNAVAILABLE döner. Varsayılan araştırma modu DISABLED'dır. Gerçek model sınaması henüz yapılmamıştır; ayrıntılar [prompt_guard.md](prompt_guard.md) içindedir.

## LlamaFirewall yerel katmanı

Korumalı modda soru ve seçilmiş kaynaklar ayrı .venv-security sürecinde JSON üzerinden resmî Regex ve HiddenASCII scannerlarına gider; ardından mevcut Prompt Guard worker çalışır. Rol ve scanner sonucu fail-closed denetlenir. Detaylar [llamafirewall.md](llamafirewall.md) içindedir.

## Prompt Guard ve LlamaFirewall gerçek köprüsü

Korumalı modda Regex ve HiddenASCII sonuçları ayrı kaydedilir. Ardından ayrı CPU worker gerçek Prompt Guard sonucunu üretir; LlamaFirewall `aero_guard_result` custom scanner sonucu doğrular ve kararları eşler. Kullanıcı/kaynak aşamasında BLOCK veya REVIEW üretimi durdurur; hata veya uyuşmazlık ERROR ile durur. Güvenlik scannerları yalnız ALLOW ise sonraki aşama başlar. Model yalnız bir worker tarafından yüklenir. Dört gerçek inference kaydı custom scanner üzerinden doğrulandı; tam canlı RAG sorgusu bu aşamada sınanmadı.

## Llama Guard içerik denetimi

İsteğe bağlı sıralı içerik kontrolü kullanıcı saldırı taramasını izler, üretim sonrası atıf kontrolünden önce asistan cevabını denetler. Ayrı worker, yalnız yerel API, keep_alive=0, bellek koruması ve hata durumunda durma uygulanır. [Ayrıntılar](llama_guard.md).
