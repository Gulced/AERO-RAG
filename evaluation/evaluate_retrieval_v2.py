"""v1/v2, reranker ve iki dilli arama varyantlarını aynı etiketlerle karşılaştırır."""
import json, math
from pathlib import Path
from src.config import ASSISTANT_MODEL, ROOT
from src.llm import OllamaLLM
from src.query import plan_query
from src.bm25 import BM25
from src.search import HybridSearch, merge_candidates, diversify
from src.vector_store import VectorStore

K = 4


def score(results, relevant):
    """Sayfa düzeyinde: bir ilgili sayfa yalnız ilk görüldüğünde sayılır."""
    gold = {(x['document_id'], x['pdf_page']) for x in relevant}
    gains, seen = [], set()
    for chunk in results[:K]:
        key = (chunk['metadata']['document_id'], chunk['pdf_page'])
        gains.append(1 if key in gold and key not in seen else 0)
        seen.add(key)
    first = next((i for i, g in enumerate(gains, 1) if g), None)
    ideal = sum(1 / math.log2(i + 1) for i in range(1, min(len(gold), K) + 1))
    return {'hit': int(first is not None), 'recall': sum(gains) / len(gold), 'mrr': 1 / first if first else 0.0,
            'ndcg': sum(g / math.log2(i + 1) for i, g in enumerate(gains, 1)) / ideal}


def main():
    data = json.loads((ROOT / 'evaluation/retrieval_eval_v2.json').read_text(encoding='utf-8'))
    search = HybridSearch()
    v1 = VectorStore(create=False)
    llm = OllamaLLM(model=ASSISTANT_MODEL, keep_alive='2m')
    keyword = BM25(search.store.all_chunks())
    rows = []
    for item in data['queries']:
        q = item['question']
        english = plan_query(llm, q).english_query
        tr, en = search.embedder.query(q), search.embedder.query(english)
        old, new = v1.search(tr, 20), search.store.search(tr, 20)
        both = merge_candidates(new, search.store.search(en, 20))
        words = keyword.search(english, 20)
        with_bm25 = merge_candidates(both, words)
        variants = {
            'v2_bm25_only': words,
            'v1_cosine': old,
            'v1_rerank': search.reranker.rerank(q, old),
            'v2_cosine': new,
            'v2_rerank': search.reranker.rerank(q, new),
            'v2_bilingual_rerank': diversify(search.reranker.rerank(english, both), K),
            'v2_bilingual_bm25_rerank': diversify(search.reranker.rerank(english, with_bm25), K),
        }
        rows.append({**item, 'english_query': english, 'scores': {n: score(r, item['relevant']) for n, r in variants.items()}})
    llm.client.generate(model=ASSISTANT_MODEL, keep_alive=0)
    summary = {}
    for split in ('development', 'held_out'):
        group = [r for r in rows if r['split'] == split]
        summary[split] = {'queries': len(group), 'variants': {
            name: {m: round(sum(r['scores'][name][m] for r in group) / len(group), 3) for m in ('hit', 'recall', 'mrr', 'ndcg')}
            for name in group[0]['scores']}}
    out = {'k': K, 'label_status': data['label_status'], 'summary': summary, 'queries': rows}
    (ROOT / 'results/retrieval_eval_v2.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    for r in rows:
        print(r['question'], '|', r['english_query'], '|', {n: s['hit'] for n, s in r['scores'].items()})


if __name__ == '__main__':
    main()
