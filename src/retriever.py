"""Embedding ve isteğe bağlı gelecekteki sonuç sıralayıcısını birleştirir."""
import json
from .config import MANIFEST
from .vector_store import VectorStore
from .embeddings import Embedder

class Retriever:
    def __init__(self, store=None, embedder=None, reranker=None):
        if store is None and not MANIFEST.exists(): raise RuntimeError('İndeks manifesti bulunamadı')
        self.store=store or VectorStore(create=False)
        if store is None:
            manifest=json.loads(MANIFEST.read_text())
            if manifest.get('status') != 'complete' or self.store.collection.count()!=manifest.get('chunk_count'):
                raise RuntimeError('İndeks tamamlanmamış veya kayıt sayısı uyuşmuyor')
        self.embedder=embedder or Embedder()
        self.reranker=reranker
    def search(self, question, top_k=10):
        if not question.strip(): raise ValueError('Soru boş olamaz')
        results=self.store.search(self.embedder.query(question),top_k)
        return self.reranker(question,results) if self.reranker else results
