# Geliştirme günlüğü

- 26.11.2026: İki resmî FAA PDF'si indirildi ve 228 fiziksel sayfa incelendi.
- 26.11.2026: Sayfa bazlı parçalama ve E5/Chroma retrieval oluşturuldu; 225 sayfa ve 470 chunk indekslendi. İlk denemedeki token sınırı ve üstbilgi ayıklama hataları düzeltilip indeks yeniden oluşturuldu; önceki denemeler korundu.
- 26.11.2026: Baseline ve RAG üretim modları, Ollama adaptörü, kaynak kimliği denetimi ve CLI eklendi. İlk CLI denemesinde sonuç nesnesindeki zorunlu alan hatası düzeltildi. Otomatik testler ve gerçek model sorguları ayrı çalıştırıldı.
- 26.11.2026: JSON Schema ile isteğe bağlı structured üretim ve şema/kimlik kontrolleri eklendi. İlk Pydantic hata raporlama kodunda yanlış anahtar kullanıldığı otomatik testle saptandı; düzeltildi. Bu sırada ilk B baseline denemesinin ham cevabı doğrulama hatasından önce kaydedilemedi; hata kaydı korundu ve aynı koşul yeniden denendi. İlk deney dosyası değişmedi.
- 26.11.2026: Yerel başlangıç kaydı oluşturuldu. Reranker ve metrik altyapısı mock testlerle geliştirildi. Ollama modeli boşaldıktan sonra swap 7835,56 MiB görüldüğü için kullanıcının durdurma koşulu uygulandı; BGE indirilmedi/yüklenmedi ve gerçek karşılaştırma çalıştırılmadı. Kısıtlı ortamda model yüklemeden MPS bellek sorgusu çöktü; sistem izniyle tekrarında MPS mevcut görüldü.
- 26.11.2026: Kullanıcı talebiyle geçmiş swap hacmine dayalı durdurma kuralı, güncel `memory_pressure` göstergesi ve swap hareketi örneklemesiyle değiştirildi. Önceki E5 10 saniyelik örneklemede swap-out 0 görülse de BGE indirme ön kontrolünde bir saniyede yaklaşık 12,21 MiB/sn swap hareketi görüldü; 4 MiB/sn eşiğinde model indirilmeden duruldu. BGE hakkında çalışır/çalışmaz hükmü verilmedi. [Ölçüm kaydı](reranker_memory_2026-11-26.md).
- 26.11.2026: En az 30 saniye sistem belleği/swap örneklemesi sonrası MiniLM resmî kaynaktan indirildi. CPU ve MPS ayrı süreçlerde 1/3/10 aday ve yedi sorguda çalıştı. İlk CPU denemesi ağırlıklar yüklendikten sonra gereksiz tüm repo dosyalarını arayan snapshot kontrolü nedeniyle başarısız oldu; hata kaydı korundu, filtre düzeltildi ve CPU tekrarlandı. BGE indirilmedi. Llama karşılaştırmasında iki ardışık yüksek swap ölçümü nedeniyle süreç durduruldu; beş tamamlanmış yanıt korundu, Ollama modeli boşaltıldı.
- 26.11.2026: Opt-in sıralı ayrı worker mimarisi, `keep_alive=0`, Oracle referansları ve atomik devam ettirilebilir deney eklendi. İki soruda baseline/RAG/reranked/Oracle, diğer beş soruda üç mod tamamlandı. Gerçek sıralı reranked CLI ve checkpoint tekrar çalıştırma doğrulandı. Tüm 27 test (ertelenen üç E5 testi dahil) geçti; eski deneyler korundu.
- 26.11.2026: Ollama 3.1 8B Q4_K_M kuruldu; 3B iki soru/dört mod karşılaştırması kaydedildi. İlk 8B kısa test metadata alan adı hatasıyla başladı, hata kaydedilip düzeltildi. Kısa cevap başarıyla alındı ancak aşama genelinde 2.342,81 MiB sistem swap-out farkı görüldüğünden model boşaltıldı ve 8B/structured gerçek deneyleri durduruldu. Bu duruma yönelik aşama sonu swap uyarısı ve daha sık izleme eklendi. Sıralı structured yol yalnız mock testlerle doğrulandı.

## 11. aşama: Streamlit arayüzü (26.11.2026)

Önceki yarım çalışma incelenerek beş bölümlü arayüz tamamlandı; var olan backend, sequential worker ve bellek koruması kullanıldı. Görüntüleme için indeks sayımı salt okuma SQLite bağlantısından yapılır; retrieval mevcut koleksiyonu açar ve oluşturmaz. Kaynak atıfları ile bağlam ayrı gösterilir, fiziksel ve basılı sayfalar ayrılır. Karşılaştırmada biten cevaplar sonraki adımlar hata verse de oturumda korunur. Aynı anda ağır sorguları engelleyen süreçler arası kilit eklendi. Örnek sorular boş metin alanında seçilen soru olarak işlenir.

Gerçek localhost sunucusu açıldı ve tarayıcıda incelendi. 3B standart RAG sorgusunda retrieval tamamlandı; sistem genelinde yüksek swap-out algılandığı için güvenlik mekanizması üretimden önce durdurdu. Bu, uçtan uca tamamlanmış model cevabı değildir. Gerçek ekran görüntüsü `docs/screenshots/genel-bakis.png` içinde yer alır.

## Düşük bellek ön teşhisi (26.11.2026)

Aktif swap-out artışı nedeniyle ağır deneyler durduruldu. Düşük Bellek Modu henüz uygulanmadı; normal akış ve bellek koruması değiştirilmedi. Sonraki çalışmada güvenilir bağlam sınırı denetimi ve gerçek yük altında doğrulama ayrıca tamamlanmalıdır.

## Düşük bellek kod hazırlığı

Düşük bellek parametreleri, CPU/batch 1 retrieval worker yönlendirmesi ve arayüz seçeneği eklendi. Model ağırlığı yüklenmedi; yalnız mock ve birim testleri çalıştırıldı. Bağlamın sessiz kesilmeyeceğini sağlayan doğrulanmış tam token ve sunucu kontrolü bulunmadığından mod şu anda worker başlatmadan güvenli hata üretir; gerçek model testi tamamlanmamıştır. Normal mod ve bellek koruması korunur.

## Context Budget Management araştırması

Ollama sunucu ve CLI 0.40.18, Python istemcisi 0.6.3 olarak incelendi. Model yüklenmeden yerel chat şablonu görüntülendi. Saf bütçe planlayıcısı ve varsayılan kapalı HTTP adaptörü eklendi; sahte sayaç ve HTTP taşıyıcı ile test edildi. Resmî Llama tokenizer erişimi ve şablon eşdeğerliği yok; planlayıcı gerçek düşük bellek üretim yoluna bağlanmadı ve mod kapalı tutuldu. Gerçek model testi yapılmadı.

## Secure AI prototipi

86M çok dilli tabanı nedeniyle aday seçildi. Hugging Face erişimi ve yerel ağırlıklar yok; model yüklenmedi. İsteğe bağlı doğrudan/dolaylı tarama worker entegrasyonu ve fail-closed karar altyapısı eklendi. Gerçek güvenlik deneyi tamamlanmadı; mock testleri gerçek ölçüm değildir.

## Prompt Guard yetkilendirme kontrolü

Yerel token saptanmadı ve resmî 86M model config dry-run gated yanıtı verdi. Model indirme ve deney durduruldu; eski deney kayıtları korundu. ChromaDB 470, iki PDF SHA-256 eşleşti.

## Hugging Face tekrar kontrolü

Yerel token bulundu; Prompt Guard 86M, Llama Guard 3 1B ve Llama 3.2 3B Instruct resmî config dry-run istekleri gated yanıtı verdi. Onay veya token kapsamından hangisinin neden olduğu belirlenmedi. Tekrar erişim başvurusu yapılmadı, model indirilmedi ve gerçek test çalıştırılmadı. LlamaFirewall teknik ön hazırlığı `docs/llamafirewall_preparation.md` dosyasındadır.

## LlamaFirewall aşaması

1.0.3 ayrı Python 3.13 ARM64 ortamına kuruldu, pip check başarılı; gerçek yerel Regex/HiddenASCII taramaları ve 43 hafif test geçti. Prompt Guard modeli çalıştırılmadı.

## Llama Guard 3 1B

Ollama Q8_0 kuruldu, beş gerçek smoke ve 10 provisional örnek değerlendirildi. 52 model yüklemeyen seçili test başarılı. Türkçe çıktı örneğinde yanlış negatif görüldü. Model son çağrılar sonrası boşaltıldı; ilk çağrıda sistem swap-out 706.871.296 bayttı.

## Muse ve anlamsal doğrulama hazırlığı

Muse resmî fiyat ve donanım bilgileri incelendi; sıfır ek maliyet nedeniyle API bağlanmadı ve model indirilmedi. Kaynak kimliği ile ayrı manuel anlamsal değerlendirme şeması ve UI eklendi; iki FAA sayfası yerel PNG olarak hazırlandı. Görsel model analizi yapılmadı.

## Yerel NLI hazırlığı

106.995.075 parametreli seçilmiş model indirildi ve CPU worker ile üç örnek denendi; neutral yanlış contradiction çıktığından koşullu gelişim kümesi ve geçmiş RAG ölçümleri ertelendi. UI isteğe bağlı yerel NLI ve manuel dış değerlendirmeyi ayırır.
