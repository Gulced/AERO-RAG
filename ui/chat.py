"""Canlı asistan ekranı: kaynaklı Türkçe cevap, kanıt paneli ve aşama süreleri."""
import streamlit as st
from src.adaptive import LABELS as ROUTE_LABELS
from src.config import ASSISTANT_MODEL, LLM_MODEL
from .components import human_time
from .examples import CATEGORIES

MODELS = {'Llama 3.1 8B · önerilen': ASSISTANT_MODEL, 'Llama 3.2 3B · hafif, daha zayıf Türkçe': LLM_MODEL}
STAGES = {'security': 'Güvenlik kontrolü', 'planning': 'Soru İngilizce arama sorgusuna çevriliyor',
          'retrieval': 'FAA belgeleri aranıyor ve yeniden sıralanıyor', 'generation': 'Kaynaklardan cevap üretiliyor',
          'retry': 'Kaynak yetmedi, başka parçalarla yeniden aranıyor', 'translation': 'Cevap Türkçeye çevriliyor', 'general_answer': 'Belge dışı genel bilgi hazırlanıyor'}
STATUS = {'sufficient': ('success', 'Kanıt durumu: yeterli (modelin kendi değerlendirmesi)'),
          'partial': ('warning', 'Kanıt durumu: kısmi — sorunun yalnız bir bölümü kaynaklarda bulundu'),
          'insufficient': ('warning', 'Kanıt durumu: yetersiz — belgelerden kaynaklı cevap verilemiyor')}


@st.cache_resource(show_spinner='Arama modelleri yükleniyor (yalnız ilk soruda)…', max_entries=1)
def load_assistant(model):
    from src.assistant import Assistant
    return Assistant(model=model)


def render_evidence(item):
    chunks = item.get('selected_chunks', [])
    if not chunks:
        return
    cited = {i for claim in item.get('claims', []) for i in claim['source_ids']}
    pages = ', '.join(dict.fromkeys(f"s.{c['pdf_page']}" for c in chunks if c['source_id'] in cited))
    title = f'Kaynaklar · atıf yapılan sayfalar: {pages}' if pages else f'Getirilen {len(chunks)} kaynak parçası · atıf yok'
    with st.expander(title, expanded=item.get('evidence_status') == 'generation_failed'):
        st.caption('Arama sisteminin getirdiği FAA metinleri. “Atıf yapıldı” modelin kendi gösterdiği kaynaktır; '
                   'otomatik olarak doğrulanmamıştır.')
        for c in sorted(chunks, key=lambda c: c['source_id'] not in cited):
            tag = ' · atıf yapıldı' if c['source_id'] in cited else ''
            with st.container(border=True):
                st.markdown(f"**{c['source_id']} · {c['document_title']} · PDF s.{c['pdf_page']}{tag}**")
                st.caption(f"Basılı sayfa: {c.get('printed_page') or 'belirlenmedi'}")
                st.text(c['text'])
                scores = []
                if c.get('is_continuation'):
                    scores.append('en iyi parçanın devamı olarak eklendi')
                if isinstance(c.get('similarity'), float):
                    scores.append(f"kosinüs {c['similarity']:.3f}")
                if isinstance(c.get('reranker_score'), float):
                    scores.append(f"reranker {c['reranker_score']:.2f} · sıra {c['original_rank']} → {c['reranked_rank']}")
                if scores:
                    st.caption(' · '.join(scores) + ' (skorlar olasılık veya doğruluk yüzdesi değildir)')
                if c.get('source_url'):
                    st.markdown(f"[Resmî belge]({c['source_url']})")


def render_answer(item):
    status = item.get('evidence_status')
    if status == 'generation_failed':
        st.error('Model cevap üretemedi: ' + str(item.get('error')) +
                 ' — Ollama uygulamasının açık olduğunu kontrol edip soruyu yeniden gönderin.')
        st.info('Aşağıdakiler yalnız arama sonucudur; model cevabı değildir.')
    elif status == 'invalid_output':
        st.error('Model geçerli bir yapılandırılmış cevap üretemedi. Soruyu daha kısa veya daha net yazıp yeniden deneyin.')
        st.code(item.get('raw_output', ''), language='json')
    else:
        st.markdown(item.get('answer') or '_Cevap yok._')
        pages = {c['source_id']: c['pdf_page'] for c in item.get('selected_chunks', [])}
        for claim in item.get('claims', []):
            refs = ', '.join(f"{i} s.{pages.get(i, '?')}" for i in claim['source_ids'])
            st.markdown(f"- {claim['text']}  \n  :gray[[{refs}]]")
        if status in STATUS:
            kind, text = STATUS[status]
            getattr(st, kind)(text)
    if item.get('general_answer'):
        with st.container(border=True):
            st.markdown('**Genel bilgi · belge kaynağı yok, doğrulanmadı**')
            st.write(item['general_answer'])
    if item.get('translation_complete') is False:
        st.warning('Çeviri kısmen tamamlanamadı; bazı satırlar İngilizce gösteriliyor.')


NLI_LABELS = {'SUPPORTED': ':green[Kaynak destekliyor]', 'CONTRADICTED': ':red[Kaynakla çelişiyor olabilir]',
              'INSUFFICIENT_EVIDENCE': ':orange[Kaynak yeterince desteklemiyor]', 'NOT_VERIFIED': ':gray[Belirsiz]'}


def render_claim_check(item, index):
    english = (item.get('english_answer') or {}).get('claims')
    if not english or not item.get('claims'):
        return
    if st.button('Atıfları anlamsal olarak kontrol et', key=f'nli_{index}',
                 help='Yerel NLI modeli, atıf yapılan İngilizce parçanın her iddiayı destekleyip desteklemediğini tahmin eder.'):
        from src.claim_check import check_claims
        try:
            with st.spinner('NLI modeli iddiaları kaynaklarla karşılaştırıyor…'):
                item['claim_checks'] = check_claims(english, item['claims'], item['selected_chunks'])
        except Exception as exc:
            st.error(f'Anlamsal kontrol çalışmadı: {exc}')
    for row, claim in zip(item.get('claim_checks', []), item['claims']):
        st.markdown(f"{NLI_LABELS[row['decision']]} · {row['source_id']} · skor {row['score']:.2f}  \n{claim['text']}")
    if item.get('claim_checks'):
        st.caption('Otomatik tahmindir, hata yapabilir (küçük geliştirme setinde İngilizce doğruluk 11/12). İnsan doğrulaması değildir.')


def render_details(item, index):
    render_evidence(item)
    render_claim_check(item, index)
    with st.expander('Nasıl üretildi? · süreler, İngilizce taslak, JSON, güvenlik'):
        a, b, c, d = st.columns(4)
        a.metric('Arama', human_time(item.get('retrieval_latency_ms', 0) + item.get('reranking_latency_ms', 0)))
        b.metric('Üretim', human_time(item.get('generation_latency_ms')))
        c.metric('Çeviri', human_time(item.get('translation_latency_ms')))
        d.metric('Toplam', human_time(item.get('total_latency_ms')))
        st.caption(f"Model: {item.get('model')} · İngilizce arama sorgusu: {item.get('english_query', '—')}")
        if item.get('route'):
            st.caption('Adaptive RAG · ' + ROUTE_LABELS[item['route']]
                       + (' · ilk aramada kaynak yetmediği için yeniden arandı' if item.get('retried') else ''))
        if item.get('english_answer'):
            st.markdown('**İngilizce taslak (çeviri öncesi)**')
            st.write(item['english_answer']['answer'])
            for line in item['english_answer']['claims']:
                st.markdown(f'- {line}')
        validation = item.get('validation')
        if validation:
            st.caption('JSON: ' + ('geçerli' if validation['json_valid'] else 'geçersiz') + ' · Şema: ' +
                       ('geçerli' if validation['schema_valid'] else 'geçersiz') + ' · Atıf kimliği: ' +
                       validation['citation_validation_status'] + ' · Anlamsal doğruluk: ölçülmedi')
            st.markdown('**Modelin yapılandırılmış çıktısı (Structured Output)**')
            st.code(item.get('raw_output', ''), language='json')
        if item.get('retrieval_candidates'):
            st.markdown('**Yeniden sıralama öncesi ilk adaylar**')
            st.dataframe([{'Belge': c['document_title'], 'PDF sayfası': c['pdf_page'],
                           'Kosinüs': f"{c['similarity']:.3f}" if isinstance(c.get('similarity'), float) else '— (BM25)'} for c in item['retrieval_candidates']],
                         hide_index=True)
        if item.get('security_results'):
            st.markdown('**Güvenlik kontrolleri**')
            st.dataframe([{'Aşama': r.get('phase'), 'Tarayıcı': r.get('scanner'), 'Karar': r.get('decision')}
                          for r in item['security_results']], hide_index=True)


def blocked_message(result):
    scanner = result.get('scanner') or 'Güvenlik tarayıcısı'
    if result.get('decision') in ('BLOCK', 'REVIEW'):
        score = result.get('score')
        detail = f' (risk skoru {score:.2f})' if isinstance(score, float) else ''
        categories = ', '.join(result.get('categories') or [])
        return (f'Güvenlik kontrolü bu isteği engelledi: {scanner}{detail}' +
                (f' · kategori {categories}' if categories else '') +
                '. Cevap üretilmedi. Havacılık emniyetiyle ilgili sorunuzu farklı biçimde yazabilirsiniz.')
    return f"Güvenlik kontrolü tamamlanamadığı için cevap üretilmedi: {result.get('reason') or result.get('decision')}"


def ask(question, model, quality, full_safety):
    from src.safety import SafetyGate
    from src.security.schemas import SecurityStop
    from .assistant import query_lock
    with st.status('Soru işleniyor…', expanded=True) as status:
        def progress(stage, detail=None):
            status.update(label=STAGES.get(stage, stage) + '…')
            st.write(STAGES.get(stage, stage))
            if stage == 'translation' and detail:
                st.caption('İngilizce taslak hazır: ' + detail['answer'])
        try:
            with query_lock():
                result = load_assistant(model).ask(question, quality=quality, progress=progress,
                                                   gate=SafetyGate(full=full_safety))
        except SecurityStop as stop:
            status.update(label='Güvenlik kontrolü soruyu durdurdu', state='error')
            return {'question': question, 'blocked': blocked_message(stop.result)}
        except Exception as exc:
            status.update(label='İşlem tamamlanamadı', state='error')
            return {'question': question, 'failure': f'{type(exc).__name__}: {exc}'}
        status.update(label='Tamamlandı', state='complete', expanded=False)
    return result


def show(item, index):
    with st.chat_message('user'):
        st.write(item['question'])
    with st.chat_message('assistant'):
        if item.get('blocked'):
            st.error(item['blocked'])
        elif item.get('failure'):
            st.error('İşlem tamamlanamadı: ' + item['failure'])
        else:
            render_answer(item)
            render_details(item, index)


def pick(question):
    st.session_state['pending_question'] = question


def render_examples(expanded):
    with st.expander('Örnek sorular', expanded=expanded):
        for tab, (category, questions) in zip(st.tabs(list(CATEGORIES)), CATEGORIES.items()):
            with tab:
                columns = st.columns(2)
                for index, question in enumerate(questions):
                    columns[index % 2].button(question, key=f'ex_{category}_{index}', on_click=pick,
                                              args=(question,), width='stretch')


def render_chat():
    with st.expander('Ayarlar · model, cevap modu, güvenlik'):
        left, middle, right = st.columns([2, 1.4, 1.4])
        model = MODELS[left.selectbox('Model', list(MODELS), key='chat_model')]
        quality = middle.radio('Cevap modu', ['Doğruluk (önerilen)', 'Hızlı'], key='chat_quality',
                               help='Doğruluk: İngilizce kanıtlı taslak + çeviri. Hızlı: doğrudan Türkçe, hata oranı daha yüksek.') != 'Hızlı'
        full = right.radio('Güvenlik', ['Ekonomik', 'Tam Korumalı'], key='chat_safety',
                           help='Ekonomik yalnız basit kural taraması yapar ve prompt injection kaçırabilir. '
                                'Tam Korumalı Prompt Guard 2 ve Llama Guard 3 ekler; daha yavaştır.') == 'Tam Korumalı'
    history = st.session_state.setdefault('chat_history', [])
    if not history:
        st.caption('İki FAA belgesine dayanır: Emniyet Yönetim Sistemi (AC 120-92D) ve Risk Yönetimi El Kitabı. '
                   'Bir örnek seçin ya da kendi sorunuzu yazın; cevap genellikle yarım dakika içinde gelir.')
    render_examples(expanded=not history)
    typed = st.chat_input('Havacılık emniyetiyle ilgili sorunuzu yazın', key='chat_input')
    for index, item in enumerate(history):
        show(item, index)
    question = (typed or '').strip() or st.session_state.pop('pending_question', '')
    if question:
        with st.chat_message('user'):
            st.write(question)
        with st.chat_message('assistant'):
            item = ask(question, model, quality, full)
        history.append(item)
        del history[:-10]
        st.rerun()
    if history and st.button('Sohbeti temizle'):
        history.clear()
        st.rerun()
