# Kaynaklar

- [FAA AC 120-92D — Safety Management Systems for Aviation Service Providers](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-92D_FAA_Web.pdf)
- [FAA Risk Management Handbook FAA-H-8083-2A](https://www.faa.gov/regulationspolicies/handbooksmanuals/risk-management-handbook-faa-h-8083-2a)
- [Ollama Chat API](https://docs.ollama.com/api/chat)
- [Ollama Llama 3.2 model bilgisi](https://ollama.com/library/llama3.2)
- [Multilingual E5 Small model kartı](https://huggingface.co/intfloat/multilingual-e5-small)
- [Chroma giriş dokümanı](https://docs.trychroma.com/docs/overview/introduction)
- [Milvus genel bakış](https://milvus.io/docs/overview.md)
- [FAISS dokümantasyonu](https://faiss.ai/)
- [Ollama structured outputs ve JSON Schema](https://docs.ollama.com/capabilities/structured-outputs)
- [Ollama üretim parametreleri](https://docs.ollama.com/modelfile#parameter)
- [Pydantic model doğrulama](https://docs.pydantic.dev/latest/concepts/models/)
- [BAAI BGE reranker v2 M3 model kartı, lisans ve Sentence Transformers örneği](https://huggingface.co/BAAI/bge-reranker-v2-m3)
- [BGE model dosyaları ve boyutları](https://huggingface.co/BAAI/bge-reranker-v2-m3/tree/main)
- [Sentence Transformers CrossEncoder referansı](https://sbert.net/docs/package_reference/cross_encoder/model.html)
- [MiniLM reranker model kartı ve lisans](https://huggingface.co/cross-encoder/mmarco-mMiniLMv2-L12-H384-v1)
- [MiniLM model mimarisi](https://huggingface.co/cross-encoder/mmarco-mMiniLMv2-L12-H384-v1/blob/main/config.json)
- [mMARCO veri kümesinin desteklenen dilleri](https://huggingface.co/datasets/unicamp-dl/mmarco)
- [Ollama FAQ — keep_alive ve model belleği](https://docs.ollama.com/faq)
- [PyTorch MPS arka ucu](https://pytorch.org/docs/stable/notes/mps.html)
- [Ollama Llama 3.1 8B Q4_K_M model kaydı](https://ollama.com/library/llama3.1:8b-instruct-q4_K_M)
- [llama.cpp quantization referansı](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md)
- [llama.cpp Q4_K_M tensör karışımı açıklaması](https://github.com/ggml-org/llama.cpp/blob/master/docs/backend/OPENVINO.md)
- [Meta Llama 3.1 8B Instruct model kartı](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct)
- [Meta Llama 3.2 3B Instruct model kartı](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct)

## Streamlit ve uygulama mimarisi

- Streamlit, [temel mimari](https://docs.streamlit.io/develop/concepts/architecture/architecture) ve [Session State](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state): betiğin yeniden çalışması ve oturum durumu.
- [FastAPI resmî dokümantasyonu](https://fastapi.tiangolo.com/): alternatif Python API mimarisi.

## Ollama sürümüne sabit kaynaklar ve tokenizer

- [Ollama v0.40.18 API türleri](https://github.com/ollama/ollama/blob/v0.40.18/api/types.go), [sunucu rotaları](https://github.com/ollama/ollama/blob/v0.40.18/server/routes.go) ve [llama-server adaptörü](https://github.com/ollama/ollama/blob/v0.40.18/llm/llama_server.go).
- [Meta Llama 3.2 3B Instruct model kartı ve erişim koşulları](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct).

## Prompt Guard

- Meta, [Prompt Guard 2 model kartı](https://raw.githubusercontent.com/meta-llama/PurpleLlama/main/Llama-Prompt-Guard-2/86M/MODEL_CARD.md).
- Meta, [LlamaFirewall](https://github.com/meta-llama/PurpleLlama/tree/main/LlamaFirewall) ve [PurpleLlama](https://github.com/meta-llama/PurpleLlama).

## LlamaFirewall kaynak kodu

- [Resmî README](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/README.md), [paket tanımı](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/pyproject.toml), [PromptGuard scanner](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/src/llamafirewall/scanners/prompt_guard_scanner.py) ve [yardımcı kod](https://github.com/meta-llama/PurpleLlama/blob/main/LlamaFirewall/src/llamafirewall/scanners/promptguard_utils.py).
