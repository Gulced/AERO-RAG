"""Adaptive RAG'in basit yolunu Hybrid yolla aynı sorularda karşılaştırır (LLM gerekmez)."""
import json
from src.adaptive import ROUTES, choose_route
from src.config import ROOT
from src.search import HybridSearch, diversify
from evaluation.evaluate_retrieval_v2 import K, score


def main():
    labelled = json.loads((ROOT / 'results/retrieval_eval_v2.json').read_text(encoding='utf-8'))['queries']
    examples = json.loads((ROOT / 'results/example_questions.json').read_text(encoding='utf-8'))['rows']
    search = HybridSearch()
    search.search('ısınma', 'warm up')
    questions = {r['question']: r['english_query'] for r in examples
                 if r.get('english_query') and r.get('evidence_status') != 'not_searched'}
    questions.update({q['question']: q['english_query'] for q in labelled})
    gold = {q['question']: q['relevant'] for q in labelled}
    rows = []
    for question, english in questions.items():
        if choose_route(question) != 'simple':
            continue
        row = {'question': question}
        for route, options in ROUTES.items():
            found = search.search(question, english, **options)
            selected = diversify([c for c in found['ranked']], K)
            row[route] = {'pages': [c['pdf_page'] for c in selected],
                          'ms': round(found['retrieval_ms'] + found['reranking_ms']),
                          'score': score(selected, gold[question]) if question in gold else None}
        rows.append(row)
    out = {'questions': len(questions), 'simple_route': len(rows), 'rows': rows}
    (ROOT / 'results/adaptive_comparison.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(len(questions), 'sorudan basit yola giden', len(rows))
    for r in rows:
        print(r['question'], '| basit', r['simple'], '| hybrid', r['hybrid'])


if __name__ == '__main__':
    main()
