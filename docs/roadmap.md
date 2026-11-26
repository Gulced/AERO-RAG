# Yol haritası

- **V1.0:** Temel yerel RAG ve Streamlit. İndeksleme, retrieval, baseline/RAG cevap üretimi ve terminal arayüzü hazırlanmıştır; Streamlit arayüzü henüz yoktur. Gerçek model testinde atıf üretme ve Türkçe doğruluk sorunları sürmektedir.
- **V1.5:** BGE reranker ve isteğe bağlı Llama 3.1 8B karşılaştırması. Reranker altyapısı mock testlerle hazırlandı; yüksek swap nedeniyle BGE indirilmedi ve gerçek sıralama henüz test edilmedi.
- **V2.0:** Prompt Guard 2, LlamaFirewall ve isteğe bağlı Llama Guard 3 1B.
- **V2.5:** API erişimi sağlanabilirse Muse Spark ile cevap doğrulama ve multimodal PDF analizi.

Gelecekteki bu bileşenler henüz kurulmamış veya entegre edilmemiştir. İsimler plan niteliğindedir; sonraki aşamada erişilebilirlik ve uygunluk ayrıca doğrulanmalıdır.

## 11. aşama durumu ve sonraki adımlar

Beş bölümlü yerel Streamlit arayüzü ve mevcut backend bağlantısı eklendi. Gerçek arayüzden standart RAG denemesi retrieval sonrası swap-out korumasında durdu; uygun bellek koşullarında uçtan uca 3B yanıtının yeniden sınanması açık iştir. Eksik deneyler tamamlanmış sayılmaz.

Prompt Guard 2, LlamaFirewall, Llama Guard 3 1B, Muse cevap doğrulama ve Muse multimodal PDF analizi gelecekte değerlendirilmek üzere listelenmiştir; mevcut uygulamada kurulu veya çalışır özellik olarak sunulmaz. İnsan tarafından doğrulanmış değerlendirme kümesi, kaynak-iddia desteği ve güvenli belge indeksleme ayrıca geliştirilmelidir.

## Düşük bellek modu: beklemede

30 saniyelik ön ölçümde aktif swap-out artışı görüldüğünden istenen düşük bellek modu ve gerçek karşılaştırmaları bu oturumda tamamlanmadı. Bellek hareketi durulduğunda kullanıcı talimatlarıyla devam edilmelidir.

## Düşük bellek modu: kod hazır, üretim engelli

Parametreler ve CPU worker yönlendirmesi mock testlerle hazırlandı. Tam token sayımı ve sunucuda kesmeyi önleme doğrulandıktan sonra uygun bellek koşullarında baseline, RAG ve reranked RAG gerçek deneyleri sırayla yapılmalıdır. Yeni güvenlik ve Muse entegrasyonları mimari önerisi aşamasındadır.

## Bağlam bütçesi: açık doğrulamalar

Meta erişim/lisans koşullarının kullanıcı tarafından değerlendirilmesi, uygun tokenizer dosyaları ve yerel Ollama şablonunun token eşdeğerliğinin doğrulanması; `truncate=false` ve `shift=false` davranışının kontrollü gerçek sınır testleri; ardından planlayıcı ve HTTP adaptörünün üretim akışına bağlanması gereklidir. Bu eksiklikler normal modu engellemez.

## Prompt Guard doğrulaması

Kullanıcı resmî 86M sayfasında erişim ve lisans koşullarını değerlendirip hesabına erişim alırsa, uygun bellek koşullarında yalnız bu model indirilebilir. Model eşleştirmesi, uzun metin kapsamı ve Türkçe/İngilizce provisional gelişim kümesi üzerinde gerçek değerlendirme ayrı yapılmalıdır. Bağımsız insan etiketli test ve eşik kalibrasyonu gereklidir.

## Prompt Guard erişimden sonra

Yerel Hugging Face oturumu ile Meta erişimi doğrulandıktan sonra bellek ön kontrolü, yalnız 86M indirme, ayrı CPU worker ile dört örnek ve başarılıysa provisional geliştirme kümesi değerlendirmesi yapılmalıdır. Geçerli sonuçlar eski not_run kayıtları üzerine yazılmadan ayrı dosyalara yazılmalıdır.

## LlamaFirewall ön hazırlığı

Resmî paket ve scanner kodu incelendi; otomatik indirme, uzun girdi kesmesi ve sonuçta ham metin bulunması entegrasyon öncesi çözülmelidir. Ayrı `.venv-security` önerildi fakat ortam ve paket kurulmadı. Erişim sonrası Prompt Guard 86M deneyleri yeniden planlanacak.

## LlamaFirewall doğrulama

Model gerektirmeyen gerçek tarama ve ayrı ortam kurulumu tamamlandı. Prompt Guard erişimi ve gerçek CPU inference, Türkçe değerlendirme ve eşik kalibrasyonu bekliyor.

## Meta model erişimi ve sonraki adımlar

Üç depo config erişimi doğrulandı. Guard 3 1B ağırlığı indirilmedi; gelecekte lisans ve CPU/MPS, bellek, model boyutu ve tek model politikası ayrı kontrol edilerek küçük smoke planlanmalı. Llama 3.2 tokenizer dosyaları revision sabit indirilmiştir, Ollama chat template/token sayımı eşdeğerliği henüz doğrulanmadı; düşük bellek modu kapalıdır. Prompt Guard Türkçe yanlış negatifler için bağımsız insan etiketli test ve eşik kalibrasyonu gereklidir.

## Anlamsal doğrulama ve multimodal hazırlık

Manuel dış değerlendirme altyapısı vardır; otomatik doğrulayıcı yoktur. Ücretsiz multilingual NLI adayı insan etiketli Türkçe-İngilizce kanıt kümeleriyle ve bellek koşullarıyla ileride değerlendirilebilir. Muse otomatik API maliyet kısıtı nedeniyle kapalıdır; multimodal model kullanılmadı.

## Yerel NLI doğrulaması

Neutral yanlış sınıflandırmasının nedenleri ve atomik iddia–kaynak yönü insan tarafından incelenmeli; ardından onaylı, bağımsız etiketli çapraz dil kümesiyle değerlendirilmelidir. Önceki RAG/Oracle iddialarının güvenilir karşılaştırması ve eşik kalibrasyonu bekliyor.

## NLI deneyinin yeniden çalıştırılması

Yanlış sınıflandırmalar çalışma durdurma koşulu değildir. Gerçek 24 örnekli deneme bellek korumasında durduruldu; uygun bellek koşullarında tekrar değerlendirme ve ayrı hazırlanmış önceki RAG/Oracle iddialarının NLI analizi bekliyor.

## NLI checkpoint devamı

Gelişim checkpoint 12/24; RAG checkpoint 0/32. Aynı revision, veri hash'i ve üçlü grup yapılandırmasıyla `python -m evaluation.nli_checkpoint_run development` veya `rag` komutları kullanılarak uygun bellek koşullarında sürdürülebilir. Eski tahminler atlanır; bellek baskısında tekrar durulur.
