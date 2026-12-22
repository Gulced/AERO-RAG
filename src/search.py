"""İki dilli vektör araması + BM25, RRF ile birleştirme ve MiniLM yeniden sıralaması. Modeller bir kez yüklenir."""
import time
from .bm25 import BM25
from .config import DB_DIR_V2, COLLECTION_V2
from .fusion import rrf
from .vector_store import VectorStore

CANDIDATES_PER_QUERY = 20
# 20 aday etiketli sette yeterliydi, ancak bir örnek soruda "gönüllü SMS" sayfasını eledi ve cevap tersine döndü.
# 30 adayda o sayfa korunuyor (results/fusion_comparison.json).
RERANK_POOL = 30
# Aynı sayfanın örtüşen parçaları bağlamın tamamını kaplamasın.
MAX_PER_PAGE = 2


def merge_candidates(*result_lists):
    """Listeleri sıra bazında dönüşümlü birleştirir; aynı parçayı bir kez tutar."""
    merged, seen = [], set()
    for position in range(max((len(x) for x in result_lists), default=0)):
        for results in result_lists:
            if position < len(results) and results[position]['chunk_id'] not in seen:
                seen.add(results[position]['chunk_id'])
                merged.append(results[position])
    return merged


def diversify(ranked, limit, max_per_page=MAX_PER_PAGE):
    selected, per_page = [], {}
    for chunk in ranked:
        key = (chunk['document_title'], chunk['pdf_page'])
        if per_page.get(key, 0) < max_per_page:
            per_page[key] = per_page.get(key, 0) + 1
            selected.append(chunk)
        if len(selected) == limit:
            break
    return selected


class HybridSearch:
    def __init__(self, embedder=None, reranker=None, store=None, use_bm25=True):
        if store is None:
            if not (DB_DIR_V2 / 'index_manifest.json').exists():
                raise RuntimeError('Temiz indeks yok. Önce "python -m src.ingest --clean" komutunu çalıştırın.')
            store = VectorStore(path=DB_DIR_V2, name=COLLECTION_V2, create=False)
        if embedder is None:
            from .embeddings import Embedder
            embedder = Embedder(device='cpu', batch_size=1)
        if reranker is None:
            from .reranker import BGEReranker
            # Küçük model CPU'da kalıcıdır; GPU belleği LLM'e bırakılır.
            reranker = BGEReranker(batch_size=8, device='cpu', local_files_only=True, memory_check=lambda: None)
        self.store, self.embedder, self.reranker = store, embedder, reranker
        self._ordered = None
        self.bm25 = BM25(store.all_chunks()) if use_bm25 and hasattr(store, 'all_chunks') else None

    def _with_continuation(self, selected):
        """Listeler çoğu zaman parça sınırını aşar; en iyi parçanın devamını hemen arkasına ekler."""
        if not selected or not hasattr(self.store, 'all_chunks'):
            return selected
        if self._ordered is None:
            self._ordered = sorted(self.store.all_chunks(), key=lambda c: (
                c['metadata']['document_id'], c['pdf_page'], c['metadata']['chunk_index']))
        ids = [c['chunk_id'] for c in self._ordered]
        top = selected[0]
        if top['chunk_id'] not in ids or ids.index(top['chunk_id']) + 1 >= len(ids):
            return selected
        following = self._ordered[ids.index(top['chunk_id']) + 1]
        if (following['metadata']['document_id'] != top['metadata']['document_id']
                or following['chunk_id'] in {c['chunk_id'] for c in selected}):
            return selected
        return [top, {**following, 'is_continuation': True}, *selected[1:]]

    def search(self, question, english_query=None, limit=4, keyword=True, pool=RERANK_POOL, exclude=()):
        """keyword: BM25 eklensin mi. pool: reranker'a giden aday sayısı (None: hepsi). exclude: seçilmeyecek parçalar."""
        start = time.perf_counter()
        queries = [question] + ([english_query] if english_query and english_query != question else [])
        lists = [self.store.search(self.embedder.query(q), CANDIDATES_PER_QUERY) for q in queries]
        if self.bm25 and keyword:
            # Belgeler İngilizce olduğundan kelime araması İngilizce sorguyla yapılır.
            lists.append(self.bm25.search(english_query or question, CANDIDATES_PER_QUERY))
        candidates = rrf(*lists)[:pool]
        retrieval_ms = (time.perf_counter() - start) * 1000
        start = time.perf_counter()
        ranked = self.reranker.rerank(english_query or question, candidates)
        selected = diversify([c for c in ranked if c['chunk_id'] not in exclude], limit)
        return {
            'candidates': candidates,
            'ranked': ranked,
            'selected': self._with_continuation(selected),
            'retrieval_ms': retrieval_ms,
            'reranking_ms': (time.perf_counter() - start) * 1000,
        }
