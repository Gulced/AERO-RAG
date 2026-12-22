from src.adaptive import choose_route
from src.assistant import Assistant
from tests.test_assistant import FakeLLM, chunk, draft, plan


def test_only_short_definitions_without_abbreviations_take_the_simple_route():
    assert choose_route('Risk azaltma nedir?') == 'simple'
    assert choose_route('Tehlike ne demektir') == 'simple'
    for question in ('PAVE kontrol listesi nedir?', 'Tehlike ve risk arasındaki fark nedir?',
                     'SMS\'in dört temel bileşeni nelerdir?', 'Tehlikeler nasıl belirlenir?'):
        assert choose_route(question) == 'hybrid', question


class Search:
    def __init__(self):
        self.calls = []

    def search(self, question, english_query=None, limit=4, **options):
        self.calls.append(options)
        items = [chunk('b' if options.get('exclude') else 'a', page=len(self.calls))]
        return {'candidates': items, 'selected': items, 'retrieval_ms': 1.0, 'reranking_ms': 1.0}


def test_route_options_are_passed_to_search():
    search = Search()
    result = Assistant(llm=FakeLLM(plan(), draft()), search=search).ask('Tehlike nedir?', quality=False)
    assert result['route'] == 'simple' and result['retried'] is False
    assert search.calls == [{'keyword': False, 'pool': 20}]


def test_insufficient_answer_triggers_one_search_with_different_chunks():
    search = Search()
    llm = FakeLLM(plan(), draft('insufficient', ()), draft())
    result = Assistant(llm=llm, search=search).ask('Tehlike nedir?', quality=False)
    assert result['retried'] is True and result['evidence_status'] == 'sufficient'
    assert search.calls[1]['exclude'] == {'a'}
    assert [c['chunk_id'] for c in result['selected_chunks']] == ['b']


def test_second_insufficient_answer_keeps_the_first_sources_and_stops():
    search = Search()
    llm = FakeLLM(plan(), draft('insufficient', ()), draft('insufficient', ()))
    result = Assistant(llm=llm, search=search).ask('Tehlike nedir?', quality=False, general_fallback=False)
    assert result['retried'] is True and result['evidence_status'] == 'insufficient'
    assert len(search.calls) == 2 and [c['chunk_id'] for c in result['selected_chunks']] == ['a']
