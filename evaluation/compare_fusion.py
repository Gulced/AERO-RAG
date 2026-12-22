"""Aday birleştirme yöntemlerini aynı İngilizce sorgularla karşılaştırır (LLM gerekmez)."""
import json
import time
from src.bm25 import BM25
from src.config import ROOT
from src.fusion import rrf
from src.search import HybridSearch, merge_candidates, diversify
from evaluation.evaluate_retrieval_v2 import K, score

METRICS = ('hit', 'recall', 'mrr', 'ndcg')


def main():
    data = json.loads((ROOT / 'results/retrieval_eval_v2.json').read_text(encoding='utf-8'))
    search = HybridSearch(use_bm25=False)
    keyword = BM25(search.store.all_chunks())
    search.reranker.rerank('warm up', keyword.search('safety risk', 5))
    rows = []
    for item in data['queries']:
        question, english = item['question'], item['english_query']
        lists = (search.store.search(search.embedder.query(question), 20),
                 search.store.search(search.embedder.query(english), 20), keyword.search(english, 20))
        merged = merge_candidates(merge_candidates(*lists[:2]), lists[2])
        fused = rrf(*lists)
        scores, latency, pool = {}, {}, {}
        for name, candidates, rerank in (('merge_no_reranker', merged, False), ('rrf_no_reranker', fused, False),
                                         ('merge_all_reranker', merged, True), ('rrf_top30_reranker', fused[:30], True),
                                         ('rrf_top20_reranker', fused[:20], True),
                                         ('rrf_top10_reranker', fused[:10], True)):
            start = time.perf_counter()
            ranked = search.reranker.rerank(english, candidates) if rerank else candidates
            latency[name] = (time.perf_counter() - start) * 1000 if rerank else 0.0
            pool[name] = len(candidates)
            scores[name] = score(diversify(ranked, K), item['relevant'])
        rows.append({'split': item['split'], 'question': question, 'scores': scores, 'rerank_ms': latency, 'pool': pool})
    summary = {}
    for split in ('development', 'held_out'):
        group = [r for r in rows if r['split'] == split]
        summary[split] = {'queries': len(group), 'variants': {
            name: {**{m: round(sum(r['scores'][name][m] for r in group) / len(group), 3) for m in METRICS},
                   'rerank_ms': round(sum(r['rerank_ms'][name] for r in group) / len(group)),
                   'candidates': round(sum(r['pool'][name] for r in group) / len(group), 1)}
            for name in group[0]['scores']}}
    out = {'k': K, 'label_status': data['label_status'], 'summary': summary, 'queries': rows}
    (ROOT / 'results/fusion_comparison.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
