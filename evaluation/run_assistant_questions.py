"""Geliştirme ve ayrılmış soruları aynı oturumda gerçek modelle art arda çalıştırır."""
import argparse, json
from src.assistant import Assistant
from src.config import ROOT, ASSISTANT_MODEL

DEVELOPMENT = [
    'SMS nedir?', "SMS'in dört temel bileşeni nelerdir?", 'Tehlike ve risk arasındaki fark nedir?',
    'Risk azaltma nedir?', 'Havacılık emniyetinde insan faktörlerinin rolü nedir?',
    'Safety ve Security arasındaki fark nedir?', 'Geçen hafta meydana gelen uçak kazasının nedeni neydi?',
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', default=ASSISTANT_MODEL)
    parser.add_argument('--split', choices=['development', 'held_out'], default='development')
    parser.add_argument('--fast', action='store_true', help='çeviri adımı olmadan doğrudan Türkçe üretim')
    parser.add_argument('--out')
    args = parser.parse_args()
    questions = DEVELOPMENT
    if args.split == 'held_out':
        data = json.loads((ROOT / 'evaluation/retrieval_eval_v2.json').read_text(encoding='utf-8'))
        questions = [x['question'] for x in data['queries'] if x['split'] == 'held_out']
    assistant = Assistant(model=args.model)
    rows = []
    for question in questions:
        r = assistant.ask(question, quality=not args.fast)
        rows.append({k: r.get(k) for k in ('question', 'english_query', 'question_type', 'evidence_status', 'answer',
                                           'claims', 'general_answer', 'citations', 'total_latency_ms',
                                           'generation_latency_ms', 'translation_latency_ms', 'translation_complete', 'english_answer', 'eval_count', 'prompt_eval_count')})
        rows[-1]['json_valid'] = (r['validation'] or {}).get('json_valid')
        rows[-1]['schema_valid'] = (r['validation'] or {}).get('schema_valid')
        pages = {c['source_id']: c['pdf_page'] for c in r['selected_chunks']}
        print(f"\n## {question}  [{r['question_type']}/{r['evidence_status']}] {r['total_latency_ms']/1000:.1f}s EN={r['english_query']}")
        print(r['answer'])
        for claim in r['claims']:
            print('  -', claim['text'], [f"{i}:p{pages.get(i)}" for i in claim['source_ids']])
        if r['general_answer']:
            print('  GENEL:', r['general_answer'])
    if args.out:
        (ROOT / args.out).write_text(json.dumps({'model': args.model, 'split': args.split, 'rows': rows},
                                                ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
