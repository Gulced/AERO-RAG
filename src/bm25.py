"""Okapi BM25: kelime eşleşmesine dayalı arama. Ek paket gerektirmez."""
import math
import re
from collections import Counter

K1 = 1.5
B = 0.75
# Soru kalıbındaki sık sözcükler eşleşmeyi bulanıklaştırmasın.
STOPWORDS = frozenset('a an and are as at be between by can do does for from how in is it its of on or that the '
                      'their this to what when which who why with'.split())


def tokenize(text):
    return [w for w in re.findall(r'[a-z0-9]+', text.lower()) if w not in STOPWORDS]


class BM25:
    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.counts = [Counter(tokenize(c['text'])) for c in self.chunks]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.average = sum(self.lengths) / len(self.lengths) if self.lengths else 0.0
        frequency = Counter(word for counts in self.counts for word in counts)
        total = len(self.chunks)
        self.idf = {w: math.log(1 + (total - n + 0.5) / (n + 0.5)) for w, n in frequency.items()}

    def search(self, query, top_k=10):
        words = set(tokenize(query))
        scored = []
        for index, counts in enumerate(self.counts):
            score = sum(self.idf[w] * counts[w] * (K1 + 1)
                        / (counts[w] + K1 * (1 - B + B * self.lengths[index] / self.average))
                        for w in words if counts.get(w))
            if score > 0:
                scored.append((score, index))
        scored.sort(key=lambda item: (-item[0], item[1]))
        # Kosinüs skoru yoktur; reranker alanın bulunmasını bekler.
        return [{**self.chunks[i], 'similarity': None, 'bm25_score': s} for s, i in scored[:top_k]]
