"""Canlı asistan akışının model yüklemeyen testleri."""
import json

import pytest

from src.answer import schema_for, validate
from src.assistant import Assistant, merge_claims
from src.claim_check import check_claims
from src.cleaning import clean_text, is_navigation_page
from src.coverage import missing_concepts
from src.llm import OllamaConnectionError
from src.safety import SafetyGate, split_for_guard
from src.security.schemas import SecurityStop
from src.search import diversify, merge_candidates
from src.terminology import asks_about_security, fix_safety_terms
from src.translate import tidy, translate


def chunk(ident, text='Hazard and risk definitions.', page=1):
    return {'chunk_id': ident, 'text': text, 'document_title': 'FAA', 'pdf_page': page, 'printed_page': '',
            'source_url': 'https://faa.gov', 'similarity': 0.8}


class FakeLLM:
    model = 'fake'

    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = []

    def generate(self, messages, output_schema=None):
        self.calls.append(messages)
        answer = self.answers.pop(0)
        return {'answer': answer if isinstance(answer, str) else json.dumps(answer), 'latency_ms': 1.0,
                'eval_count': 1, 'prompt_eval_count': 1}


class FakeSearch:
    def __init__(self, text='Hazard and risk definitions.'):
        self.text = text
        self.calls = 0

    def search(self, question, english_query=None, limit=4, **options):
        self.calls += 1
        items = [chunk('a', self.text)]
        return {'candidates': items, 'selected': items, 'retrieval_ms': 1.0, 'reranking_ms': 1.0}


def plan(question='What is a hazard?', kind='aviation'):
    return {'english_query': question, 'question_type': kind}


def draft(status='sufficient', claims=(('A hazard is a condition.', ['S1']),)):
    return {'evidence_status': status, 'answer': 'A hazard is a condition.',
            'claims': [{'text': t, 'source_ids': i} for t, i in claims]}


def test_cleaning_removes_line_numbers_and_navigation_pages():
    assert clean_text('12188\nUse a process.\n12191 Risk mitigation.') == 'Use a process.\nRisk mitigation.'
    index = '\n'.join(f'Term {i} ........ {i}-1' for i in range(8))
    assert is_navigation_page(index) and clean_text(index) == ''
    assert clean_text('Part 5 requires 10000 flights.') == 'Part 5 requires 10000 flights.'


def test_candidates_are_merged_once_and_pages_diversified():
    a, b, c = chunk('a'), chunk('b'), chunk('c')
    assert [x['chunk_id'] for x in merge_candidates([a, b], [b, c])] == ['a', 'b', 'c']
    assert [x['chunk_id'] for x in diversify([a, b, c, chunk('d', page=2)], 3)] == ['a', 'b', 'd']


def test_safety_terminology_is_fixed_only_outside_security_questions():
    assert fix_safety_terms('Güvenlik politikası ve güvenliği') == 'Emniyet politikası ve emniyeti'
    assert asks_about_security('Safety ve Security farkı nedir?')
    assert not asks_about_security('SMS nedir?', 'What is SMS?')


def test_comparison_requires_both_sides_in_sources():
    query = 'What is the difference between safety and security in aviation?'
    assert missing_concepts(query, [chunk('a', 'Safety risk.')]) == ['security']
    assert missing_concepts('What is the difference between hazard and risk?', [chunk('a')]) == []
    assert missing_concepts('What is SMS?', [chunk('a')]) == []


def test_schema_limits_source_ids_to_retrieved_sources():
    schema = schema_for(['S1', 'S2'])
    assert schema['$defs']['Claim']['properties']['source_ids']['items']['enum'] == ['S1', 'S2']
    assert validate('not json', [])['json_valid'] is False
    unknown = validate(json.dumps(draft(claims=(('x', ['S9']),))), [dict(chunk('a'), source_id='S1')])
    assert unknown['invalid_source_ids'] == ['S9'] and unknown['citations'] == []


def test_duplicate_claims_and_ids_are_merged():
    claims = [{'text': 'Aynı.', 'source_ids': ['S1', 'S1']}, {'text': 'aynı.', 'source_ids': ['S2']}]
    assert merge_claims(claims) == [{'text': 'Aynı.', 'source_ids': ['S1', 'S2']}]


def test_translation_artifacts_are_removed_and_runaway_output_is_rejected():
    assert tidy('{1. Tehlike bir durumdur.}') == 'Tehlike bir durumdur.'
    assert tidy('{2.} Risk.') == 'Risk.'
    assert tidy('5.25 maddesi geçerlidir.') == '5.25 maddesi geçerlidir.'
    output, complete, _ = translate(FakeLLM(*[{'translations': ['emniyet ' * 100]}] * 2), ['Safety.'])
    assert output == ['Safety.'] and not complete
    output, complete, _ = translate(FakeLLM('broken', 'broken'), ['Safety.'])
    assert output == ['Safety.'] and not complete


def test_quality_mode_translates_grounded_draft_and_keeps_citations():
    llm = FakeLLM(plan(), draft(), {'translations': ['Tehlike bir durumdur.', 'Tehlike bir koşuldur.']})
    result = Assistant(llm=llm, search=FakeSearch()).ask('Tehlike nedir?')
    assert result['answer'] == 'Tehlike bir durumdur.'
    assert result['claims'] == [{'text': 'Tehlike bir koşuldur.', 'source_ids': ['S1']}]
    assert [c['source_id'] for c in result['citations']] == ['S1']
    assert result['english_answer']['answer'] == 'A hazard is a condition.'


def test_current_events_are_refused_without_search_or_generation():
    llm, search = FakeLLM(plan(kind='current_event')), FakeSearch()
    result = Assistant(llm=llm, search=search).ask('Geçen haftaki kaza?')
    assert result['evidence_status'] == 'not_searched' and search.calls == 0 and len(llm.calls) == 1


def test_insufficient_evidence_has_no_citations_and_labels_general_answer():
    llm = FakeLLM(plan(), draft('insufficient', ()), draft('insufficient', ()), 'General.', {'translations': ['Genel bilgi.']})
    result = Assistant(llm=llm, search=FakeSearch()).ask('Soru?')
    assert result['citations'] == [] and result['claims'] == []
    assert result['general_answer'] == 'Genel bilgi.'


def test_invalid_model_output_is_reported_not_hidden():
    result = Assistant(llm=FakeLLM(plan(), '{'), search=FakeSearch()).ask('Soru?')
    assert result['evidence_status'] == 'invalid_output' and result['answer'] == ''
    assert result['selected_chunks']


def test_empty_question_is_rejected():
    with pytest.raises(ValueError):
        Assistant(llm=FakeLLM(), search=FakeSearch()).ask('  ')


def test_generation_failure_keeps_sources_without_inventing_an_answer():
    class Down(FakeLLM):
        def generate(self, messages, output_schema=None):
            raise OllamaConnectionError('Ollama yok')

    result = Assistant(llm=Down(), search=FakeSearch()).ask('Tehlike nedir?')
    assert result['evidence_status'] == 'generation_failed' and result['answer'] == ''
    assert result['selected_chunks'] and result['citations'] == []


def test_safety_gate_blocks_before_any_model_call():
    gate = SafetyGate(rules=lambda text, role: {'decision': 'BLOCK', 'reason': 'kural'})
    llm = FakeLLM()
    with pytest.raises(SecurityStop):
        Assistant(llm=llm, search=FakeSearch()).ask('kötü', gate=gate)
    assert llm.calls == []


def test_full_safety_gate_fails_closed_when_a_guard_breaks():
    def broken(items):
        raise RuntimeError('model yok')

    gate = SafetyGate(full=True, rules=lambda text, role: {'decision': 'ALLOW'}, prompt_guard=broken)
    with pytest.raises(SecurityStop) as stop:
        gate.check_input('soru')
    assert stop.value.result['decision'] == 'UNAVAILABLE'


def test_long_answers_are_split_for_the_content_guard_without_loss():
    text = 'emniyet ' * 600
    parts = split_for_guard('soru', text)
    assert len(parts) > 1 and ' '.join(parts).split() == text.split()
    assert all(len(p.encode()) <= 1800 for p in parts)


def test_claim_check_reports_best_support_per_claim():
    def scan(items):
        decision = 'SUPPORTED' if 'good' in items[0]['premise'] else 'INSUFFICIENT_EVIDENCE'
        return {'items': [{'id': items[0]['id'], 'decision': decision, 'score': 0.9}]}

    sources = [dict(chunk('a', 'weak'), source_id='S1'), dict(chunk('b', 'good'), source_id='S2')]
    rows = check_claims(['A claim.', 'No source.'], [{'source_ids': ['S1', 'S2']}, {'source_ids': []}], sources, scan=scan)
    assert (rows[0]['decision'], rows[0]['source_id']) == ('SUPPORTED', 'S2')
    assert rows[1]['decision'] == 'NOT_VERIFIED'


class ScriptedLLM:
    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def generate(self, messages, **kwargs):
        self.prompts.append(messages[-1]['content'])
        return {'answer': self.replies.pop(0), 'latency_ms': 1.0}


def test_translate_removes_double_quotes_that_break_json_strings():
    from src.translate import translate
    llm = ScriptedLLM('{"translations": ["Dört grup."]}')
    translate(llm, ['Four convenient hazard “buckets”.'])
    assert '“' not in llm.prompts[0] and '"' not in llm.prompts[0]


def test_translate_retries_one_by_one_when_batch_is_broken():
    from src.translate import translate
    llm = ScriptedLLM('{"translations": ["yarım', '{"translations": ["Birinci cümle."]}',
                      '{"translations": ["İkinci cümle."]}')
    assert translate(llm, ['First sentence.', 'Second sentence.'])[:2] == (['Birinci cümle.', 'İkinci cümle.'], True)


def test_translate_retries_truncated_item():
    from src.translate import translate
    source = 'The PAVE checklist provides a means to identify hazards using four convenient categories.'
    llm = ScriptedLLM('{"translations": ["¼üket"]}', '{"translations": ["PAVE kontrol listesi tehlikeleri dört grupta belirlemeyi sağlar."]}')
    texts, complete, _ = translate(llm, [source])
    assert complete and texts[0].startswith('PAVE')
