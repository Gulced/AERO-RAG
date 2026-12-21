from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
PDF_DIR = DATA / 'pdfs'
SOURCES = DATA / 'sources.json'
DB_DIR = DATA / 'chroma_db'
MANIFEST = DB_DIR / 'index_manifest.json'
MODEL = 'intfloat/multilingual-e5-small'
COLLECTION = 'aero_rag_v1'
CHUNK_SIZE = 350
CHUNK_OVERLAP = 50
BATCH_SIZE = 16
EMBEDDING_DIM = 384
PIPELINE_VERSION = '1.0.2'
RERANKER_MODEL = 'cross-encoder/mmarco-mMiniLMv2-L12-H384-v1'
BGE_RERANKER_MODEL = 'BAAI/bge-reranker-v2-m3'

OLLAMA_HOST = 'http://127.0.0.1:11434'
LLM_MODEL = 'llama3.2:3b'
# Canlı asistanın ana modeli; 3B hafif yedek olarak kalır.
ASSISTANT_MODEL = 'llama3.1:8b-instruct-q4_K_M'
# Temizlenmiş indeks ayrı dizinde tutulur; 470 kayıtlık v1 deney indeksi korunur.
DB_DIR_V2 = DATA / 'chroma_db_v2'
COLLECTION_V2 = 'aero_rag_v2'
PIPELINE_VERSION_V2 = '2.0.0'
GENERATION_PARAMETERS = {'temperature': 0, 'seed': 42, 'num_ctx': 4096, 'num_predict': 512, 'top_p': 0.9}
LOW_MEMORY_PARAMETERS = {**GENERATION_PARAMETERS, 'num_ctx': 2048, 'num_predict': 256}
RETRIEVAL_TOP_K = 10
CONTEXT_CHUNKS = 3
ASSISTANT_PARAMETERS = {'temperature': 0, 'seed': 42, 'num_ctx': 4096, 'num_predict': 700, 'top_p': 0.9}
# Asistan istemleri İngilizcedir; ölçülen oran yaklaşık 4 karakter/token olduğundan 3 ihtiyatlı bir tahmindir.
ASSISTANT_CHARS_PER_TOKEN = 3
# Sunum sırasında model her soruda yeniden yüklenmesin.
ASSISTANT_KEEP_ALIVE = '15m'
