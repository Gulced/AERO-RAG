# Sistem doğrulaması — 26 Kasım 2026

Bu rapor `b9f61c9` temel sürümünün yerel doğrulamasını kaydeder. Bileşen testleri uçtan uca başarı anlamına gelmez; akademik prototip gerçek uçuş kararları için kullanılmamalıdır.

## Bellek ve süreç gözlemi

16 GiB fiziksel RAM; başlangıçta 8.243,94 MB swap kullanımda, sıkıştırılmış sayfalar 389.732 × 16.384 bayt (yaklaşık 5,95 GiB) ve `memory_pressure` çıktısında serbest yüzdesi %42 idi. `vm_stat` altı adet beş saniyelik aralıkta swap-in sayfaları 1267, 180, 92, 172, 24, 720; swap-out sayfaları sıfırdı. Bu başlangıç örneği sonraki anları garanti etmez; geçmiş swap miktarı aktif hareketle eş tutulmamalıdır. Ollama başlangıçta model göstermiyordu.

Normal modda tek reranked RAG denemesi sırasında mevcut worker izleyicisi iki yüksek swap olayı tespit etti ve retrieval aşamasını durdurdu. İşlem toplam 7,31 saniye sürdü; bu bir cevap süresi değildir. Kesin swap miktarı veya sebebi bu hata mesajından çıkarılamaz. Sonradan süreç listesinde proje worker'ı görülmedi ve `ollama ps` boştu. Bu gözlem tek durdurulan aşamaya aittir; bütün aşamaların yaşam döngüsünün deneysel kanıtı değildir. Kod incelemesinde worker izolasyonu ve Ollama `keep_alive=0` kullanımı mevcut; Streamlit'te `st.cache_resource` veya `st.cache_data` ile model önbellekleme bulunmadı. Bellek sızıntısı teşhis edilmedi.

## Gerçek sorgu ve arayüz

Soru: “SMS'in dört temel bileşeni nelerdir?” Retrieval başlatıldı ancak bitmedi; embedding ve Chroma araması ayrı ayrı tamamlanmış olarak doğrulanamadı. Reranking, kaynak seçimi, prompt, cevap ve atıf doğrulaması gerçekleşmedi. Ham olaylar `results/system_validation_rag_b9f61c9.json` dosyasındadır. Korumalı sorgu, tarayıcıdan gerçek üretim, NLI ve VLM deneyleri koruma tetiklendiği için çalıştırılmadı. Yeni cevap veya güvenlik sonucu üretilmedi. Önceden açık olan `http://127.0.0.1:8501/` asistan sayfası görüntülendi; [ekran görüntüsü](screenshots/system_validation_assistant_b9f61c9.png) yalnızca mevcut arayüzü gösterir.

## Düşük bellek ve bağlam

Yerel Meta tokenizer yapılandırmasının revision değeri `0cb88a4f764b7a12671c53f0838cd831a0843b95`. BOS `<|begin_of_text|>`, EOS `<|eot_id|>`; şablonda system, user, assistant ve generation-prompt mantığı var. Tokenizer yapılandırmasındaki 131072 üst sınırı uygulamanın 2048 tokenlık penceresi değildir. Yerel Ollama şablonunda system başlığı ve ayrıca `Cutting Knowledge Date: December 2023`, user ve assistant başlıkları gözlendi. Şablon metinlerinin bulunması, işlenmiş gerçek istem ve token dizilerinin eşdeğer olduğunu kanıtlamaz. Gerçek giriş token sayısı ve Ollama taşma davranışı bu oturumda doğrulanmadı. 2048 bağlamdan 256 çıktı rezervi ayrılır; kaynaklar sistem, soru, şablon ve güvenlik payından sonra kalan alana bütün olarak sığmalıdır. `truncate=false` ve `shift=false` için gerçek sunucu davranışı pending. Fail-closed koruma korunur; düşük bellek modu etkin değildir.

## Özellik matrisi

| Bileşen | Durum | Kanıt / sınır |
|---|---|---|
| PDF, chunk ve 470 kayıtlı Chroma | Component integration tested | Bu oturumda SQLite salt okunur sayım 470; iki PDF SHA-256 kaynak kayıtlarıyla eşleşti. |
| Retrieval, reranker, Llama | Real model tested; End-to-end pending | Önceki bileşen deneyleri mevcut; bu oturumdaki gerçek sorgu retrieval sırasında korumayla durdu. |
| Korumalı RAG | Implemented; End-to-end pending | Prompt Guard ve Llama Guard'ın önceki gerçek bileşen testleri tam korumalı zincir kanıtı değildir. |
| LlamaFirewall | Component integration tested | Önceki yerel scanner ve entegrasyon kayıtları; bu oturumda tam korumalı sorgu yok. |
| Structured Output / Citation Validator / Oracle | Unit tested; Component integration tested | Mevcut testler ve önceki deneyler; yeni tam sorguda çalışmadılar. |
| Düşük bellek / context budget | Unit tested; Blocked | Gerçek tokenizer/şablon eşdeğerliği ve sunucu taşma davranışı doğrulanmadı. |
| NLI | Real model tested; Partial evaluation | Önceki checkpoint 12/24 geliştirme, 0/32 RAG; bu oturumda devam edilmedi. Eksik kümeden genel metrik çıkarılmaz. |
| SmolVLM2 | Implemented; Pending | Önceki ağırlık indirimi mevcut; gerçek görsel inference yok, processor/torchvision doğrulaması bu oturumda yapılmadı. |
| Streamlit | Unit tested; Component integration tested; End-to-end pending | 97 seçili hafif test içinde arayüz testleri var; gerçek tarayıcı cevabı bu oturumda üretilmedi. |
| Muse / harici doğrulama | Not implemented | Çağrı yapılmadı. |

## Testler ve bütünlük

`pytest -q --ignore=tests/test_pipeline.py`: 97 geçti, 5 bağımlılık uyarısı. Toplam 101 test toplandı; dışlanan dosyadaki dört testin üçü gerçek embedding model fixture'ı kullanır, bir hafif PDF testi ilk komutta dışarıda kaldı, ardından ayrı çalıştırılıp geçti. Böylece 98 farklı hafif test geçti; model yükleyen üç test çalıştırılmadı. Toplam 101 testin tümü çalıştırılmış değildir. AppTest testleri 97 sayısına dahildir, ayrıca eklenmez. Önceki NLI checkpoint hash'leri korunmuştur. Yeni ağır deneyler tekrarlanmadı ve hiçbir paket veya model indirilmedi.
