# AERO-RAG veri seti

AERO-RAG, havacılıkta **emniyet** (Aviation Safety) konusuna odaklanır: operasyonel tehlikelerin ve risklerin yönetimi. Bu kavram, kasıtlı yasa dışı eylemlere karşı korunmayı ifade eden Aviation Security (havacılık güvenliği) ile aynı değildir. Belgeler, emniyet yönetimi ve risk değerlendirmesi hakkında resmî kaynaklı soruları incelemek için seçilmiştir.

Bu uygulama akademik bir prototiptir; gerçek uçuş kararları için kullanılmamalıdır.

## Belgeler

1. **Safety Management Systems for Aviation Service Providers**, FAA, AC 120-92D (2024). Emniyet politikası, emniyet risk yönetimi, emniyet güvencesi, emniyetin teşviki ve SMS uygulaması konularını kapsar. [Resmî PDF](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-92D_FAA_Web.pdf).
2. **Risk Management Handbook**, FAA, FAA-H-8083-2A (2022). Pilot odaklı tehlike tanımlama, risk değerlendirmesi, karar verme ve risk azaltma konularını kapsar. [Resmî kaynak sayfası](https://www.faa.gov/regulationspolicies/handbooksmanuals/risk-management-handbook-faa-h-8083-2a) ve [PDF](https://www.faa.gov/sites/faa.gov/files/2022-06/risk_management_handbook_2A.pdf).

Kaynak kimlikleri, indirme zamanları ve SHA-256 özetleri `data/sources.json` içindedir. Yayın yılları belgelerin üzerinde bulunan tarihlere dayanır.

## PDF ve metin çıkarma kontrolü

PyMuPDF ile tüm sayfalar açılıp `get_text()` kullanılarak tarandı. Metin çıkarılabilir sayfa, boşluklar çıkarıldıktan sonra en az bir karakter döndüren sayfa olarak sayıldı; bu ölçüt içerik kalitesini garanti etmez. Her iki dosya PDF olarak açıldı, parola gerektirmedi ve onarım gerektiren bozuk PDF olarak raporlanmadı.

| Belge | Fiziksel sayfa | Metin çıkarılabilir | Metin çıkarılamayan sayfa |
|---|---:|---:|---|
| AC 120-92D | 148 | 148 | Yok |
| Risk Management Handbook | 80 | 79 | 1: görsel içeren kapak |

El kitabının fiziksel 49 ve 80. sayfalarından yalnızca belge başlığı ve basılı sayfa numarası çıkarıldı; bu sayfalar anlamlı ana metin bakımından boştur. SMS belgesinin fiziksel 116 ve 117. sayfalarında şekil görselleri ve çıkarılabilir başlıklar vardır; şekillerin içindeki bilgiler bu testle bütünüyle çıkarılmış sayılmaz. OCR uygulanmadı; tabloların, şekillerin ve okuma sırasının eksiksizliği doğrulanmadı.

Örnek çıkarımlar: SMS belgesinin fiziksel 7. sayfasında `2.1.1 What is an SMS?` başlığı, el kitabının fiziksel 2. sayfasında `Risk Management Handbook` ve `2022` bilgisi okunabildi.

## Sayfa numaraları

Fiziksel PDF sayfaları 1'den sayılır; basılı numaralar ön sayfalarda Romen rakamları, ana metinde bölüm-sayfa biçimi kullanır. AC 120-92D'de fiziksel 2. sayfa basılı **ii**, fiziksel 5. sayfa **1-1**, fiziksel 7. sayfa **2-1**'dir. El kitabında fiziksel 3. sayfa basılı **i**, fiziksel 10. sayfa **1-1**, fiziksel 11. sayfa **1-2**'dir. Dolayısıyla sabit bir sayısal fark tüm belge için geçerli değildir. AC dosyasının incelenen sayfalarında PDF sayfa etiketi boşken, el kitabındaki etiketler bazı ön sayfalarda basılı numaralarla örtüşür; örneğin kapak için de `i` etiketi bulunduğundan etiket tek başına basılı numara kanıtı değildir. Kaynak gösteriminde fiziksel sayfa ve doğrulanmış basılı etiket ayrı tutulmalıdır.
