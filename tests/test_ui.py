from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
import ui.assistant as assistant
import ui.experiments as experiments

APP=str(Path(__file__).resolve().parents[1]/'app.py')

def app_on(page):
    app=AppTest.from_file(APP,default_timeout=15).run()
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception
    return app

def lab_app():
    app=AppTest.from_file(APP,default_timeout=15)
    app.session_state['assistant_view']=assistant.LAB_VIEW
    app.run();app.sidebar.radio[0].set_value('Yapay Zekâ Asistanı').run()
    assert not app.exception
    return app

def test_live_assistant_shows_answer_sources_and_general_label(monkeypatch):
    import ui.chat as chat
    class Fake:
        def ask(self,question,quality=True,progress=None,gate=None):
            progress('retrieval')
            return {'question':question,'model':'fake','answer':'Kaynaklı cevap','claims':[{'text':'Ayrıntı','source_ids':['S1']}],
                    'evidence_status':'sufficient','general_answer':'Genel açıklama','selected_chunks':[{'source_id':'S1','document_title':'FAA','pdf_page':7,'printed_page':'2-1','text':'Kaynak metni','similarity':0.8}]}
    monkeypatch.setattr(chat,'load_assistant',lambda model:Fake())
    app=app_on('Yapay Zekâ Asistanı')
    app.chat_input[0].set_value('SMS nedir?').run()
    assert not app.exception
    text=' '.join(str(x.value) for x in app.markdown)
    assert 'Kaynaklı cevap' in text and 'S1 s.7' in text and 'belge kaynağı yok' in text
    assert any('atıf yapılan sayfalar: s.7' in e.label for e in app.expander)
    assert 'PDF s.7 · atıf yapıldı' in text

def test_experiment_view_is_not_offered():
    app=app_on('Yapay Zekâ Asistanı')
    assert not app.exception
    assert not any(b.label=='Soruyu çalıştır' for b in app.button) and not app.get('button_group')

def test_example_button_asks_that_question(monkeypatch):
    import ui.chat as chat
    asked=[]
    class Fake:
        def ask(self,question,**kwargs):
            asked.append(question)
            return {'question':question,'answer':'Cevap','evidence_status':'sufficient'}
    monkeypatch.setattr(chat,'load_assistant',lambda model:Fake())
    app=app_on('Yapay Zekâ Asistanı')
    next(b for b in app.button if b.label=='CFIT nedir?').click().run()
    assert not app.exception and asked==['CFIT nedir?']
    app.run();assert asked==['CFIT nedir?']

def test_live_assistant_reports_failure_clearly(monkeypatch):
    import ui.chat as chat
    class Fake:
        def ask(self,*a,**k): raise RuntimeError('indeks yok')
    monkeypatch.setattr(chat,'load_assistant',lambda model:Fake())
    app=app_on('Yapay Zekâ Asistanı');app.chat_input[0].set_value('Soru').run()
    assert any('indeks yok' in e.value for e in app.error)

def test_home_and_navigation():
    app=AppTest.from_file(APP,default_timeout=15).run()
    assert not app.exception
    assert any(m.label=='Araştırma parçası' and m.value=='444' for m in app.metric)
    for page in ('Yapay Zekâ Asistanı','Bilgi Tabanı','Deney ve Karşılaştırma','Sistem ve Mimari'):
        app.sidebar.radio[0].set_value(page).run();assert not app.exception

def test_mode_model_and_empty_question():
    app=lab_app()
    assert app.selectbox[0].value=='Ekonomik Mod' and app.selectbox[3].value=='llama3.2:3b'
    assert app.checkbox[1].disabled
    app.button[0].click().run()
    assert any('Lütfen bir soru girin' in x.value for x in app.error)

def test_source_and_unattributed_result(monkeypatch):
    class Fake:
        def __init__(self,model,**kwargs): assert model=='llama3.2:3b'
        def answer(self,question,mode,structured=False,progress=None):
            progress('retrieval_started');progress('generation_started');progress('citation_validation_started')
            return {'mode':mode,'answer':'Örnek test yanıtı','citations':[],'invalid_citations':[],'generation_latency_ms':10,'total_latency_ms':20,'selected_chunks':[{'source_id':'S1','document_title':'FAA test','pdf_page':17,'printed_page':'3-3','text':'Kaynak metni','similarity':0.8,'original_rank':2,'reranked_rank':1,'reranker_score':1.2}]}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app();app.selectbox[0].set_value('Deneysel Mod');app.selectbox[1].set_value('Reranked RAG');app.text_area[0].set_value('Test sorusu');app.button[0].click().run()
    assert not app.exception
    assert any('doğrulanabilir bir kaynak kimliği üretmedi' in w.value for w in app.warning)
    assert any('Fiziksel PDF sayfası: 17' in x.value and 'Basılı sayfa: 3-3' in x.value for x in app.caption)
    assert any('İlk sıralama: 2' in x.value for x in app.caption)
    assert len(app.session_state['last_results'])==1

def test_compare_keeps_completed_result_and_no_auto_replay(monkeypatch):
    calls=[]
    class Fake:
        def __init__(self,model,**kwargs): pass
        def answer(self,question,mode,structured=False,progress=None):
            calls.append(mode)
            if mode=='rag': raise RuntimeError('Sürekli bellek baskısı')
            return {'mode':mode,'answer':'İlk yanıt','generation_latency_ms':1,'total_latency_ms':2}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app();app.selectbox[0].set_value('Deneysel Mod');app.selectbox[1].set_value('Karşılaştırma');app.text_area[0].set_value('Soru');app.button[0].click().run()
    assert calls==['baseline','rag'] and len(app.session_state['last_results'])==1
    assert any('Bellek koruması' in e.value for e in app.error)
    app.run();assert calls==['baseline','rag']

def test_experiments_and_missing(monkeypatch):
    app=app_on('Deney ve Karşılaştırma')
    titles=[x.value for x in app.subheader]
    assert 'Cevap üretimi · üç yöntem' in titles and 'Güvenlik denetimi' in titles
    assert not any('CPU / MPS' in t for t in titles)
    app.toggle(key='show_history').set_value(True).run()
    assert not app.exception and any('CPU / MPS' in x.value for x in app.subheader)
    monkeypatch.setattr(experiments,'result_file',lambda _:None)
    app.run();assert not app.exception
    assert any('bulunamadı' in x.value for x in list(app.info)+list(app.warning))

def test_planned_system_features():
    app=app_on('Sistem ve Mimari')
    content=' '.join(str(x.value) for x in app.markdown)
    assert all(x in content for x in ['Muse Verification','Muse Multimodal Analysis','Planlandı, aktif değil'])
    assert 'Llama Guard 3 1B** · Planlandı' not in content

def test_query_lock_excludes_concurrent_work():
    with assistant.query_lock():
        with pytest.raises(RuntimeError,match='Başka bir ağır sorgu'):
            with assistant.query_lock(): pass

def test_valid_citation_and_distinct_context(monkeypatch):
    class Fake:
        def __init__(self,model,**kwargs): pass
        def answer(self,question,mode,structured=False,progress=None):
            return {'mode':mode,'answer':'Yanıt [S1]','citations':[{'source_id':'S1','document_title':'FAA','pdf_page':7,'printed_page':'2-1'}],
                    'invalid_citations':[],'selected_chunks':[{'source_id':'S1','document_title':'FAA','pdf_page':7,'printed_page':'2-1','text':'İçerik'}]}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app();app.text_area[0].set_value('Soru');app.button[0].click().run()
    assert not app.exception
    assert any('Modelin doğrulanabilir atıfları' in str(x.value) for x in app.markdown)
    assert any('Cevap üretiminde kullanılan bağlam parçaları' in str(x.value) for x in app.markdown)
    assert any('anlamsal olarak desteklendiğini garanti etmez' in x.value for x in app.caption)

def test_previous_answer_survives_immediate_failure(monkeypatch):
    class Fake:
        def __init__(self,model,**kwargs): pass
        def answer(self,*a,**k): raise RuntimeError('Ollama bağlantı hatası')
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app()
    app.session_state['last_question']='Önceki soru'
    app.session_state['last_results']=[{'mode':'baseline','answer':'Korunan yanıt'}]
    app.text_area[0].set_value('Yeni soru');app.button[0].click().run()
    assert any('Ollama bağlantısı' in x.value for x in app.error)
    assert app.session_state['last_results'][0]['answer']=='Korunan yanıt'

def test_example_question_is_used_when_text_is_empty(monkeypatch):
    received=[]
    class Fake:
        def __init__(self,model,**kwargs): pass
        def answer(self,question,mode,structured=False,progress=None):
            received.append(question)
            return {'mode':mode,'answer':'Örnek yanıt'}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app()
    app.selectbox[2].set_value(assistant.EXAMPLES[1]);app.button[0].click().run()
    assert received==[assistant.EXAMPLES[1]]

def test_economy_structured_uses_reranker_and_local_security(monkeypatch):
    seen={}
    class Fake:
        def __init__(self,**kwargs): seen.update(kwargs)
        def answer(self,question,mode,structured=False,progress=None):
            seen.update(mode=mode,structured=structured)
            return {'mode':mode,'answer':'{bad','structured':True,'validation':{'json_valid':False,'schema_valid':False,'citation_validation_status':'unassessable'},'security_results':[]}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app()
    next(c for c in app.checkbox if c.label=='Structured Output').check()
    app.text_area[0].set_value('Soru');app.button[0].click().run()
    assert seen['local_security'] and seen['mode']=='reranked_rag' and seen['structured']
    assert any('Yapılandırılmış yanıt doğrulanamadı' in w.value for w in app.warning)
    assert any('JSON: geçersiz' in c.value for c in app.caption)

def test_retrieval_candidates_and_semantic_status_are_distinct(monkeypatch):
    class Fake:
        def __init__(self,**kwargs): pass
        def answer(self,*args,**kwargs):
            return {'mode':'reranked_rag','answer':'Yanıt', 'retrieved_chunks':[{'document_title':'FAA aday','pdf_page':5,'chunk_id':'c5','text':'gizli metin'}], 'selected_chunks':[{'source_id':'S1','document_title':'FAA seçilen','pdf_page':7,'text':'Kaynak'}], 'citations':[]}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app();app.text_area[0].set_value('Soru');app.button[0].click().run()
    assert not app.exception
    assert any('Retrieval adayları' in e.label for e in app.expander)
    assert any('anlamsal' in x.value.lower() and 'doğrulanmamıştır' in x.value for x in app.caption)
    assert 'text' not in app.session_state['last_results'][0]['retrieval_candidates'][0]

def test_failed_new_question_identifies_previous_answer(monkeypatch):
    class Fake:
        def __init__(self,**kw): pass
        def answer(self,*a,**kw): raise RuntimeError('Sürekli bellek baskısı')
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=lab_app()
    app.session_state['last_question']='Önceki soru'
    app.session_state['last_results']=[{'mode':'baseline','answer':'Önceki yanıt'}]
    app.text_area[0].set_value('Yeni soru');app.button[0].click().run()
    assert any('önceki tamamlanan sorguya' in x.value.lower() and 'Önceki soru' in x.value for x in app.warning)
