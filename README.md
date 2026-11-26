# AERO-RAG

AERO-RAG, FAA'nın havacılık emniyeti (Aviation Safety) belgelerinde Türkçe sorguyla kaynaklı metin aramayı amaçlayan akademik bir prototiptir. Aviation Security ayrı bir kavramdır. Gerçek uçuş kararları için kullanılmamalıdır.

PDF işleme, yerel E5 embedding, kalıcı ChromaDB ve Ollama tabanlı sıralı retrieval/üretim akışı, beş bölümlü Streamlit arayüzüyle sunulur. Bellek koruması uygunsuz koşullarda sorguyu durdurabilir.

## Yerel arayüz

Ollama servisi açıkken proje klasöründe `.venv/bin/streamlit run app.py --server.address 127.0.0.1` komutunu çalıştırın ve http://127.0.0.1:8501 adresini açın. Varsayılan model Llama 3.2 3B, varsayılan çalışma yöntemi sıralı yürütmedir. Son gerçek arayüz denemesi sistem swap-out korumasında üretimden önce durdu; tamamlanmış cevap olarak değerlendirilmez.

## Çalıştırma

Python 3.13 sanal ortamı için `source .venv/bin/activate`; bağımlılıklar `requirements.txt` ve `requirements-lock.txt` içindedir. FAA belgelerinin ve kaynak kayıtlarının konumları `data/sources.json` dosyasındadır. Önceden indirilmiş `intfloat/multilingual-e5-small` modeli yerel Hugging Face önbelleğinde bulunmalıdır; çalışma kodu yeni model indirmez.

```bash
python -m src.ingest
python -m pytest -q
```

İndeksleme `data/chroma_db/` içinde `aero_rag_v1` koleksiyonunu ve manifesti oluşturur. Kaynakların SHA-256 değerleri doğrulanır. Aynı girdilerin yeniden çalıştırılması deterministik ID ile çoğaltma yapmaz. Kaynak, model veya ayarlar değişirse işlem verileri silmeden durur; yeni indeks için eski dizini koruyarak farklı konuma taşıyın ve yeniden oluşturun. İşlem yarım kalırsa aynı girdilerle tekrar çalıştırılabilir. Eş zamanlı indeksleme çalıştırmayın.

Python üzerinden arama:

```python
from src.retriever import Retriever
retriever = Retriever()  # model bir kez yüklenir
for result in retriever.search('SMS nedir?', top_k=10):
    print(result['document_title'], result['pdf_page'], result['similarity'])
```

Skorlar kosinüs benzerliğidir; güven veya doğruluk yüzdesi değildir. Fiziksel sayfa 1 tabanlıdır; basılı numara güvenilir biçimde bulunamadığında boştur. Görsel içeren sayfalarda OCR yapılmaz. Ayrıntılar: [mimari](docs/architecture.md), [veri seti](docs/dataset.md) ve [yol haritası](docs/roadmap.md).

## Terminalde cevap üretimi

Ollama servisi ve `llama3.2:3b` yerel olarak hazır olmalıdır:

```bash
python -m src.cli --mode baseline --question "SMS nedir?"
python -m src.cli --mode rag --question "SMS nedir?"
python -m src.cli --mode compare --question "SMS nedir?"
```

Baseline doküman destekli değildir. RAG ilk 10 parçanın ilk 3'ünü bağlama koyar; kaynak kimliği kontrolü iddia-kaynak uyumunu doğrulamaz ve model atıf üretmeyebilir. Gerçek denemede yedi RAG yanıtının hiçbirinde doğrulanabilir kaynak kimliği oluşmadı. Bağlam sınırı Llama tokenizer'ı olmadan yaklaşık denetlenir; kesin kesilmeme garantisi vermez. Ham yanıtlar `results/generation_smoke_test.json`, ayrıntılı deney kaydı [experiment_log.md](docs/experiment_log.md) içindedir.

Deneysel JSON Schema modu (eski serbest metin modu korunur):

```bash
python -m src.cli --mode rag --structured --question "SMS nedir?"
```

`validation` içinde JSON/şema ve kaynak kimliği kontrolü bulunur; ham çıktılar korunur. Şema veya kimlik geçerliliği cevap doğruluğu değildir. İlk karşılaştırmada yapılandırılmış modlar güvenilir yanıt üretmediğinden varsayılan yapılmamıştır. Sonuçlar `results/generation_improvement_test.json` içindedir.

Reranker altyapısı eklenmiştir. BGE, yüksek sistem swap kullanımı nedeniyle indirilmedi veya gerçek veride çalıştırılmadı; daha sonra küçük MiniLM modeli ayrı süreçlerde test edildi. `--mode reranked_rag` ve `--mode compare --include-reranker` deneysel seçeneklerdir; bellek koruması uygunsuz koşullarda işlemi durdurur. Standart modlar aynen korunur. `results/retrieval_comparison.csv` BGE aşamasına aittir: A satırları eski deneydendir ve B çalıştırılmamıştır. MiniLM sonuçları ayrı dosyalardadır.

26.11.2026 bellek kontrolünde eski swap hacmi tek başına engel sayılmadı; kısa ön kontrol aktif swap hareketini proje güvenlik eşiğinin üzerinde gördüğünden BGE yine yüklenmedi. Ayrıntılar ve yeniden çalıştırma tasarımı [bellek notunda](docs/reranker_memory_2026-11-26.md).

Küçük MiniLM reranker varsayılan aday olarak yapılandırıldı; BGE açık seçenek olarak korunur. CPU ve MPS üzerinde bağımsız süreçlerde 1/3/10 aday ve önceki yedi sorguda sıralama ölçüldü. Llama karşılaştırması aktif swap artışı nedeniyle beş yanıttan sonra durduruldu; gerçek reranked CLI ile tam uçtan uca LLM testi henüz yapılmadı. Ayrıntı ve sınırlar [deney günlüğünde](docs/experiment_log.md).

Bellek verimli deneysel seçenek: `.venv/bin/python -m src.cli --sequential --mode reranked_rag --question "Tehlike ve risk arasındaki fark nedir?"`. Retrieval ve reranker ayrı worker süreçlerindedir; Llama isteğinde `keep_alive=0` kullanılır. `--sequential --structured` seçeneği kod ve mock testleriyle eklenmiştir; iki modelle gerçek şema deneyi bellek durdurması nedeniyle yapılmamıştır. İki ilk soru ve Oracle için `.venv/bin/python -m evaluation.sequential_experiment`; ek sorular için `--extended` kullanılır. Checkpoint aynı deneyin bitmiş cevaplarını atlar. Ayrıntılar [deney günlüğünde](docs/experiment_log.md).

Model seçimi: `python -m src.cli --sequential --model llama3.2:3b --mode rag --question "SMS nedir?"`. Sıralı `--structured` da kod olarak desteklenir fakat 8B karşılaştırması bellek durdurması nedeniyle gerçek modelle sınanmadı. 8B kısa testi ve bellek olayı için [deney günlüğüne](docs/experiment_log.md) bakın.

Düşük Bellek Modu arayüz seçeneği ve CPU worker yapılandırması hazırlanmıştır. Kesin bağlam ve kaynak bütünlüğü denetimi doğrulanana kadar bu mod model yüklemeden durur; henüz gerçek modelle test edilmemiştir.

### Yerel çalışma profilleri

Asistandaki varsayılan Ekonomik Mod, yerel LlamaFirewall kural taramasını, E5/Chroma erişimini ve MiniLM yeniden sıralamasını sıralı süreçlerle kullanır. Prompt Guard ve Llama Guard bu modda çalışmaz; tam AI güvenlik koruması sağlamaz. Tam Korumalı Mod bu modelleri de zorunlu kullanır ve hata halinde sessizce geri dönmez. Baseline, standart RAG ve karşılaştırma Deneysel Moddadır. Structured Output tüm profillerde seçilebilir; JSON, şema ve kaynak kimliği ayrı değerlendirilir. JSON geçerliliği olgusal doğruluk değildir. Düşük Bellek Modu kesin bağlam doğrulaması tamamlanana kadar engellidir.

26 Kasım 2026 tarihinde aynı soru için gerçek tarayıcı Baseline, standart RAG, Ekonomik ve Tam Korumalı sorguları tamamlandı; bu gözlem bütün koşullarda başarı garantisi değildir. Ekonomik structured denemesinde şema geçerli olsa da model yetersiz kanıt yanıtı verdi ve atıf üretmedi. Ayrıntı `results/economy_ui_probe_9a23604.json` dosyasındadır.
