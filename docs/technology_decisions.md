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
