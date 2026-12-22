"""Adaptive RAG: soruya göre arama yolunu seçer. Kural tabanlıdır, ek model çağrısı yapmaz."""
import re

_DEFINITION = re.compile(r'\b(nedir|ne demektir)\s*[?.!]*\s*$', re.IGNORECASE)
_COMPARISON = re.compile(r'fark|arasında|bileşen|adım|unsur|karşılaştır|neden|nasıl|hangi', re.IGNORECASE)
_ABBREVIATION = re.compile(r'\b[A-ZÇĞİÖŞÜ]{3,}')
MAX_SIMPLE_WORDS = 6

ROUTES = {
    # Kısa tanım sorusu: iki dilli anlam araması ve reranker yeterli.
    'simple': {'keyword': False, 'pool': 20},
    # Diğer sorular: Hybrid RAG (anlam araması + BM25, RRF) ve reranker.
    'hybrid': {},
}
LABELS = {'simple': 'Kısa tanım sorusu → anlam araması + reranker',
          'hybrid': 'Hybrid RAG → anlam araması + BM25 (RRF) + reranker'}


def choose_route(question):
    """Kısaltma geçen sorularda kelime araması işe yaradığı için hybrid yol seçilir."""
    simple = (_DEFINITION.search(question) and len(question.split()) <= MAX_SIMPLE_WORDS
              and not _COMPARISON.search(question) and not _ABBREVIATION.search(question))
    return 'simple' if simple else 'hybrid'
