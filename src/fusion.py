"""Reciprocal Rank Fusion: skorları değil sıra numaralarını birleştirir."""

K = 60


def rrf(*result_lists, k=K):
    """Her listede r. sıradaki parça 1/(k+r) puan alır; puanlar toplanır."""
    scores, chunks = {}, {}
    for results in result_lists:
        for rank, chunk in enumerate(results, 1):
            key = chunk['chunk_id']
            chunks.setdefault(key, chunk)
            scores[key] = scores.get(key, 0.0) + 1 / (k + rank)
    return [{**chunks[key], 'rrf_score': scores[key]} for key in sorted(scores, key=lambda x: -scores[x])]
