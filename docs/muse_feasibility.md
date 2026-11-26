# Muse kullanılabilirliği ve maliyet değerlendirmesi

Bu proje otomatik Muse API çağrısı yapmaz; ödeme yöntemi eklenmedi, hiçbir model indirilmedi. Aşağıdaki bilgiler Meta'nın 26.11.2026 tarihinde erişilen belgeleridir; hizmet koşulları değişebilir.

| Model | Sağlayıcı, mimari ve ağırlık | Girdi/çıktı | Erişim, maliyet ve donanım |
|---|---|---|---|
| Muse Spark | Meta; kapalı ağırlık/API; kesin parametre sayısı ve mimari belgelerde doğrulanmadı | Metin, resim, video, ses, PDF → metin | Model API kullanım başına ücretli; sunucu donanımı açıklanmadı |
| Muse Spark Open | Meta; açık ağırlık, seyrek MoE; toplam 816B, token başına 42B aktif | Metin, resim, ses, video → metin; doğrudan PDF desteği kendi runtime'ında doğrulanmadı | Kendi donanımı veya harici servis; BF16 yaklaşık 1,65 TB, NVFP4 yaklaşık 537 GB ağırlık; Muse Model License ve kullanım politikası |
| Muse Ember | Meta; kapalı ağırlık/API; kesin parametre ve mimari doğrulanmadı | Metin, resim, video, ses, PDF → metin | Model API kullanım başına ücretli; yerel donanım özelliği açıklanmadı |
| Muse Glimmer | Meta; Apache 2.0 açık ağırlık, yoğun 30B multimodal; Spark'tan distile | Metin ve resim → metin; PDF sayfasının görüntüye dönüştürülmesi gerekir | Yerel veya üçüncü taraf runtime; resmî 4-bit text GGUF 16,8 GB, görsel encoder ek 1,4 GB; kart yaklaşık 19 GB çalışma belleği öngörür |

Glimmer için Meta 24/32 GB sınıfı donanımı hedefler; 16 GB M5 üzerinde gerçek çalışma veya hız doğrulanmadı, bu nedenle önerilmez. Spark Open daha da büyük donanım gerektirir. Meta Spark Open ve Glimmer için 100'den çok dil içeren eğitimden söz eder; bu Türkçede doğrulanmış kalite veya destek garantisi değildir. Spark/Ember için burada Türkçe desteği doğrulanamadı. Model API için Meta coğrafi ve faturalama koşullarına yönlendiriyor; Türkiye'de bu hesapla erişim ve her modelin kullanılabilirliği doğrulanmadı. Meta tüketici Muse uygulamasının çoğu kullanım için ücretsiz olduğunu ifade eder; bu kullanıcının Türkiye'deki hesap erişimi, seçilebilir model ve sınırlar doğrulanmadı. Manuel tüketici arayüzü yalnız kullanıcı tarafından, koşullar ve gizlilik değerlendirilerek kullanılabilir; scraping/otomasyon yok.

Meta Model API fiyatlandırması kullanım başınadır: Spark standart mod giriş/çıkış 1M token için sırasıyla $1,25/$4,25; Ember 200K giriş tokenine kadar $0,10/$0,50. Bunlar fiyatlandırma sayfasındaki değerlerdir ve değişebilir. Contributor modunda içerik gelecekteki Meta modellerinin eğitiminde kullanılabilir. Meta harcama bildiriminin katı üst sınır olmadığını açıklar; dolayısıyla sıfır ücret koşulu API'yi devre dışı tutmayı gerektirir. Kredi, ödeme yöntemi veya abonelik oluşturulmadı.

Multimodal model farklı veri türlerini birlikte işler. Açık ağırlık yerel çalışma imkânı sunar fakat donanım ihtiyacı ve lisans şartlarını ortadan kaldırmaz; bulut API ise uzaktan çağrı ve servis ücretleri doğurabilir. Distillation büyük öğretmen modelin davranışlarını daha küçük öğrenciye aktarma yaklaşımıdır. Mixture of Experts (MoE) her token için uzmanların yalnız bir kısmını etkinleştirir; toplam ağırlıkların depolama/bellek ihtiyacı aktif parametre sayısıyla aynı değildir.

Muse, kaynak ve görsel değerlendirme açısından başlangıçta potansiyel adaydı; otomatik kullanımı maliyet, erişim veya yerel donanım koşullarına bağlı olduğu için bu aşamada çalıştırılmamıştır.

Kaynaklar: [Spark](https://dev.meta.ai/docs/muse-spark), [Spark Open](https://dev.meta.ai/docs/muse-spark-open), [Ember](https://dev.meta.ai/docs/muse-ember), [Glimmer](https://huggingface.co/meta-models/Muse-Glimmer-30B-GGUF), [fiyatlar](https://dev.meta.ai/docs/pricing-rate-limits), [harcama bildirimi](https://dev.meta.ai/help/billing/spend-limit-alert), [coğrafi uygunluk](https://dev.meta.ai/help/accounts-and-login/supported-countries), [tüketici kullanımı](https://muse.ai/business).
