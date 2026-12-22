"""Canlı asistan: modelleri bellekte tutar; her soru için aramayı ve üretimi yürütür."""
import time
from .adaptive import ROUTES, choose_route
from .answer import messages_for, schema_for, validate
from .coverage import missing_concepts
from .config import ASSISTANT_MODEL, ASSISTANT_PARAMETERS, ASSISTANT_KEEP_ALIVE, ASSISTANT_CHARS_PER_TOKEN
from .llm import OllamaLLM, OllamaConnectionError, ContextLimitError
from .query import QueryPlan, plan_query
from .search import HybridSearch
from .terminology import asks_about_security, fix_safety_terms
from .translate import translate

CURRENT_EVENT = ('Bu soru güncel bir olay veya tarihe bağlı bir bilgi istiyor. Sistemdeki FAA belgeleri '
                 '(AC 120-92D, 2024 ve FAA-H-8083-2A, 2022) güncel olayları içermez; uydurma bilgi vermemek için '
                 'cevap üretilmedi. Güncel kaza bilgisi için NTSB ve FAA resmî kayıtlarına bakın.')
OFF_TOPIC = ('Bu soru havacılık emniyeti kapsamının dışında. SMS, tehlike ve risk, risk değerlendirmesi, '
             'insan faktörleri veya pilot karar verme konularında soru sorabilirsiniz.')
INSUFFICIENT_TR = 'FAA belgelerinden getirilen parçalar bu soruyu cevaplamak için yeterli bilgi içermiyor.'
GENERAL_SYSTEM = ('You are an aviation safety teaching assistant. Answer from general knowledge in English, at most 3 '
                  'sentences. Do not invent numbers, dates, regulation sections or sources. Say so if you are not sure.')


def merge_claims(claims):
    merged = {}
    for claim in claims:
        item = merged.setdefault(claim['text'].strip().lower(), {'text': claim['text'].strip(), 'source_ids': []})
        item['source_ids'] = list(dict.fromkeys(item['source_ids'] + claim['source_ids']))
    return list(merged.values())


class Assistant:
    def __init__(self, model=ASSISTANT_MODEL, search=None, llm=None, keep_alive=ASSISTANT_KEEP_ALIVE):
        self.model = model
        self.llm = llm or OllamaLLM(model=model, parameters=ASSISTANT_PARAMETERS, keep_alive=keep_alive,
                                    chars_per_token=ASSISTANT_CHARS_PER_TOKEN)
        self.search = search or HybridSearch()

    def ask(self, question, quality=True, general_fallback=True, progress=None, gate=None):
        """quality=True: İngilizce kanıtlı taslak + çeviri (daha doğru, daha yavaş)."""
        def emit(stage, detail=None):
            if progress:
                progress(stage, detail)
        if not question.strip():
            raise ValueError('Soru boş olamaz')
        start = time.perf_counter()
        result = {'question': question, 'model': self.model, 'quality': quality, 'answer': '', 'claims': [],
                  'english_answer': None, 'translation_complete': None, 'evidence_status': None,
                  'general_answer': None, 'selected_chunks': [], 'retrieval_candidates': [], 'citations': [],
                  'invalid_citations': [], 'missing_concepts': [], 'validation': None, 'error': None,
                  'security_results': [], 'route': None, 'retried': False, 'retrieval_latency_ms': 0.0,
                  'reranking_latency_ms': 0.0, 'generation_latency_ms': 0.0, 'translation_latency_ms': 0.0}

        def finish():
            if gate:
                result['security_results'] = list(gate.results)
            result['total_latency_ms'] = (time.perf_counter() - start) * 1000
            return result

        if gate:
            emit('security')
            gate.check_input(question)
        emit('planning')
        try:
            plan = plan_query(self.llm, question)
        except (OllamaConnectionError, ContextLimitError) as exc:
            # Model yoksa da kaynaklar Türkçe sorguyla bulunup ayrı bir kanıt paneli olarak gösterilir.
            result['error'] = str(exc)
            plan = QueryPlan(english_query=question, question_type='aviation')
        result['english_query'], result['question_type'] = plan.english_query, plan.question_type
        if plan.question_type != 'aviation':
            result['answer'] = CURRENT_EVENT if plan.question_type == 'current_event' else OFF_TOPIC
            result['evidence_status'] = 'not_searched'
            return finish()

        language = 'en' if quality else 'tr'
        result['route'] = choose_route(question)

        def attempt(options):
            """Bir arama ve bir üretim: (kaynaklar, arama sonucu, model yanıtı, doğrulama)."""
            emit('retrieval')
            found = self.search.search(question, plan.english_query, **options)
            sources = [dict(c, source_id=f'S{i}') for i, c in enumerate(found['selected'], 1)]
            result['retrieval_latency_ms'] += found['retrieval_ms']
            result['reranking_latency_ms'] += found['reranking_ms']
            if gate:
                gate.check_sources(sources)
            emit('generation')
            if result['error']:
                raise OllamaConnectionError(result['error'])
            response = self.llm.generate(messages_for(question, plan.english_query, sources, language),
                                         output_schema=schema_for([c['source_id'] for c in sources]))
            result['generation_latency_ms'] += response['latency_ms']
            return sources, found, response, validate(response['answer'], sources)

        def keep(sources, found, response, validation):
            result.update(selected_chunks=sources, validation=validation, raw_output=response['answer'],
                          eval_count=response['eval_count'], prompt_eval_count=response['prompt_eval_count'],
                          citations=validation['citations'], invalid_citations=validation['invalid_source_ids'],
                          retrieval_candidates=[{k: c.get(k) for k in ('document_title', 'pdf_page', 'chunk_id', 'similarity')}
                                                for c in found['candidates'][:10]])

        def lacks_evidence(sources, validation):
            return (validation['schema_valid'] and
                    (validation['data']['evidence_status'] == 'insufficient'
                     or bool(missing_concepts(plan.english_query, sources))))

        try:
            sources, found, response, validation = attempt(ROUTES[result['route']])
            keep(sources, found, response, validation)
            if lacks_evidence(sources, validation):
                # Düzeltici adım: aynı parçaları dışarıda bırakıp bir kez daha ara.
                emit('retry')
                result['retried'] = True
                second = attempt({'pool': None, 'exclude': {c['chunk_id'] for c in sources}})
                if second[0] and second[3]['schema_valid'] and not lacks_evidence(second[0], second[3]):
                    sources, validation = second[0], second[3]
                    keep(*second)
        except (OllamaConnectionError, ContextLimitError) as exc:
            if not result['selected_chunks']:
                # Model olmasa da aranan kaynaklar gösterilir.
                found = self.search.search(question, plan.english_query)
                result['selected_chunks'] = [dict(c, source_id=f'S{i}') for i, c in enumerate(found['selected'], 1)]
            result.update(evidence_status='generation_failed', error=str(exc))
            return finish()
        if not validation['schema_valid']:
            result['evidence_status'] = 'invalid_output'
            return finish()
        data = validation['data']
        # Küçük model aynı cümleyi farklı kaynaklarla yineleyebiliyor.
        claims = merge_claims(data['claims'])
        status, answer = data['evidence_status'], data['answer']
        result['missing_concepts'] = missing_concepts(plan.english_query, sources)
        if result['missing_concepts']:
            status = 'insufficient'
        if status == 'insufficient':
            claims, answer, result['citations'] = [], INSUFFICIENT_TR, []
            if result['missing_concepts']:
                answer += f" Kaynaklarda geçmeyen kavram: {', '.join(result['missing_concepts'])}."
        result['evidence_status'] = status

        normalize = not asks_about_security(question, plan.english_query)
        clean = fix_safety_terms if normalize else (lambda text: text)
        if quality and status != 'insufficient':
            result['english_answer'] = {'answer': answer, 'claims': [c['text'] for c in claims]}
            emit('translation', result['english_answer'])
            try:
                texts, complete, latency = translate(self.llm, [answer] + [c['text'] for c in claims])
            except (OllamaConnectionError, ContextLimitError) as exc:
                texts, complete, latency = [answer] + [c['text'] for c in claims], False, 0.0
                result['error'] = str(exc)
            answer, claims = texts[0], [{**c, 'text': t} for c, t in zip(claims, texts[1:])]
            result.update(translation_complete=complete, translation_latency_ms=latency)
        if status == 'insufficient':
            result['answer'] = answer
        else:
            result['answer'] = clean(answer)
        result['claims'] = [{**c, 'text': clean(c['text'])} for c in claims]
        if gate:
            gate.check_output(question, [result['answer'], *(c['text'] for c in result['claims'])])

        if general_fallback and status == 'insufficient':
            emit('general_answer')
            general = self.llm.generate([{'role': 'system', 'content': GENERAL_SYSTEM},
                                         {'role': 'user', 'content': plan.english_query}])
            texts, _, latency = translate(self.llm, [general['answer'].strip()])
            result['general_answer'] = clean(texts[0])
            result['generation_latency_ms'] += general['latency_ms']
            result['translation_latency_ms'] += latency
            if gate:
                gate.check_output(question, [result['general_answer']])
        return finish()
