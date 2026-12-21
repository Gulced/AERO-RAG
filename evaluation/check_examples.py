"""Arayüzdeki bütün örnek soruları aynı oturumda gerçek modelle çalıştırıp kaydeder."""
import json
from src.assistant import Assistant
from src.config import ROOT
from ui.examples import CATEGORIES


def main():
    assistant = Assistant()
    rows = []
    for category, questions in CATEGORIES.items():
        for question in questions:
            r = assistant.ask(question)
            pages = {c['source_id']: c['pdf_page'] for c in r['selected_chunks']}
            rows.append({'category': category, **{k: r.get(k) for k in (
                'question', 'english_query', 'evidence_status', 'answer', 'claims', 'english_answer', 'general_answer',
                'translation_complete', 'total_latency_ms')}})
            print(f"\n## {question} [{r['evidence_status']}] {r['total_latency_ms']/1000:.0f}s | {r.get('english_query')}")
            print(r['answer'])
            for claim in r['claims']:
                print('  -', claim['text'], [pages.get(i) for i in claim['source_ids']])
            if r['general_answer']:
                print('  GENEL:', r['general_answer'])
            (ROOT / 'results/example_questions.json').write_text(
                json.dumps({'model': assistant.model, 'rows': rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
