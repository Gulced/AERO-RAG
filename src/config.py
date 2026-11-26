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

OLLAMA_HOST = 'http://127.0.0.1:11434'
LLM_MODEL = 'llama3.2:3b'
GENERATION_PARAMETERS = {'temperature': 0, 'seed': 42, 'num_ctx': 4096, 'num_predict': 512, 'top_p': 0.9}
RETRIEVAL_TOP_K = 10
CONTEXT_CHUNKS = 3
