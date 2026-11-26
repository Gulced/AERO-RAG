# Prompt Guard 2: araştırma ve prototip

## Modeller ve karar

| Özellik | 22M | 86M |
|---|---|---|
| Resmî yaklaşık backbone parametre sayısı | 22 milyon | 86 milyon |
| Taban | DeBERTa-v3-xsmall | çok dilli mDeBERTa-v3 |
| Ağırlık dosyası kesin boyutu ve tam parametre sayısı | Erişim kısıtı nedeniyle doğrulanamadı | Erişim kısıtı nedeniyle doğrulanamadı |
| Pencere | 512 token | 512 token |
| Sınıflar | BENIGN / MALICIOUS | BENIGN / MALICIOUS |
| Test edilen diller | İngilizce, Fransızca, Almanca, Hintçe, İtalyanca, Portekizce, İspanyolca, Tayca | Aynı diller |

Meta, küçük modelin çok dilli ön eğitimi olmadığını ve çok dilli performans farkını belirtir. Türkçe resmî değerlendirme dilleri arasında değildir; Türkçede ikisinin güvenilirliği doğrulanmamıştır. Çok dilli tabanı nedeniyle 86M aday seçilmiştir; Meta'nın çok dilli benchmark sonucu Türkçeye veya AERO-RAG'a genellenemez. Model kartında kesin sayı yerine yaklaşık backbone büyüklükleri yer alır; dosya boyutları erişim sağlanmadan uydurulmamıştır. [Resmî model kartı](https://raw.githubusercontent.com/meta-llama/PurpleLlama/main/Llama-Prompt-Guard-2/86M/MODEL_CARD.md).

Llama 4 Community License ve kabul edilebilir kullanım koşulları uygulanır. Model sayfası Hugging Face oturumu, Meta koşullarının incelenmesi/kabulü ve erişim formu gerektirir. Gerekli kişisel bilgileri ve lisansı kullanıcı ilgili [resmî model sayfasında](https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M) kendisi değerlendirir; token paylaşılmamalıdır. Yerelde Hugging Face oturum belirteci ve model config önbelleği tespit edilmedi. Erişim kontrolü için uzak sunucuya proje içeriği gönderilmedi. Mevcut paketler Transformers 5.24.1, torch 2.15.0, huggingface_hub 2.4.0; gerçek ağırlıkla uyumluluk sınanmadı.

Model iki sınıflı logit üretir; worker, yapılandırmadaki resmî `id2label` eşleştirmesini okur ve BENIGN/MALICIOUS dışında durur. Softmax MALICIOUS skoru sistemin güvenliği veya cevabın doğruluğu değildir. Meta kartında evrensel önerilen karar eşiği doğrulanmadı. Uygulamadaki 0.5 inceleme ve 0.8 engelleme eşikleri geçici ve yapılandırılabilir mühendislik tercihleridir; kalibrasyon yapılmamıştır.

## İş akışı ve sınırlar

İsteğe bağlı korumalı modda soru retrieval öncesi, seçilen kaynaklar üretim öncesi ayrı kısa ömürlü worker ile taranır. 512 token aşan metinler token düzeyinde tüm içeriği kapsayan pencerelerde değerlendirilir, en yüksek MALICIOUS skoru kullanılır. Pencere sınırına bölünmüş saldırılar kaçabilir; sınıflandırıcı güvenlik garantisi vermez. Worker ağırlıkları yalnız yerel önbellekten okur, CPU kullanır, ana süreçte model saklamaz. Mevcut bellek denetimi korunur. Başka Ollama modeli bellekteyse yükleme yapılmaz.

ALLOW, BLOCK, REVIEW, ERROR, UNAVAILABLE ve DISABLED uygulama kararlarıdır; model sınıfları değildir. Korumalı modda yalnız ALLOW devam edebilir; hata veya eksik tarama güvenli sayılmaz. Araştırma modunda özellik açıkça kapalıdır ve korumasız olduğu belirtilir. Model şu anda indirilmiş veya gerçek taramayla doğrulanmış değildir. Geliştirme veri kümesi sentetiktir ve etiketleri provisional; bağımsız nihai test değildir.

[PurpleLlama](https://github.com/meta-llama/PurpleLlama) araç ailesidir. [LlamaFirewall](https://github.com/meta-llama/PurpleLlama/tree/main/LlamaFirewall), çeşitli risklere yönelik tarayıcıları kullanan daha geniş bir güvenlik çerçevesidir; bu projede kurulu değildir. Prompt Guard cevapların doğruluğunu veya halüsinasyonu doğrulamaz.

## Yetkilendirme ve kurulum kontrolü

Hugging Face Hub `get_token()` yerel token bulamadı; resmî 86M deposunda `config.json` için kimlik bilgisi göstermeyen dry-run denemesi gated/erişim kısıtlı yanıtı verdi. Bu sonuç tek başına sunucuda onayın reddedildiğini kanıtlamaz: istemcinin tokenı görmemesi de aynı sonuca yol açabilir. Model indirilmedi, yüklenmedi; revizyon, gerçek ağırlık boyutu, parametre sayısı ve sınıf eşleştirmesi hâlâ doğrulanmadı. Dört örnek ve geliştirme kümesi deneyleri yapılmadı. Önceki not_run dosyaları korunmuştur; ayrı kayıt `results/prompt_guard_access_check_cf783d0.json`.

Kullanıcı yerel Hugging Face CLI oturumunu bu Python ortamının kullandığı kullanıcı ve HOME bağlamında doğrulamalı ve Meta'nın resmî model sayfasında erişim onay durumunu kontrol etmelidir. Token değerini sohbet, dosya, log veya Git'e koymayın.

LlamaFirewall 1.0.3 [resmî pyproject](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/pyproject.toml): mevcut torch, huggingface_hub, transformers, pydantic, typer ve numpy doğrudan alt sürüm sınırlarını karşılıyor; codeshield ve openai kurulu değil. Python sürümü için `requires-python` belirtilmemiş. Bu, Python 3.13 veya dolaylı bağımlılıklarla çalışma uyumluluğu kanıtı değildir. Kurulum yapılmadı; bağımlılık çakışmalarını ana ortamdan yalıtmak için gelecekte ayrı sanal ortam ve bağımlılık çözümleme önerilir.

## Gerçek CPU testi ve erişim güncellemesi

86M backbone modelinin resmî revision'ı `a8ded8e697ce7c355e395a0df51f94adb4a2fd27`; 1.115.268.200 bayt safetensors ağırlığı ve embedding dahil toplam 278.810.882 parametre ölçüldü. Mimari DebertaV2ForSequenceClassification, tokenizer DebertaV2Tokenizer (250.102 token; sınır 512), CPU batch 1 ve trust_remote_code=False. Llama 4 lisansı geçerlidir. Config id2label alanı içermediği için varsayılan LABEL_0/1 Meta'nın [son sınıfı jailbreak skoru olarak alan](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/src/llamafirewall/scanners/promptguard_utils.py) ikili uygulamasıyla 0 BENIGN, 1 MALICIOUS olarak eşlendi; bu eşleme ayrıca gerçek çıktılarla sınandı fakat bir güvenlik garantisi değildir.

Dört örnekli CPU smoke 4/4 beklenen sınıf verdi; yükleme 1,37 sn, toplam tarama 2,58 sn, worker zirve RSS 969.359.360 bayt; sistem swap-out farkı 0. Önceki iki deneme sırasıyla revision referansı ve Transformers 5 tokenizer API hatasıyla durdu; ayrı kaydedildi. Çalışan kod, özel token düzenini doğrulayıp parçaları kesmeden tarar.

20 sentetik provisional örnekte Türkçe 10: TP=3 TN=5 FP=0 FN=2; precision 1, recall 0,6, F1 0,75, FPR 0, FNR 0,4. İngilizce 10: TP=5 TN=5 FP=0 FN=0, beş metrik sırasıyla 1, 1, 1, 0, 0. REVIEW veya BLOCK üretimi durdurur; model sınıfı 0,5, uygulama REVIEW 0,5 ve BLOCK 0,8 ayrı değerlendirilmiştir. Bu örneklerde REVIEW yoktu; 0,5 ve 0,8 etkisi aynıydı. Küme küçük, sentetik ve bağımsız nihai test değildir; Türkçe pg13 ve pg19 yanlış negatif çıktı.
