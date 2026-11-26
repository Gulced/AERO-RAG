# Anlamsal cevap doğrulama

Citation Validator yalnız kaynak kimliğinin modele verilen bağlamdaki bir kimlikle eşleştiğini denetler; iddianın o kaynakça desteklenmesini denetlemez. Semantic grounding bir iddianın belirli kanıt parçasıyla ilişkisinin incelenmesidir. `src/verification` iddia, seçilmiş kaynak kimliği/metni, fiziksel ve basılı sayfa, durum, gerekçe, değerlendirici ve yöntem saklar. Başlangıç durumu NOT_VERIFIED'dır. SUPPORTED, CONTRADICTED, INSUFFICIENT_EVIDENCE, ERROR ve UNAVAILABLE ayrı temsil edilir. Model çalıştırılmadan otomatik SUPPORTED üretilmez.

Arayüzde soru, ham model cevabı, gerçek seçili bağlam ve sayfalar kullanıcı tarafından kopyalanabilir veya indirilebilir. Otomatik veri aktarımı yoktur. Dış model sonucu kullanıcı tarafından isim ve gerekçe ile girilirse `manual_external_model_entry` yöntemiyle yalnız oturumda saklanır. Bu bir API çıktısı veya bağımsız insan doğrulaması değildir. LLM-as-a-Judge başka bir LLM'in yanıtı değerlendirmesidir; kendisi de yanılabilir, isteme ve dile duyarlıdır. Yerel kaynakları dış servise iletme kararını kullanıcı verir.

## Ücretsiz yerel adaylar — aşağıdaki ilk aday sonradan smoke test edildi

NLI, öncül ile hipotez arasındaki entailment (destek), contradiction (çelişki) veya neutral (yetersiz bilgi) ilişkisini sınıflandırır; cevap üretmez. XNLI çok dilli bir NLI değerlendirme kümesidir. FAA İngilizce parçası ile Türkçe iddianın çapraz dil yönünde bağımsız değerlendirme gereklidir.

| Aday | Resmî karttaki parametre / ağırlık | Lisans | Proje için değerlendirme |
|---|---|---|---|
| [multilingual-MiniLMv2-L6-mnli-xnli](https://huggingface.co/MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli) | Yaklaşık 0,1B; safetensors 428 MB; kesin toplam doğrulanmadı | MIT | XNLI'de Türkçe bulunur; en küçük aday. M5 üzerinde gerçek bellek/uyumluluk ve çapraz dil iddia-kanıt başarısı ölçülmedi |
| [mDeBERTa-v3-base-mnli-xnli](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli) | Safetensors 558 MB; kesin parametre sayısı doğrulanmadı | MIT | Çok dilli NLI adayı; M5 bellek/performans ölçülmedi |
| [XLM-R large XNLI](https://huggingface.co/joeddav/xlm-roberta-large-xnli) | Yaklaşık 0,6B; safetensors 2,24 GB; kesin toplam doğrulanmadı | MIT | Türkçe içeren XNLI ve diller arası eğitim; daha büyük bellek maliyeti, M5 testi yok |
| Mevcut Llama 3.2 3B ile ayrı doğrulama | Yerel kurulu; Llama 3.2 lisansı | Llama 3.2 | Yeni model indirmeden denenebilir; üreticiyle benzer önyargılar ve mevcut swap riski vardır, bu aşamada çalıştırılmadı |

İlk aday olarak boyut ve çok dilli XNLI eğitimi nedeniyle multilingual MiniLM önerilir; bu, mevcut MiniLM **reranker** modeli değildir. Reranker ilgililik sıralar, NLI desteği veya olgusal doğruluğu kanıtlamaz. Model seçimi için lisans ve çevrimdışı erişim kontrolü, uygun bellek ön kontrolü, Türkçe iddia/İngilizce kanıt yönünde insan etiketli bağımsız test ve kalibrasyon gereklidir. Yukarıdaki değerlendirme ilk araştırma durumunu belirtir; sonradan ilk aday indirilmiş ve aşağıdaki smoke testi yapılmıştır.

## Yerel NLI: gerçek smoke testi

`MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli` revision `0a71e92a985b6e1ad1828cf67ce9c459639c1dca`; MIT, toplam 106.995.075 parametre, safetensors 427.997.022 bayt, XLMRobertaForSequenceClassification ve XLMRobertaTokenizer; 512 token sınırı. Config etiketleri 0 entailment, 1 neutral, 2 contradiction. CPU batch 1, ayrı worker, local_files_only ve trust_remote_code=False kullanıldı. Mevcut reranker farklı modeldir.

FAA kaynağı öncül, Türkçe atomik iddia hipotez olarak kullanıldı. Üç örnekte entailment ve contradiction beklenen sınıfı aldı; neutral örnek **0,976 contradiction** olarak yanlış sınıflandırıldı. Bu sonuç model skorunun doğruluk garantisi olmadığını açıkça gösterir. Üç sınıf smoke başarısı şartı sağlanmadığından 24 örnekli provisional gelişim değerlendirmesi ve önceki RAG/Oracle cevaplarının NLI ölçümü yapılmadı; sonuç dosyaları `not_run`.

Uygulamada geçici belirsizlik kuralı: en yüksek skor <0,5 veya iki en yüksek skor farkı <0,1 ise NOT_VERIFIED. Bu eşikler kalibre edilmemiştir; örnekteki yüksek skorlu yanlış sınıflandırmayı yakalayamaz. Birden çok kaynakta karşıt karar varsa kullanıcıya gösterilir ve birleşik sonuç NOT_VERIFIED kalır. NLI sınıfı ve geçerli model atfı ayrı gösterilir; bağlam desteği atıf oluşturmaz. Uzun kaynak/iddia sessizce kesilmez. Yerel smoke model yükleme 1,61 sn, toplam 1,73 sn, worker tepe RSS 821.559.296 bayt ve sistem swap-out farkı 0; yalnızca üç örnekli tek deneydir.

## Değerlendirme politikasının düzeltilmesi

Yanlış sınıflandırma model değerlendirmesinin verisidir; deneyi tek başına durdurmaz. 24 örnekli yeni çalışma, model yanlışları nedeniyle değil, gerçek worker izleyicisinin iki ardışık yüksek swap ölçümü sonrasında süreç sonlandırması nedeniyle tamamlanmadı. İlerleme çıktısı worker tamamlanmadan dönmediği için ara tahminler mevcut değildir; accuracy veya sınıf metrikleri hesaplanmadı. İlk neutral → contradiction 0,976 örneği eski smoke kaydında korunur. Önceki RAG/Oracle yanıtlarından 12 gerçek metin parçası ve model atfından ayrı gerçek bağlam kaynakları karşılaştırma için hazırlandı; NLI sonuçları mevcut değildir.

Entailment modelin destek, contradiction olası çelişki, neutral ise kaynakta yetersiz destek tahminidir. Kaynakta bilginin yokluğu iddianın yanlışlığını kanıtlamaz; bunlar insan incelemesinin yerine geçmez. Eşikler kalibre edilmemiştir ve yüksek güvenli yanlışlıkları giderme garantisi yoktur.

## NLI checkpoint ve sürdürme

Yerel deney `evaluation.nli_checkpoint_run` ile 3 örnekli gruplar, batch 1 ve aynı bellek ön kontrolü/worker izleyicisi kullanır. Her tahmin atomik dosya değiştirme ve fsync ile yazılır; yarım grup kaybolmaz. Checkpoint veri dosyası SHA-256, model ve revision, aygıt, batch, grup, eşikler ve şema ayarlarını karşılaştırır. Uyuşmazlıkta devam etmez ve biten örnekler tekrar işlenmez.

İlk çalışmada 12/24 tamamlandı, ardından aktif swap nedeniyle durduruldu; daha fazla otomatik deneme yapılmadı. RAG için önceki 12 iddia/32 gerçek bağlam parçası çifti hazır, 0/32 çalıştı. İddia–bağlam çifti model atfı anlamına gelmez; kayıtlar atıfları ayrı içerir. Kısmi küme üzerinden toplam doğruluk hesaplanmaz.
