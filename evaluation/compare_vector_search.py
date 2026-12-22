"""ChromaDB ile FAISS'i aynı vektörlerde karşılaştırır.

FAISS ve torch aynı süreçte yüklenince OpenMP çakışmasıyla program duruyor. Bu yüzden sorgu vektörleri
ayrı bir süreçte hesaplanır (--vectors), karşılaştırma torch yüklenmeden yapılır.
"""
import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import numpy as np
from src.config import ROOT, DB_DIR_V2, COLLECTION_V2

TOP_K = 20
REPEATS = 50


def queries():
    data = json.loads((ROOT / 'results/retrieval_eval_v2.json').read_text(encoding='utf-8'))
    return [q[key] for q in data['queries'] for key in ('question', 'english_query')]


def write_vectors(target):
    from src.embeddings import Embedder
    embedder = Embedder(device='cpu', batch_size=1)
    np.save(target, np.array([embedder.query(q) for q in queries()], dtype='float32'))


def timed(function, vectors):
    """Sorgu başına medyan süre (ms) ve her sorgunun sonuç kimlikleri."""
    times, found = [], []
    for vector in vectors:
        for _ in range(REPEATS):
            start = time.perf_counter()
            ids = function(vector)
            times.append((time.perf_counter() - start) * 1000)
        found.append(ids)
    return statistics.median(times), found


def main():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'queries.npy'
        subprocess.run([sys.executable, '-m', 'evaluation.compare_vector_search', '--vectors', str(path)],
                       cwd=ROOT, check=True)
        vectors = np.load(path)
    import chromadb
    import faiss
    collection = chromadb.PersistentClient(path=str(DB_DIR_V2)).get_collection(COLLECTION_V2, embedding_function=None)
    stored = collection.get(include=['embeddings'])
    matrix = np.array(stored['embeddings'], dtype='float32')
    faiss.normalize_L2(matrix)
    index = faiss.IndexFlatIP(matrix.shape[1])
    index.add(matrix)
    ids = stored['ids']

    def with_faiss(vector):
        query = vector.reshape(1, -1).copy()
        faiss.normalize_L2(query)
        return [ids[i] for i in index.search(query, TOP_K)[1][0]]

    def with_chroma(vector):
        return collection.query(query_embeddings=[vector.tolist()], n_results=TOP_K, include=['distances'])['ids'][0]

    chroma_ms, chroma = timed(with_chroma, vectors)
    faiss_ms, exact = timed(with_faiss, vectors)
    overlap = [len(set(a) & set(b)) / TOP_K for a, b in zip(chroma, exact)]
    out = {'chunks': len(ids), 'queries': len(vectors), 'top_k': TOP_K, 'repeats': REPEATS,
           'chroma_median_ms': round(chroma_ms, 3), 'faiss_median_ms': round(faiss_ms, 3),
           'mean_overlap': round(sum(overlap) / len(overlap), 4), 'min_overlap': round(min(overlap), 4),
           'same_first_result': sum(a[0] == b[0] for a, b in zip(chroma, exact)),
           'note': 'FAISS IndexFlatIP tam arama yapar; ChromaDB HNSW yaklaşık arama kullanır.'}
    (ROOT / 'results/vector_search_comparison.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--vectors':
        write_vectors(sys.argv[2])
    else:
        main()
