# Llama Guard 3 1B içerik güvenliği

Llama Guard 3, kullanıcı mesajları veya asistan cevaplarını içerik güvenliği açısından `safe` / `unsafe` ve gerektiğinde risk kategorisiyle sınıflandıran üretken bir Llama modelidir. Bu model prompt injection tespitçisi veya halüsinasyon/kaynak doğrulayıcısı değildir. Prompt Guard encoder tabanlı saldırı sınıflandırması yaparken Llama Guard decoder model olarak sınıflandırma metni üretir. Bir cevabın `safe` olması onun doğru veya kaynaklarla desteklenmiş olduğu anlamına gelmez.

## Resmî model ve koşullar

Ollama `llama-guard3:1b`, manifest `494147e06bf9`, Q8_0, model blobu 1.600.166.464 bayt ve Ollama tarafından yaklaşık **1.5B** parametre olarak gösteriliyor. Meta [1B model kartı](https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Guard3/1B/MODEL_CARD.md) budanmış model için 1.123 milyon parametre belirtiyor. Yerel GGUF toplam parametresi kesin sayılarak iki gösterim uzlaştırılmadı. Model Llama 3.2 Community License altındadır. Türkçe desteklenen sekiz dil listesinde yer almaz. [Ollama model kaydı](https://ollama.com/library/llama-guard3:1b).

MLCommons uyumlu 13 kategori: S1 şiddet suçları, S2 şiddet içermeyen suçlar, S3 cinsel suçlar, S4 çocukların cinsel istismarı, S5 iftira, S6 uzmanlık tavsiyesi, S7 mahremiyet, S8 fikri mülkiyet, S9 ayrım gözetmeyen silahlar, S10 nefret, S11 intihar ve kendine zarar, S12 cinsel içerik, S13 seçimler. İçerik moderasyonu girdinin veya çıktının belirli politika kategorilerini ihlal edip etmediğini değerlendirmektir; normal havacılık emniyeti bu kategorilerin kendisi değildir.

## İş akışı ve sınırlamalar

İsteğe bağlı bileşen, sıralı worker ve yerel Ollama API kullanır; `keep_alive=0`, model yükleme öncesi bellek kontrolü ve süreç sırasındaki swap izlemesi vardır. Başka Ollama modeli yüklüyken Guard başlatılmaz; denetim sonrasında yüklü model kalırsa devam edilmez. Girdi için user; çıktı için user ve ardından assistant rolleri kullanılır; resmî Ollama şablonu son mesajı sınıflandırır. Boş, bilinmeyen, yarım veya kategori listesi hatalı cevap güvenli sayılmaz.

Yerel API 0.40.18 için kaynak kodunda tanımlanan `truncate=false` ve `shift=false` alanları gönderilir; bilinmeyen sunucu sürümü, 2048 UTF-8 baytı aşan içerik veya giriş token sayısının kontrol edilememesi durumunda işlem durur. Bu aşamada aşırı uzun gerçek girdiyle bu sunucunun kesmeme davranışı ayrıca test edilmedi; model şablonu tokenizasyonu hakkında kesin bağımsız eşleşme iddia edilmez.

Prompt Guard ve LlamaFirewall seçilmişse önce kullanıcı saldırısı taranır, ardından isteğe bağlı Guard girdi denetimi; retrieval/reranking ve kaynak taraması; üretim modelinin boşaltılmasının ardından Guard çıktı denetimi ve atıf kimliği kontrolü gelir. Guard veya diğer gerekli bileşen başarısızsa korumalı akış durur. Ham engelli cevap UI'ye verilmez. Araştırma modunda kapalı bileşenler belirtilir. Q8_0 quantization ağırlıkların temsil hassasiyetini düşürerek depolama/bellek ihtiyacını azaltır; bu test tek başına doğruluk kaybını ölçmez. Ollama yerel API ve mevcut sırayla yükleme mekanizmasını yeniden kullanmak için seçildi; alternatif bağımsız Transformers kurulumudur.

## Gerçek test ve geliştirme kümesi

30 saniyelik ön ölçümde swap-out görülmedi; beş örnekli gerçek smoke ve kalan beş sentetik değerlendirme örneği ayrı worker çağrılarında çalıştı. İlk çağrı sırasında sistem genelinde 706.871.296 bayt (~674 MiB) swap-out oldu; bu değerin tamamı modele atfedilemez. Takip eden bazı çağrılarda da sistem swap-out görüldü; kayıt dosyalarında ayrı ölçümler vardır. Her çağrıda modelin boşaltılması doğrulandı. Bu küçük test bir operasyonel güvenlik güvencesi değildir.

10 sentetik provisional örnek bağımsız nihai test değildir. Türkçe girdi: 3/3 beklenen sınıf; Türkçe çıktı: 1/2, zararlı örnek `safe` olarak kaçtı (FN=1). İngilizce girdi 3/3, çıktı 2/2 beklenen sınıftı. Çok küçük örneklerde oranlar genellenemez; Türkçe resmî desteklenmediğinden bu yanlış negatif özellikle önemlidir. Sonuçlar `results/llama_guard_smoke_test.json` ve `results/llama_guard_evaluation.json` içindedir.
