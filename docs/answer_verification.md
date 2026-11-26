# Anlamsal cevap doğrulama

Citation Validator yalnız kaynak kimliğinin modele verilen bağlamdaki bir kimlikle eşleştiğini denetler; iddianın o kaynakça desteklenmesini denetlemez. Semantic grounding bir iddianın belirli kanıt parçasıyla ilişkisinin incelenmesidir. `src/verification` iddia, seçilmiş kaynak kimliği/metni, fiziksel ve basılı sayfa, durum, gerekçe, değerlendirici ve yöntem saklar. Başlangıç durumu NOT_VERIFIED'dır. SUPPORTED, CONTRADICTED, INSUFFICIENT_EVIDENCE, ERROR ve UNAVAILABLE ayrı temsil edilir. Model çalıştırılmadan otomatik SUPPORTED üretilmez.

Arayüzde soru, ham model cevabı, gerçek seçili bağlam ve sayfalar kullanıcı tarafından kopyalanabilir veya indirilebilir. Otomatik veri aktarımı yoktur. Dış model sonucu kullanıcı tarafından isim ve gerekçe ile girilirse `manual_external_model_entry` yöntemiyle yalnız oturumda saklanır. Bu bir API çıktısı veya bağımsız insan doğrulaması değildir. LLM-as-a-Judge başka bir LLM'in yanıtı değerlendirmesidir; kendisi de yanılabilir, isteme ve dile duyarlıdır. Yerel kaynakları dış servise iletme kararını kullanıcı verir.

## Ücretsiz yerel adaylar — henüz indirilmedi veya bu Mac'te çalıştırılmadı

NLI, öncül ile hipotez arasındaki entailment (destek), contradiction (çelişki) veya neutral (yetersiz bilgi) ilişkisini sınıflandırır; cevap üretmez. XNLI çok dilli bir NLI değerlendirme kümesidir. FAA İngilizce parçası ile Türkçe iddianın çapraz dil yönünde bağımsız değerlendirme gereklidir.

| Aday | Resmî karttaki parametre / ağırlık | Lisans | Proje için değerlendirme |
|---|---|---|---|
| [multilingual-MiniLMv2-L6-mnli-xnli](https://huggingface.co/MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli) | Yaklaşık 0,1B; safetensors 428 MB; kesin toplam doğrulanmadı | MIT | XNLI'de Türkçe bulunur; en küçük aday. M5 üzerinde gerçek bellek/uyumluluk ve çapraz dil iddia-kanıt başarısı ölçülmedi |
| [mDeBERTa-v3-base-mnli-xnli](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli) | Safetensors 558 MB; kesin parametre sayısı doğrulanmadı | MIT | Çok dilli NLI adayı; M5 bellek/performans ölçülmedi |
| [XLM-R large XNLI](https://huggingface.co/joeddav/xlm-roberta-large-xnli) | Yaklaşık 0,6B; safetensors 2,24 GB; kesin toplam doğrulanmadı | MIT | Türkçe içeren XNLI ve diller arası eğitim; daha büyük bellek maliyeti, M5 testi yok |
| Mevcut Llama 3.2 3B ile ayrı doğrulama | Yerel kurulu; Llama 3.2 lisansı | Llama 3.2 | Yeni model indirmeden denenebilir; üreticiyle benzer önyargılar ve mevcut swap riski vardır, bu aşamada çalıştırılmadı |

İlk aday olarak boyut ve çok dilli XNLI eğitimi nedeniyle multilingual MiniLM önerilir; bu, mevcut MiniLM **reranker** modeli değildir. Reranker ilgililik sıralar, NLI desteği veya olgusal doğruluğu kanıtlamaz. Model seçimi için lisans ve çevrimdışı erişim kontrolü, uygun bellek ön kontrolü, Türkçe iddia/İngilizce kanıt yönünde insan etiketli bağımsız test ve kalibrasyon gereklidir. Hiçbir model bu aşamada indirilmedi.
