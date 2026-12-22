from src.bm25 import BM25
from src.search import HybridSearch


def chunk(chunk_id, text, page=1):
    return {'chunk_id': chunk_id, 'text': text, 'document_title': 'D', 'pdf_page': page,
            'metadata': {'document_id': 'd', 'chunk_index': 0}}


CHUNKS = [chunk('a', 'The PAVE checklist helps the pilot.', 1),
          chunk('b', 'Weather and terrain are part of the environment.', 2),
          chunk('c', 'The pilot reviews the weather before the flight.', 3)]


def test_rare_term_ranks_first_and_unmatched_chunks_are_left_out():
    found = BM25(CHUNKS).search('What is the PAVE checklist?', 3)
    assert [c['chunk_id'] for c in found] == ['a']


def test_stopwords_and_empty_query_match_nothing():
    index = BM25(CHUNKS)
    assert index.search('what is the', 3) == []
    assert index.search('', 3) == []
    assert BM25([]).search('pilot', 3) == []


class Store:
    def search(self, vector, k):
        return [{**CHUNKS[1], 'similarity': 0.5}]

    def all_chunks(self):
        return CHUNKS


class Embedder:
    def query(self, text):
        return [0.0]


class Reranker:
    def rerank(self, query, candidates):
        return [dict(c, cosine_similarity=c["similarity"]) for c in candidates]


def ids(use_bm25):
    search = HybridSearch(embedder=Embedder(), reranker=Reranker(), store=Store(), use_bm25=use_bm25)
    return [c['chunk_id'] for c in search.search('PAVE nedir?', 'What is PAVE?')['candidates']]


def test_bm25_adds_keyword_matches_to_the_candidate_pool():
    assert ids(False) == ['b']
    assert ids(True) == ['b', 'a']


def test_only_the_best_fused_candidates_reach_the_reranker():
    many = [chunk(str(i), 'pilot', i) for i in range(40)]

    class Wide(Store):
        def search(self, vector, k):
            return [{**c, 'similarity': 0.5} for c in many]

    search = HybridSearch(embedder=Embedder(), reranker=Reranker(), store=Wide(), use_bm25=False)
    assert len(search.search('soru', 'question')['candidates']) == 30
