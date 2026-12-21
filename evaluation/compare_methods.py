"""Baseline, Standard RAG ve Reranked (iki dilli) RAG'ı aynı model ve sorularla karşılaştırır.

Ölçüt "destek oranı": İngilizce iddiaların kaçının, sayfa etiketli ilgili FAA parçalarından en az biri tarafından
desteklendiğinin NLI modeli tahminidir. İnsan doğrulaması veya doğruluk oranı değildir.
"""
import json, time
from src.answer import messages_for, schema_for, validate
from src.claim_check import check_claims
from src.config import ROOT, ASSISTANT_MODEL, ASSISTANT_PARAMETERS, ASSISTANT_CHARS_PER_TOKEN
from src.llm import OllamaLLM
from src.query import plan_query
from src.search import HybridSearch

BASELINE = ('You are an aviation safety teaching assistant. Answer from your own knowledge in clear English. '
            'Output JSON with evidence_status, answer (1-2 sentences) and claims (1-5 short statements). '
            'You have no documents, so set every source_ids list to ["S0"].')


def main():
    data = json.loads((ROOT / 'evaluation/retrieval_eval_v2.json').read_text(encoding='utf-8'))
    llm = OllamaLLM(model=ASSISTANT_MODEL, parameters=ASSISTANT_PARAMETERS, keep_alive='5m', chars_per_token=ASSISTANT_CHARS_PER_TOKEN)
    search = HybridSearch()
    chunks = search.store.all_chunks()
    rows = []
    for item in data['queries']:
        question = item['question']
        english = plan_query(llm, question).english_query
        gold_pages = {(x['document_id'], x['pdf_page']) for x in item['relevant']}
        gold = [dict(c, source_id=f'G{i}') for i, c in enumerate(
            (c for c in chunks if (c['metadata']['document_id'], c['pdf_page']) in gold_pages), 1)]
        contexts = {
            'baseline': [],
            'standard_rag': search.store.search(search.embedder.query(question), 4),
            'reranked_bilingual_rag': search.search(question, english)['selected'],
        }
        row = {'split': item['split'], 'question': question, 'english_query': english, 'methods': {}}
        for name, context in contexts.items():
            sources = [dict(c, source_id=f'S{i}') for i, c in enumerate(context, 1)]
            start = time.perf_counter()
            if name == 'baseline':
                messages = [{'role': 'system', 'content': BASELINE}, {'role': 'user', 'content': english}]
                response = llm.generate(messages, output_schema=schema_for(['S0']))
            else:
                response = llm.generate(messages_for(question, english, sources),
                                        output_schema=schema_for([s['source_id'] for s in sources]))
            seconds = time.perf_counter() - start
            check = validate(response['answer'], sources)
            claims = [c['text'] for c in check['data']['claims']] if check['schema_valid'] else []
            row['methods'][name] = {
                'seconds': round(seconds, 2), 'json_valid': check['json_valid'], 'schema_valid': check['schema_valid'],
                'evidence_status': check['data']['evidence_status'] if check['schema_valid'] else None,
                'claims': claims,
                'cited_ids_valid': name != 'baseline' and bool(check['citations']) and not check['invalid_source_ids'],
                'retrieval_hit': name != 'baseline' and any(
                    (c['metadata']['document_id'], c['pdf_page']) in gold_pages for c in context),
            }
            print(name, question, len(claims), flush=True)
        rows.append((row, gold))
    # NLI, büyük model bellekten boşaltıldıktan sonra çalışır (16 GB sınırı).
    llm.client.generate(model=ASSISTANT_MODEL, keep_alive=0)
    for row, gold in rows:
        for method in row['methods'].values():
            # Her yöntem aynı referans parçalarla sınanır; böylece karşılaştırma adildir.
            cited = [{'source_ids': [g['source_id'] for g in gold]}] * len(method['claims'])
            support = check_claims(method['claims'], cited, gold)
            method['supported'] = sum(r['decision'] == 'SUPPORTED' for r in support)
        print('NLI', row['question'], flush=True)
    rows = [row for row, _ in rows]
    summary = {}
    for name in rows[0]['methods']:
        results = [r['methods'][name] for r in rows]
        claims = sum(len(x['claims']) for x in results)
        summary[name] = {
            'questions': len(results), 'claims': claims,
            'nli_support_rate': round(sum(x['supported'] for x in results) / claims, 3) if claims else None,
            'retrieval_hit_rate': None if name == 'baseline' else round(sum(x['retrieval_hit'] for x in results) / len(results), 3),
            'schema_valid_rate': round(sum(bool(x['schema_valid']) for x in results) / len(results), 3),
            'valid_citation_rate': None if name == 'baseline' else round(sum(x['cited_ids_valid'] for x in results) / len(results), 3),
            'mean_generation_seconds': round(sum(x['seconds'] for x in results) / len(results), 2),
        }
    out = {'model': ASSISTANT_MODEL, 'metric_note': 'NLI destek oranı otomatik vekil ölçüttür; insan değerlendirmesi değildir.',
           'summary': summary, 'rows': rows}
    (ROOT / 'results/method_comparison.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
