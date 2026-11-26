# LlamaFirewall teknik ön hazırlığı

Bu belge entegrasyon planıdır; LlamaFirewall kurulmadı veya çalıştırılmadı. Meta'nın [README](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/README.md) dosyası Python 3.10 veya üzerini önkoşul olarak listeler. [pyproject.toml](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/pyproject.toml) Python `requires-python` alanı içermez. Bu ifadeler Python 3.13 ve ARM64 üzerinde bütün dolaylı bağımlılıkların veya çalışma zamanının sınandığı anlamına gelmez.

Projedeki torch 2.15.0, huggingface_hub 2.4.0, transformers 5.24.1, pydantic 2.14.4, typer 0.29.3 ve numpy 2.5.5, dosyadaki doğrudan alt sürüm koşullarını karşılar. `codeshield` ve `openai` bu ortamda kurulu değildir. Açık üst sınır olmaması, API uyumluluğu veya dolaylı bağımlılık çakışması bulunmadığı kanıtı değildir. README bazı scanner'ların harici servis anahtarı gerektirebildiğini belirtir; ücretli API kullanımı planlanmamaktadır.

## Önerilen yalıtım

Gelecekte kuruluma açık yetki verildiğinde `.venv-security` içinde bağımsız bir Python ortamı oluşturmak, ana `.venv` paketlerini korur. Önce Python 3.13 wheel ve bağımlılık çözümlemesi yapılmalı; sorun varsa uyumlu ayrı Python sürümü önerilmeli, mevcut Python değiştirilmemelidir. Ortam burada oluşturulmadı. Scanner, ana uygulamadan kısa ömürlü ayrı süreç ve sürümlü JSON sözleşmesiyle çağrılabilir; bellek ön kontrolü ve seri yürütme korunmalıdır.

## Mevcut Prompt Guard ile birleşme planı

- `SequentialEngine` içinde mevcut soru ve seçilmiş kaynak kontrol noktaları korunur. Ayrı bir adaptör, Firewall `ScanResult` kararını ve durumunu mevcut ALLOW/BLOCK/REVIEW/ERROR/UNAVAILABLE/DISABLED politikasına açıkça eşler; test edilmemiş hata türleri ALLOW sayılmaz.
- Mevcut Prompt Guard worker ile Firewall PromptGuardScanner aynı anda ikinci kez çalıştırılmaz. Hangisinin kullanılacağı açık yapılandırmayla seçilir; kapalı araştırma modu görünür kalır.
- Meta'nın [PromptGuard yardımcı kodu](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/src/llamafirewall/scanners/promptguard_utils.py) model yoksa otomatik indirme yapabilir, ortam değişkeni ayarlayabilir ve token girişi isteyebilir; ayrıca 512 token üzerinde `truncation=True` kullanır. Bunlar mevcut yalnız yerel, sessiz kesmesiz çalışmayla uyumlu sayılmaz ve entegrasyondan önce kontrol edilmelidir.
- Meta'nın [scanner kodunda](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/src/llamafirewall/scanners/prompt_guard_scanner.py) BLOCK gerekçesi tam taranan metni içerir. Sonuçların log/arayüz/veri dosyalarına taşınması öncesinde bu metin çıkarılmalı; kişisel ve proje içeriğinin yayılması engellenmelidir.
- İstek başına scanner süresi, sürüm, durum ve kararın kaydı; timeout, eksik model, taranmamış parça, sınır aşımı ve gizlilik testleri önceden tasarlanmalıdır. Gerçek model doğruluğu ve Türkçe performansı ayrıca ölçülmelidir.
